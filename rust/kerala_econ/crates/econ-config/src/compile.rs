//! Validation and compilation of the raw TOML into dense, index-based tables.
use std::collections::BTreeMap;

use econ_types::{cell_dims, LabourId, SectorId, N_CELLS, N_COMPANY_LEVERS, N_LEGACY_SECTORS};

use crate::finance::{
    Distress, FdiParams, FinanceParams, FirmParams, Fiscal, PortfolioParams, RawBank, RawCompany, Resolution, Underwriting,
};

pub use crate::raw::Mode;
use crate::construction::{compile_construction, ConstructionCfg};
use crate::labour::{compile_labour, LabourCfg};
use crate::spatial::{compile_spatial, SpatialCfg};
use crate::world::{compile_world, World};
use crate::raw::*;
use crate::{month_index, ConfigError, Lever};

#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct Good {
    pub id: String,
    pub sector: SectorId,
    pub energy: bool,
    pub storable: bool,
    pub sales_taxable: bool,
    pub tradable_weight: f64,
    pub base_price: f64,
    pub init_inventory: f64,
    /// Opening monthly sales (home use, imported part included) set by the boot calibrator; 0 = home output.
    pub init_sales: f64,
    pub inv_target_months: f64,
    pub price_eta: f64,
    pub price_clamp: f64,
    pub cost_push_weight: f64,
    pub exportable: bool,
    pub importable: bool,
    pub port_intensity: f64,
    pub fx_class: usize,
    /// Milestone 8.5 (D-134): the class Core v3's import groups count the good in (the cutover calibration).
    pub trade_group: usize,
    pub cet_omega: f64,
    pub cet_share0: f64,
    pub armington_sigma: f64,
    pub armington_share0: f64,
    pub max_deficit_import_share: f64,
    pub spoilage_rate: f64,
    /// Clears by taluk in taluk mode (bulky or unstorable local goods).
    pub local: bool,
    /// Output-weighted markup of the producing recipes at capacity.
    pub markup: f64,
}

#[derive(Copy, Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct Input {
    pub good: usize,
    pub qty: f64,
}

#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct CesGroup {
    pub sigma: f64,
    pub qty: f64,
    /// (good, alpha)
    pub items: Vec<(usize, f64)>,
}

#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct Recipe {
    pub id: String,
    pub output: usize,
    pub tier: u8,
    /// Execution stage: recipes of one stage draw on the same pool before any of its output is added.
    pub stage: usize,
    pub mode: Mode,
    pub init_capacity: f64,
    pub umax: f64,
    pub markup: f64,
    pub wage_per_unit: f64,
    pub rain_elasticity: f64,
    pub tdl_base: f64,
    /// Leontief inputs, the soft ones included.
    pub essential: Vec<Input>,
    /// Goods of `essential` that are soft: a shortage wears condition instead of capping output.
    pub soft: Vec<usize>,
    pub ces: Vec<CesGroup>,
    pub byproducts: Vec<Input>,
    pub mat_eff_lever: usize,
    pub en_eff_lever: usize,
    pub tfp_lever: usize,
    pub grid_eff_lever: usize,
    pub shed_rank: u8,
    /// Milestone 8.5: the recipe's explicit export-order flag (None = the share or path rule).
    pub export_oriented: Option<bool>,
    /// Shed rank by good id (`shed_rank` unless overridden).
    pub ranks: Vec<u8>,
    pub supply_price_elast: f64,
    pub icor: f64,
    pub build_months: usize,
    pub dep_annual: f64,
    pub fx_capex_share: f64,
    /// A2 (D-301): kept out of the cluster tables.
    pub appended: bool,
    pub season: [f64; 12],
    /// Shares of the wage bill by labour group, summing to 1.
    pub labour_mix: Vec<(LabourId, f64)>,
    /// Inputs that close a dependency cycle through an unstorable good: they draw on last month's output.
    pub lagged_inputs: Vec<usize>,
    /// Opening capacity solved at boot from cutover demand.
    pub calibrate: bool,
}

#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct Sector {
    pub id: String,
    /// Column of the legacy 13-sector rollup, used only in `MonthlyOutput` and legacy-width inputs.
    pub legacy: usize,
}

#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct Need {
    pub id: String,
    pub sigma: f64,
    pub ration_good: Option<usize>,
    /// (good, weight, availability)
    pub goods: Vec<(usize, f64, f64)>,
    /// Milestone 8: (min_sol, steepness) of each good's adoption gate, in `goods` order.
    pub gate: Vec<(f64, f64)>,
}

#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct SolTier {
    pub sol: f64,
    /// Share by need index.
    pub shares: Vec<f64>,
}

#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct Cells {
    pub persons: Vec<f64>,
    pub adult_equiv: Vec<f64>,
    /// `[cell][wage, surplus, public, remittance]`; each source sums to 1 over the cells.
    pub income_shares: Vec<[f64; 4]>,
    /// Opening monthly disposable income, Rs lakh.
    pub income0: Vec<f64>,
    /// Opening liquid wealth from a calibrated table; empty = the target buffer.
    pub wealth0: Vec<f64>,
    /// Opening distributed surplus, Rs lakh a month.
    pub opening_surplus: f64,
    /// Opening public payroll, Rs lakh a month: the base of the indexed pay bill.
    pub opening_public: f64,
    /// Opening remittances, Rs lakh a month (the outside flow tests and the cutover start from).
    pub opening_remit: f64,
    /// Calibration keeps the table's income distribution (`cells.keep_table_distribution`).
    pub keep_table: bool,
    /// Milestone 8.5 (D-132, `cutover.hh_anchor`): the boot month's realised wage and property income over the
    /// calibrated wage bill and surplus (1 = the calibration's own figures), and its realised SoL by cell, the opening
    /// SoL ring (empty = the opening spend rule).
    pub income_paid: [f64; 2],
    /// The wage bill and surplus the opening income was last set from.
    pub income_cal: [f64; 2],
    pub sol0: Vec<f64>,
}

#[derive(Copy, Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct CoreLevers {
    pub pit_scale: usize,
    pub sales_rate: usize,
    pub ration_price: usize,
    pub ration_qty: usize,
    pub ration_offtake: usize,
    pub tariff: usize,
    pub fx_regime: usize,
    pub fx_peg: usize,
    pub fx_auto_on: usize,
    pub fx_auto_step: usize,
    pub quota: usize,
    pub bank_rate: usize,
    pub rate_cap: usize,
    pub crr: usize,
    pub slr: usize,
    pub corp_rate: usize,
    pub invest_scale: usize,
    pub bailout: usize,
    pub fdi_on: usize,
    pub fdi_ftz: usize,
    pub fdi_holiday: usize,
    pub fdi_unrest: usize,
    pub pi_override: usize,
    pub trust_override: usize,
    pub capital_cap: usize,
    pub gold_cap: usize,
    pub resolution_mode: usize,
    pub fiscal_on: usize,
    pub debt_target: usize,
    pub da_pass_through: usize,
    pub pub_employment: usize,
    pub pub_index_on: usize,
    pub plan_on: usize,
    pub plan_scale: usize,
    pub ration_inkind: usize,
    pub ration_inkind_aid: usize,
    pub emp_elast: usize,
    pub fsc_on: usize,
    pub fsc_source: usize,
    pub fsc_capital: usize,
    pub fsc_grant: usize,
    pub fsc_takeover: usize,
    /// A1b (user 2026-12-07): the Food Security Corporation as a special-purpose company; its depots' handling share.
    pub fsc_spv: usize,
    /// A14 (1963 builds): every term-lending route keeps to the banks' credit-growth ceiling.
    pub credit_cap_all: usize,
    /// A14 (1963 builds): the small-firm pools strike profit after depreciation.
    pub pool_keep_dep: usize,
    /// A7 (1963 builds): the residual heads on household spending (`tax.resid_on`, `_rate`, `_corp_cut`).
    pub resid_on: usize,
    pub resid_rate: usize,
    pub resid_corp_cut: usize,
    /// A29 (1964 builds): the calibrated reference of the strike reputation (`fdi.strike_ref`; 0 = the first month with lost days).
    pub strike_ref: usize,
    pub lb_on: usize,
    pub lb_own: usize,
    pub lb_tax_mult: usize,
    pub lb_grant: usize,
    pub lb_purp: usize,
    pub lb_match: usize,
    pub lb_carve: usize,
    pub lb_loan: usize,
    pub lb_rate: usize,
    pub lb_term: usize,
    pub lb_floor: usize,
    pub cl_on: usize,
    pub cl_mu: usize,
    pub cl_beta_loc: usize,
    pub cl_beta_sup: usize,
    pub cl_beta_start: usize,
    pub cl_loc_cap: usize,
    pub cl_theta_icor: usize,
    pub cl_theta_build: usize,
    pub cl_era: usize,
    pub cl_dfi_cut: usize,
    pub fsc_handling: usize,
    pub cover_excl_settled: usize,
    pub default_wave: usize,
    pub comp_share: usize,
    pub maint_scale: usize,
    pub labour_on: usize,
    pub min_wage_rel: usize,
    pub train_scale: usize,
    pub gulf_rate: usize,
    pub militancy: usize,
    pub index_scale: usize,
    pub credit_maxg: usize,
    pub factory_entry: usize,
    pub pop_growth: usize,
    pub tfp_on: usize,
    pub tfp_base: usize,
    pub tfp_edu: usize,
    pub tfp_fdi: usize,
    pub tfp_lbd: usize,
    pub construction_on: usize,
    pub pub_housing: usize,
    pub res_scale: usize,
    pub plan_capital: usize,
    pub sterilise: usize,
    pub res_target: usize,
    pub crawl_cover_k: usize,
    pub fx_min_rate: usize,
    pub dfi: usize,
    pub infra_on: usize,
    pub infra_util: usize,
    pub infra_fill: usize,
    pub infra_cap: usize,
    pub ext_grant: usize,
    pub ext_loan: usize,
    pub ext_rate: usize,
    pub ext_amort: usize,
    pub rbk_bond_interest: usize,
    pub rbk_remit: usize,
    pub india_rupee: usize,
    /// Milestone 9D (D-178): border friction on India's goods, a markup on their landed price (v3's india.f_bar path).
    pub india_friction: usize,
    /// Milestone 9.5 (D-178 fix): the rest-of-world rice ceiling (see the lever defaults).
    pub row_cap_share: usize,
    pub row_cap_gain: usize,
    pub row_prem_free: usize,
    pub row_cap_mult_max: usize,
    pub recorded_prices: usize,
    pub inf_writeoff: usize,
    pub rice_settle: usize,
    pub retail_margin: usize,
    pub ext_other: usize,
    /// 1963 builds W1 (D-217, D-218): the priority waterfall and the crisis route.
    pub prio_on: usize,
    pub prio_retention: usize,
    pub prio_trigger: usize,
    pub prio_fuel: usize,
    pub prio_t3_floor: usize,
    pub prio_t3_zero: usize,
    pub prio_t4_floor: usize,
    pub prio_t4_months: usize,
    pub crisis_months: usize,
    pub liberalise: usize,
    pub devalue_gap: usize,
    pub imf_on: usize,
    pub imf_months: usize,
    pub imf_tranches: usize,
    pub imf_cond_months: usize,
    pub imf_rate_add: usize,
    pub imf_sales_add: usize,
    pub imf_devalue: usize,
    pub imf_gap: usize,
    pub cons_on: usize,
    pub cons_share: usize,
    pub cons_months: usize,
    /// D-222: the reserve and crawl rules.
    pub cons_cap: usize,
    pub prepay_share: usize,
    pub cover_ceiling: usize,
    pub crawl_ppp: usize,
    pub crawl_follow: usize,
    pub crawl_k_low: usize,
    pub crawl_margin: usize,
    pub india_export_tariff: usize,
    pub pass_mult: usize,
    pub eo_book: usize,
    pub eo_comp: usize,
    pub eo_tau: usize,
    pub eo_tau_fast: usize,
    pub eo_gw: usize,
    pub imp_struct: usize,
    pub imp_food_sigma: usize,
    pub imp_int_sigma: usize,
    pub imp_cap_sigma: usize,
    pub imp_food_floor: usize,
    pub imp_floor_int: usize,
    pub imp_floor_mach: usize,
    pub plan_fx_import: usize,
    pub pf_is_debt: usize,
    /// Fix (2026-12-07, D-295): 1 = the Provident Fund covers organised wages only, half paid by firms.
    pub pf_formal: usize,
    pub pf_withdraw: usize,
    pub prepay_tiered: usize,
    pub prepay_short_cover: usize,
    pub prepay_short_share: usize,
    pub prepay_conc_cover: usize,
    pub prepay_conc_share: usize,
    pub imf_cover_stop: usize,
    pub sterilise_cover: usize,
    pub surplus_halt: usize,
    pub landed_pass: usize,
    pub edu_feed_on: usize,
    pub edu_feed: usize,
    pub land_feed_on: usize,
    pub land_feed: usize,
    pub dfi_crowd: usize,
    /// D46 (D-231): export-led investment.
    pub xi_on: usize,
    /// D-232: `construction.company_plant_fix`.
    pub cons_plant_fix: usize,
    pub cons_bridge: usize,
    pub book_reval: usize,
    pub pool_payout: usize,
    pub chitty_on: usize,
    pub svc_overtime: usize,
    pub share_fade: usize,
    pub share_u_hi: usize,
    pub share_u_lo: usize,
    pub share_inf_lo: usize,
    pub share_inf_band: usize,
    pub share_inf_def: usize,
    pub share_w_elast: usize,
    pub women_on: usize,
    pub trade_scale: usize,
    pub input_margin: usize,
    /// D-250: margins by kind of good (bulk, intermediates and fuels, capital goods) and source (Kerala, India, sea): `trade.m_*`.
    pub b2b_on: usize,
    pub b2b_m: [usize; 9],
    pub b2b_keep_sea: usize,
    pub b2b_keep_ind: [usize; 3],
    pub b2b_lorry: usize,
    pub b2b_freight: usize,
    /// D-251: bank output from the loan book and deposits at constant spreads.
    pub fisim_on: usize,
    pub fisim_s_loan: usize,
    pub fisim_s_dep: usize,
    pub fisim_fee: usize,
    pub fisim_share: usize,
    /// D-252: business purchases of transport, repairs and hotels; the hospitality tilt of household spending.
    pub svc_b2b_on: usize,
    pub svc_b2b_mu: [usize; 3],
    pub engel_hosp: usize,
    /// A1 (1963 builds): wheat and kerosene on the ration card: the subsidy (share of the market price) and the share of
    /// households' purchases the card covers.
    pub ration_x: [(usize, usize); 2],
    pub trade_scale_cap: usize,
    pub women_rate: usize,
    pub women_cap: usize,
    pub women_u_hi: usize,
    pub women_u_lo: usize,
    pub chitty_draw: usize,
    pub chitty_lev: usize,
    pub chitty_rate: usize,
    /// D48 (D-233).
    pub xi_fund_gap: usize,
    pub xi_wide: usize,
    pub xi_kerala: usize,
    pub xi_credit: usize,
    pub xi_lc: usize,
    pub learn_on: usize,
    pub learn_pr: usize,
    pub learn_cap: usize,
    pub xi_alpha: usize,
    pub xi_risk: usize,
    pub xi_ag_light: usize,
    pub xi_ag_prawn: usize,
    pub xi_decay: usize,
    pub xi_maxg: usize,
    pub xi_units: usize,
    pub xi_capex: usize,
    pub xi_hurdle: usize,
    pub xi_gap_m: usize,
    pub xi_fdi: usize,
    pub xi_dfi_first: usize,
    pub xi_chi: usize,
    pub xi_floor: usize,
    /// W2 (D-219): the Plan ledger.
    pub plan_ledger: usize,
    pub plan_mode: usize,
    pub plan_share: usize,
    pub plan_envelope: usize,
    pub plan_start: usize,
    pub plan_phase: [usize; 5],
    pub plan_quality: usize,
    pub plan_overrun: usize,
    pub plan_delay_gamma: usize,
    pub plan_gest: usize,
    pub plan_rho_min: usize,
    pub plan_mon_cap: usize,
    pub pf_rate: usize,
    pub pf_interest: usize,
    pub plan_alloc: [usize; 9],
    /// W3 (D-220): the FDI pool ramp.
    pub pool_ramp: usize,
    /// W4 (D-221): bounded policy-linked productivity.
    pub tfp_bounded: usize,
    pub tfp_front: usize,
    pub tfp_a0_mfg: usize,
    pub tfp_a0_other: usize,
    pub tfp_gmax_mfg: usize,
    pub tfp_gmax_agri: usize,
    pub tfp_gmax_serv: usize,
    pub tfp_tech: usize,
    pub tech_licence: usize,
    pub tfp_dfi: usize,
    pub dfi_test: usize,
    pub tfp_infra: usize,
    pub pool_p1: usize,
    pub pool_p2: usize,
    pub pool_p3: usize,
}

#[derive(Copy, Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct CompanyLevers {
    pub price_cap_rel: usize,
    pub min_util: usize,
    pub capex_inject: usize,
    /// -1 = the file's state share.
    pub state_share: usize,
}

/// Lever ids of the per-good families.
#[derive(Copy, Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct GoodLevers {
    pub export_quota: usize,
    pub dom_reserve_min: usize,
    pub export_duty: usize,
    pub price_shock: usize,
    pub rival_entry: usize,
    pub cap_limit: usize,
    /// Milestone 8: `good.avail.<good>` sets the good's household availability outright (below 0: none).
    pub avail: usize,
    /// D46 (D-231): the Treasury's export subsidy, a share of the export price (0 = none).
    pub export_subsidy: usize,
    /// D46 (D-231): extra annual growth of the good's world demand from 1963-01 (0 = the regions' growth only).
    pub demand_trend: usize,
}

/// (prefix, default) of the lever families declared for every good.
const GOOD_FAMILIES: [(&str, f64); 9] = [
    ("trade.export_quota.", 1.0),
    ("trade.dom_reserve_min.", 0.0),
    ("trade.export_duty.", 0.0),
    ("world.price_shock.", 1.0),
    ("world.rival_entry.", 1.0),
    // Milestone 7 (D-107): a policy ceiling on a good's home plant, in output units a month (below 0: none).
    ("prod.cap_limit.", -1.0),
    ("good.avail.", -1.0),
    ("trade.export_subsidy.", 0.0),
    ("world.demand_trend.", 0.0),
];

/// 1964 builds levers (A8 onward), read by index through `CompiledConfig::b64` (`bl::NAME`): one table keeps the lever count of
/// `CoreLevers` (a `Copy` struct) from growing with every build. Every default is neutral (the behaviour is off).
pub mod bl {
    pub const SAVE_ON: usize = 0;
    pub const SAVE_ETA_R: usize = 1;
    pub const SAVE_PSI_R: usize = 2;
    pub const SAVE_ETA_B: usize = 3;
    pub const SAVE_BRANCH_G: usize = 4;
    pub const HAB_THETA: usize = 5;
    pub const HAB_GAMMA: usize = 6;
    pub const PF_CROWD: usize = 7;
    pub const DI_COVERAGE: usize = 8;
    pub const PORT_LAMBDA: usize = 9;
    pub const DFI_PF_SHARE: usize = 10;
    pub const DFI_SLR_SLICE: usize = 11;
    pub const DISTRUST: usize = 12;
    pub const FISIM_COST: usize = 13;
    pub const RBK_RULE_ON: usize = 14;
    pub const RBK_PHI_PI: usize = 15;
    pub const RBK_PHI_U: usize = 16;
    pub const RBK_PI_STAR: usize = 17;
    pub const RBK_U_STAR: usize = 18;
    pub const CAP_PI_SLOPE: usize = 19;
    pub const CAP_U_SLOPE: usize = 20;
    pub const ABSORB_ON: usize = 21;
    pub const ABSORB_COVER: usize = 22;
    pub const ABSORB_TARIFF: usize = 23;
    pub const ABSORB_STERIL: usize = 24;
    pub const CAP_PI_PIVOT: usize = 25;
    pub const CAP_U_PIVOT: usize = 26;
    pub const CAP_U_TRIGGER: usize = 27;
    pub const CREDIT_CAP_STRICT: usize = 28;
    pub const CREDIT_CAP_DFI_IN: usize = 29;
    pub const BOOK_D47: usize = 30;
    pub const IMPORT_TARGET: usize = 31;
    pub const ABSORB_CREDIT: usize = 32;
    pub const KEFF_PRIMARY: usize = 33;
    pub const CONS_UTIL_CEIL: usize = 34;
    pub const MUTUAL_GUAR: usize = 35;
    pub const WAGE_GUARD: usize = 36;
    pub const CONS_TRADE_ICOR: usize = 37;
    pub const CONS_TRADE_BUILD: usize = 38;
    pub const CONS_MOB_ADV: usize = 39;
    pub const CONS_MASON_FLOW: usize = 40;
    pub const CONS_MASON_TRIG: usize = 41;
    pub const CONS_OT_MARKUP: usize = 42;
}
pub const B64_LEVERS: [(&str, f64); 43] = [
    // A8 (D-290): the household saving channel. `hh.save_ext_on` 1 = saving responds to the real deposit rate and branch density, the
    // habit stock lags consumption behind income, and part of the employee Provident Fund replaces voluntary saving.
    ("hh.save_ext_on", 0.0),
    ("hh.save_eta_r", 2.5),
    ("hh.save_psi_r", 0.35),
    ("hh.save_eta_b", 0.25),
    ("hh.save_branch_g", 0.118),
    ("hh.hab_theta", 0.04),
    ("hh.hab_gamma", 0.45),
    ("pf.crowd_out", 0.35),
    // Deposit insurance lifts the households' trust in banks to trust + coverage x (1 - trust); `bank.port.lambda` is the portfolio's
    // monthly adjustment speed (below 0 = the config's).
    ("bank.di_coverage", 0.0),
    ("bank.port.lambda", -1.0),
    // Share of the month's Provident Fund contributions on-lent through the development bank's refinance (`credit.dfi`); development-bank
    // paper counts toward the statutory liquidity ratio up to this share of deposits.
    ("credit.dfi.pf_share", 0.0),
    ("credit.dfi.slr_slice", 0.0),
    // Distrust of the banks left by a failure (the 1960 Palai Central Bank: Neon's trust 0.50): trust is cut by this much, and insurance
    // then closes `bank.di_coverage` of the gap that is left. The engine's own trust is 1 with no bad loans, so this is the lever that
    // lets insurance matter; 0 = none.
    ("bank.distrust", 0.0),
    // A10 (D-291): the share of the imputed banking service (`bank.fisim_on`) that the banks actually pay out of their margin (staff and
    // running costs); the rest is output already earned in the margin and is only measured. 1 = all of it (D-251 as built).
    ("bank.fisim_cost_share", 1.0),
    // A6 (D-292; Neon answer 5 part 2, A): `rbk.overheat_rule_on` 1 = the Bank Rate follows `r0 + phi_pi (inflation - pi*)+ + phi_u (u* - u)+`
    // (r0 the rate in force when the rule is first on), smoothed 0.25 a month and held in 4-18%; while 12-month inflation is above 10% or
    // general unemployment below 4.5% the credit-growth ceiling is `0.28 - cap_pi_slope (pi - 0.10)+ - cap_u_slope (0.05 - u)+` (10-35%,
    // never above the ceiling otherwise in force) and the CRR is raised by `0.35 (pi - 0.10)+` up to 6 points.
    ("rbk.overheat_rule_on", 0.0),
    ("rbk.phi_pi", 0.70),
    ("rbk.phi_u", 1.20),
    ("rbk.pi_star", 0.06),
    ("rbk.u_star", 0.055),
    ("credit.cap_pi_slope", 1.10),
    ("credit.cap_u_slope", 2.0),
    // A2 (D-293): `fx.absorb_on` 1 = with cover (months of imports) above `fx.absorb_cover`, the import tariff is cut by up to
    // `fx.absorb_tariff_cut` of itself (full at 3 months above) and the share of the surplus sterilised falls to `fx.absorb_steril`.
    ("fx.absorb_on", 0.0),
    ("fx.absorb_cover", 4.5),
    ("fx.absorb_tariff_cut", 0.5),
    ("fx.absorb_steril", 0.25),
    // A6: the ceiling's pivots: it bites when inflation is above `credit.cap_pi_pivot` (0.10) or unemployment below `credit.cap_u_trigger`
    // (0.045), and its unemployment term starts at `credit.cap_u_pivot` (0.05).
    ("credit.cap_pi_pivot", 0.10),
    ("credit.cap_u_pivot", 0.05),
    ("credit.cap_u_trigger", 0.045),
    // 1965 builds A5 (D-300): the shared ceiling of `credit.cap_all` was counted from a book taken after the month's investment (`book0`
    // was set after `invest`), so working capital, ordered projects, new and replacement term credit and the project bridge loans each
    // took a month's growth of their own. `credit.cap_strict` 1 = the book is taken at the start of the month and every capped route
    // (working capital included) shares one month's growth on it. `credit.cap_dfi_in` 1 = loans the development bank refinanced stay
    // in the book the growth ceiling counts (refinance freed the room it used, so the gross book grew by the refinance on top); they
    // stay outside the capital and liquidity ceilings either way. Both 0 = as before.
    ("credit.cap_strict", 0.0),
    ("credit.cap_dfi_in", 0.0),
    // 1965 builds A2 (D-301): the D47 Asian export recipes (`econ_world::BOOK_D47`) are export-book rows. 0 = not in the book.
    ("export.book_d47", 0.0),
    // 1965 builds A3 (D-302, M2 rest): why the export book piles reserves instead of growth. Export earnings are sterilised and the
    // credit ceiling, not foreign exchange, holds investment (and so machinery imports) down, so the surplus sits as reserves.
    // `fx.import_target_share` (> 0): the absorption ramp of `fx.absorb_on` is scaled by (target - imports/GDP) / 0.03, clipped to
    // 0-1, so it stops once the import bill reaches the target share of GDP (0 = no target, the ramp as before).
    // `fx.absorb_credit`: the credit-growth ceiling is raised by this much a year at full ramp (foreign-exchange-backed credit for
    // investment, whose machinery and inputs are imported; 0 = off).
    ("fx.import_target_share", 0.0),
    ("fx.absorb_credit", 0.0),
    // A1 (1965 builds wave 3, D-303; Neon answer 3, section 5): the growth-ceiling guards, all off at 0.
    // `prod.keff_primary`: a supply-led (primary) line's utilisation is read against its capital in use, capacity x max(1, supply
    // factor), and capped at this value (1.08 in Neon's note), so a good harvest or a high price is not read as a plant short of capital.
    ("prod.keff_primary", 0.0),
    // `construction.util_ceiling`: the top utilisation of the building trade (`building_good`: the capex construction good's makers, or
    // the recipes of ISIC section F goods), 1.35 in Neon's note (overtime and double shifts on site); at 0 the ordinary `umax`.
    ("construction.util_ceiling", 0.0),
    // `credit.mutual_guar`: a mutual guarantee fund covers this share of a small-firm pool's request outside its leverage room
    // (0.30 in Neon's note); the coverage test still applies.
    ("credit.mutual_guar", 0.0),
    // `labour.wage_guard`: wage growth a year is held to inflation plus productivity growth plus this margin (the 1972 wage-spiral
    // and export-margin guard; 0.02 in the growth road); at 0 no cap.
    ("labour.wage_guard", 0.0),
    // A1, the construction core (1965 builds wave 4, D-304; Neon answer 3, section 5.2), all off at 0.
    // `construction.trade_icor` / `construction.trade_build_months`: the building trade's own plant (mixers, lorries, scaffolding) takes
    // this ICOR and gestation (0.85 and 4 months in Neon's note) in place of the recipe file's 1.8-3.0 and 3-12, which are the ICORs of
    // the structures it builds.
    ("construction.trade_icor", 0.0),
    ("construction.trade_build_months", 0.0),
    // `construction.mob_advance`: owners pay the contractors this share of a new works project's value at its start (0.20 in Neon's
    // note), recouped from the project's monthly bills (the contractors pay that share of each bill until the advance is used).
    ("construction.mob_advance", 0.0),
    // `construction.mason_flow` / `construction.mason_trigger`: while construction wages exceed elementary wages by the trigger ratio
    // (1.2), the farm and headload routes into the construction trades may carry up to this share a month (0.025; the file's 0.008-0.010).
    ("construction.mason_flow", 0.0),
    ("construction.mason_trigger", 1.2),
    // `construction.overtime_markup`: the building trade's unit wage cost rises by this share of its utilisation above 1 (0.30 in
    // Neon's note: w (1 + 0.30 max(0, u - 1))), the overtime and gang premium of `construction.util_ceiling`.
    ("construction.overtime_markup", 0.0),
];

/// A1 (D-303, D-304): a good of the building trade: the capex construction good, or a good of an ISIC section F sector.
pub fn building_good(cfg: &CompiledConfig, g: usize) -> bool {
    cfg.capex_goods.is_some_and(|(c, _)| c == g) || cfg.sectors[cfg.goods[g].sector.ix()].id.starts_with('F')
}

/// Levers the engine declares itself, with their defaults; a config file may set any of them.
/// `fiscal.debt_gdp_target` below 0 means the file's `[fiscal]` value.
const ENGINE_LEVERS: [(&str, f64); 305] = [
    // Milestone 5. `labour.pop_growth_annual` and `construction.plan_capital_share` below 0 mean the file's value.
    ("labour.on", 0.0),
    ("labour.min_wage_rel", 0.0),
    ("labour.train_scale", 1.0),
    ("labour.gulf_rate", 0.0),
    ("labour.militancy", 0.0),
    ("labour.pop_growth_annual", -1.0),
    ("tfp.on", 1.0),
    ("tfp.base_scale", 1.0),
    ("tfp.edu_scale", 1.0),
    ("tfp.fdi_scale", 1.0),
    ("tfp.lbd_scale", 1.0),
    ("construction.on", 0.0),
    ("construction.pub_housing_budget", 0.0),
    ("construction.res_scale", 1.0),
    ("construction.plan_capital_share", -1.0),
    ("bank.resolution_mode", 0.0),
    ("fiscal.rule_on", 1.0),
    ("fiscal.debt_gdp_target", -1.0),
    ("pub.da_pass_through", 0.80),
    ("pub.employment_growth_annual", 0.0),
    ("pub.index_on", 1.0),
    ("plan.envelope_on", 1.0),
    ("own.comp_share", 1.0),
    ("firm.maint_scale", 1.0),
    // Milestone 7 (D-106): RBK sterilisation of excess bank reserves and the cover term of the managed crawl.
    ("rbk.sterilise_share", 0.0),
    ("rbk.res_target_mult", 1.25),
    ("fx.crawl_cover_k", 0.0),
    // Milestone 8: the crawl's floor on the rate (rupees per unit; 0 = none), development-bank refinance (Rs lakh a
    // year), and state utilities' automatic investment in short infrastructure.
    ("fx.min_rate", 0.0),
    ("credit.dfi_lakh_pa", 0.0),
    ("soe.auto_infra_on", 0.0),
    ("soe.auto_infra_util_thresh", 0.88),
    ("soe.auto_infra_fill_thresh", 0.95),
    ("soe.auto_infra_cap_gdp", 0.025),
    // Milestone 9A: concessional aid (Rs lakh a year: grants, and loans that add to ExtDebt), the terms of external
    // public debt, interest on the RBK's government bonds with its profit remitted, the Indian rupee's value against
    // the world unit (cutover 1; June 1966 0.6347), recorded world prices (below 0: whenever a history file is
    // attached), and the share of households' chitty claims written off in a month (a chitty crash).
    ("ext_aid.grant_lakh_pa", 0.0),
    ("ext_aid.loan_lakh_pa", 0.0),
    ("ext_debt.interest_rate", 0.035),
    ("ext_debt.amort_years", 25.0),
    ("rbk.bond_interest_on", 0.0),
    ("rbk.profit_remit_share", 0.85),
    ("india.rupee", 1.0),
    ("india.border_friction", 0.0),
    // Milestone 9.5 (D-178 fix): the ceiling on rest-of-world rice (`quota_good` from every region but the quota region), a
    // share of the month's home demand (0 = none), opened by the home price's log premium over the cheapest landed world
    // price: x clip(1 + gain x (premium - free), 1, mult_max). Core v3's `row.cap_share`, `row.cap_gain`, `row.prem_free`,
    // `row.cap_mult_max` (V3-50, V3-100): shipping, port and FX limits on maritime rice.
    ("world.row_rice_cap_share", 0.0),
    ("world.row_rice_cap_gain", 2.0),
    ("world.row_rice_prem_free", 0.25),
    ("world.row_rice_cap_mult_max", 4.0),
    ("world.recorded_prices_on", -1.0),
    ("inf.claim_writeoff", 0.0),
    // Milestone 9A.5B: the share of India rice imports settled in rupees, not convertible reserves (D-160; v3's
    // `india.settle_share`, V3-50), and the retail distribution margin on households' physical goods (D-161).
    ("india.rice_settle_share", 0.0),
    ("households.retail_margin_share", 0.0),
    // 1964 builds A11: the poverty measure v2 goes live from this month (YYYYMM; 999912 = never; before it the legacy figure is the
    // headline), the slope of the within-cell spread on the trailing 12-month unemployment, and 1 = the ration subsidy counts in means.
    ("pov.v2_live_from", 196401.0),
    ("pov.sigma_u_slope", 0.25),
    ("pov.include_ration", 1.0),
    // D-283: the mixture Ginis are recomputed every this many months (month number a multiple of it) and otherwise re-reported; 1 = every month.
    ("pov.gini_every", 12.0),
    // 1965 builds A11 (V3-475, D-305): the five-slab income tax (econ-engine `pit.rs`). Off by default. Thresholds Rs a year and marginal
    // rates (Option B, the Kerala Income Tax (Reform) Act, 1965); the employee Provident Fund deduction (share, cap as a share of income,
    // cap Rs a year); compliance (0 = calibrated at the first month from `tax.pit.calib_ym`, YYYYMM); 1 = the landowners' surplus is
    // merged into the slabs (0 = it stays on its agricultural income tax schedule); persons a household for surplus income (ESTIMATE).
    ("tax.pit.slab_on", 0.0),
    ("tax.pit.t1", 4000.0),
    ("tax.pit.t2", 10000.0),
    ("tax.pit.t3", 20000.0),
    ("tax.pit.t4", 40000.0),
    ("tax.pit.t5", 75000.0),
    ("tax.pit.r1", 0.06),
    ("tax.pit.r2", 0.15),
    ("tax.pit.r3", 0.25),
    ("tax.pit.r4", 0.35),
    ("tax.pit.r5", 0.45),
    ("tax.pit.pf_deduct_share", 1.0),
    ("tax.pit.pf_cap_share", 0.15),
    ("tax.pit.pf_cap_rs", 4500.0),
    ("tax.pit.compliance", 0.0),
    ("tax.pit.calib_ym", 196412.0),
    ("tax.pit.merge_ait", 0.0),
    ("tax.pit.hh_persons", 5.6),
    ("tax.pit.legacy_share", 1.0),
    ("tax.pit.eta_max", 1.0),
    ("tax.pit.sigma_mult", 1.0),
    // 1965 builds A10 (V3-476, D-306): the share of households' education need the state provides free (unaided schools converted by
    // Act 24; set by the bridge from the education core); 0 = none.
    ("edu.fee_relief", 0.0),
    // 1965 builds A9 (V3-477, D-307): local-body finance v2 (with `lb.on`): the five own-revenue heads, three grant streams with the
    // squeeze, the statutory attachment, borrowing caps, municipal bank borrowing (`lb.bank_borrow_on`), local payroll, the carve-out of
    // the households' own-revenue heads from the Treasury's household tax (`lb.carve_own`), and corporation upgrades from these months
    // (YYYYMM; 999912 = never; real record: Kozhikode 1962, Cochin 1967, ESTIMATE of the user's choice).
    ("lb.v2_on", 0.0),
    ("lb.carve_own", 1.0),
    ("lb.bank_borrow_on", 0.0),
    ("lb.corp.kozhikode_from", 999912.0),
    ("lb.corp.cochin_from", 999912.0),
    // Milestone 9A.5B (D-163): payments abroad with no goods-market counterpart, Rs lakh a year at cutover prices (v3's
    // households' direct imports and foreign services).
    ("ext.other_imports_lakh_pa", 0.0),
    // Milestone 9C: a multiplier on the Plan envelope (Core v3's `plan.scale` and the plan after the Second, mirrored
    // with its purchases), and foodgrain arriving in kind for the ration (Core v3's central wheat allotment, V3-50), as a
    // share of the month's ration entitlement, with the share of it that is aid (PL 480: free); the rest is paid abroad.
    ("plan.scale", 1.0),
    ("ration.inkind_share", 0.0),
    ("ration.inkind_aid_share", 1.0),
    // 1962 builds R1 (V3-292, D-215): the Food Security Corporation (Core v3's Act 20 of 1961, from 1 April 1962). 1 = the
    // Corporation owns the ration's books: issue payments and procurement are its flows, not the Treasury's, and a loss is
    // carried by its borrowing (`fsc.borrow_source` 0 banks, 1 Reserve Bank). Opening capital (Rs lakh, the equalisation
    // account), a Government grant a month and a debt takeover (the month's amount) are the Treasury's levers on it.
    // 1962 builds R4 (V3-295, D-216): the elasticity of a plant's labour requirement to its productivity (1 = all of a TFP gain saves
    // labour, the engine as it was; less = part of the gain is absorbed as more staff per unit, the labour-surplus economy's work-sharing).
    ("labour.emp_elasticity", 1.0),
    ("fsc.on", 0.0),
    ("fsc.borrow_source", 0.0),
    ("fsc.opening_capital_lakh", 443.0),
    ("fsc.grant_lakh", 0.0),
    ("fsc.debt_takeover_lakh", 0.0),
    // Milestone 9C: 1 = the reserve cover's import bill leaves out the India rice leg settled in rupees (Core v3's
    // convertible-import denominator, finance._cover_rule); 0 = every import.
    ("fx.cover_excl_settled", 0.0),
    // Milestone 9C: a corporate default wave (stress tests, scenarios): the month's share of every company's bank loans
    // written off against its bank's equity (the small-firm pool and state companies left out).
    ("bank.default_wave", 0.0),
    // 1963 builds W1 (D-217, A17): the FX priority waterfall. 1 = the import licences follow the Planning Board's four tiers:
    // essential food and emergency fuel (`fx.fuel_priority_share` of the month's fuel need) clear free; export-linked inputs
    // (and the port's own inputs) are ring-fenced up to `fx.export_input_retention` of the month's export earnings; Plan capital
    // goods and domestic intermediates (classes 1-2) are throttled linearly from 1 at `fx.licence_trigger_months` of reserve
    // cover to `fx.tier3_floor` at `fx.tier3_zero_months` + (trigger - zero) x floor; consumer goods and gold (classes 3-4) fall
    // smoothly to `fx.tier4_floor` at `fx.tier4_floor_months`. 0 = the 9A rule (D-142).
    ("fx.priority_waterfall_on", 0.0),
    ("fx.export_input_retention", 0.65),
    ("fx.licence_trigger_months", 3.0),
    ("fx.fuel_priority_share", 0.80),
    ("fx.tier3_floor", 0.35),
    ("fx.tier3_zero_months", 1.5),
    ("fx.tier4_floor", 0.10),
    ("fx.tier4_floor_months", 1.8),
    // The crisis route (D-218): cover under `fx.crisis_trigger_months` agrees an IMF stand-by (`bop.imf_standby_on`): `bop.imf_months`
    // of the import bill in `bop.imf_tranches` quarterly tranches (external debt at the common external rate), a step devaluation
    // `bop.imf_devalue`, and for `bop.imf_condition_months` the Bank Rate +`bop.imf_bank_rate_add` and the sales tax
    // +`bop.imf_sales_add`; no second stand-by within `bop.imf_reuse_gap_months`. The aid consortium (`bop.consortium_on`) lends
    // `bop.consortium_gdp_share` of GDP a year for `bop.consortium_months`, and while it does the licence targets of classes 1-4
    // close `fx.liberalise_step` of their gap to 1.
    ("fx.crisis_trigger_months", 2.0),
    ("fx.liberalise_step", 0.30),
    ("fx.auto_devalue_gap_months", 12.0),
    ("bop.imf_standby_on", 0.0),
    ("bop.imf_months", 2.0),
    ("bop.imf_tranches", 4.0),
    ("bop.imf_condition_months", 24.0),
    ("bop.imf_bank_rate_add", 0.02),
    ("bop.imf_sales_add", 0.015),
    ("bop.imf_devalue", 0.15),
    ("bop.imf_reuse_gap_months", 36.0),
    ("bop.consortium_on", 0.0),
    ("bop.consortium_gdp_share", 0.02),
    ("bop.consortium_months", 60.0),
    // 1963 builds A12-D fixes (D-222): the reserve and crawl rules. `bop.consortium_cover_cap` months (0 = none): the consortium lends
    // only to fill a gap, in full under the cap less one month and not at all at the cap; `rbk.prepay_share` of the usable reserves above
    // `rbk.cover_ceiling_months` of the import bill a month repays external debt early (0 = never); `fx.crawl_ppp_weight` (below 0 = the
    // config's) the share of the inflation gap the crawl passes; `fx.crawl_follow_trigger` 1 lifts the crawl's lower cover edge to the
    // waterfall's trigger plus `fx.crawl_margin_months`, `fx.crawl_k_low` the depreciation strength below that edge (a year per unit shortfall).
    ("bop.consortium_cover_cap", 0.0),
    ("rbk.prepay_share", 0.0),
    ("rbk.cover_ceiling_months", 6.0),
    ("fx.crawl_ppp_weight", -1.0),
    ("fx.crawl_follow_trigger", 0.0),
    ("fx.crawl_k_low", 0.0),
    ("fx.crawl_margin_months", 0.5),
    // D-223: India's tariff and border friction on Kerala's exports (v3's `m["india"]["tau_x"]`): the rupee price India pays is divided by (1 + this).
    ("india.export_tariff", 0.0),
    // D-224: the landed import price's direct weight in an importable good's price: max(`tradable_weight` (0 in the catalogue), this x the good's
    // opening import share `armington_share0`) (the law of one price for the imported part). 0 = the old rule (a 30% devaluation moved the consumer
    // index 3.3% in a year, through input costs and scarcity only).
    ("trade.landed_weight_scale", 0.0),
    // A19 (Neon's review of the 1963 build; D-225 to D-230), all off (or neutral) by default: the capacity-driven export order book
    // (`trade.eo_*`), the four-class structural import rule (`import.*`), the Plan's capital-goods imports, the Provident Fund as debt and
    // its payout, the tiered reserve rules (`rbk.prepay_*`, `bop.imf_cover_stop`, `rbk.sterilise_cover`, the surplus halt flag), the
    // pass-through spread (`trade.landed_pass_months`), the education and land productivity feeds (`tfp.*_feed*`) and DFI crowding-in.
    ("trade.eo_book_on", 0.0),
    ("trade.eo_comp_scale", 1.0),
    ("trade.eo_mkt_tau", 12.0),
    ("trade.eo_mkt_tau_fast", 6.0),
    ("trade.eo_gw_scale", 1.0),
    ("import.struct_on", 0.0),
    ("import.food_sigma", 0.35),
    ("import.int_sigma", 0.3),
    ("import.cap_sigma", 0.35),
    ("import.food_floor", 0.6),
    ("import.is_floor_int", 0.5),
    ("import.is_floor_mach", 0.55),
    ("plan.fx_import_on", 0.0),
    ("finance.pf_is_debt", 0.0),
    ("finance.pf_formal", 0.0),
    ("finance.pf_withdraw", 0.0),
    ("rbk.prepay_tiered_on", 0.0),
    ("rbk.prepay_short_cover", 6.0),
    ("rbk.prepay_short_share", 0.05),
    ("rbk.prepay_conc_cover", 9.5),
    ("rbk.prepay_conc_share", 0.02),
    ("bop.imf_cover_stop", 0.0),
    ("rbk.sterilise_cover", 0.0),
    ("rbk.cover_surplus_halt", 0.0),
    ("trade.landed_pass_months", 0.0),
    ("tfp.edu_feed_on", 0.0),
    ("tfp.edu_feed", 0.0),
    ("tfp.land_feed_on", 0.0),
    ("tfp.land_feed", 0.0),
    ("credit.dfi.crowd_in", 1.0),
    // D46 (export-led investment, D-231), all off by default: `export.inv_on` 1 = export margin pull on investment (`alpha_x` x the home
    // profit response, `risk_x` extra premium a year), market-access ceiling A[r] growing at `access_growth_light` / `_prawns` a year (times
    // the fill ramp) and atrophying at `access_decay`, capacity of an export-pulled line at most `max_growth` a year, pioneer plants
    // (`pioneer_units` a month, 0 = `pioneer_capex_lakh` Rs lakh at cutover prices; hurdle `pioneer_hurdle`, at most one per
    // `pioneer_gap_months`), `fdi_share` of the FDI pool to export lines, `dfi_first` (with the export test) development-bank priority,
    // `chi_inc` the exported share of export-pulled capacity.
    ("export.inv_on", 0.0),
    ("export.alpha_x", 1.0),
    ("export.risk_x", 0.04),
    ("export.access_growth_light", 0.35),
    ("export.access_growth_prawns", 0.25),
    ("export.access_decay", 0.10),
    ("export.max_growth", 0.40),
    ("export.pioneer_units", 0.0),
    ("export.pioneer_capex_lakh", 1500.0),
    ("export.pioneer_hurdle", 0.03),
    ("export.pioneer_gap_months", 24.0),
    ("export.fdi_share", 0.5),
    ("export.dfi_first", 1.0),
    ("export.chi_inc", 0.85),
    ("export.small_base_floor", 1.0),
    // D-232 (growth analysis F4): a company's project built under a civil or civic archetype (port, grid, water, hotels, shops, private
    // schools and hospitals) becomes the company's plant of its recipe when it finishes; 0 = the old rule, under which it added nothing.
    ("construction.company_plant_fix", 0.0),
    // D-240: a company short of a month's cost for a project under way draws a bridging term loan against the work done (engine fault fix:
    // a new company could not borrow at all and a project 99% done was scrapped). Off in the engine; the bridge turns it on from 1963-01.
    ("construction.bridge_loan", 0.0),
    // D-241: lenders value a company's plant at current prices (cutover book x CPI) in the leverage cap, not at 1961 prices against debts
    // in today's rupees (engine fault: inflation shrank every firm's borrowing room). Off in the engine; the bridge decides.
    ("finance.book_revalue", 0.0),
    // D-242 (Neon answer 2, section 2.2): the small-firm pools' payout share of profit (below 0 = each company's own, 0.75); when set, a
    // pool's cash is not swept out (family firms ploughed 60-75% back; ESTIMATE 0.35).
    ("firms.pool_payout", -1.0),
    // D-243 (Neon 2.2 item 3): the chitty and kuri channel. The informal sector's idle deposits are lent to small-firm pools short of bank
    // credit: at most `credit.chitty_draw` of its deposits a month, each pool up to `credit.chitty_lev` of its plant at current prices, at
    // `credit.chitty_rate` a year over 36 months (ESTIMATES: 0.08, 0.55, 0.16; Kerala's informal credit share about 80%, AIRDIS 1961-62).
    ("credit.chitty_on", 0.0),
    // D-245 (Neon answer 2, section 4 item 5): overtime and second shifts in trade, transport, finance and business services: a factor on
    // their recipes' top utilisation (`umax`, 1.1); 1.18 lifts it to 1.30 (ESTIMATE; Korean and Malaysian shops and lorries ran long hours).
    ("prod.svc_overtime", 1.0),
    // D-246 (engine fault): work-sharing (`labour.emp_elasticity` below 1) is a labour-surplus habit; it fades as the general pool's
    // unemployment falls from `labour.share_u_hi` to `labour.share_u_lo`, where every productivity gain saves labour (Korea and Taiwan:
    // employment grew 3-4% a year against output 9-10% once the surplus was absorbed). 0 = off.
    ("labour.share_fade", 0.0),
    ("labour.share_u_hi", 0.10),
    ("labour.share_u_lo", 0.04),
    // Neon answer 3, section 4.2: the informal-share and real-wage parts of the trigger (ESTIMATES 0.55, 0.20, 1.2).
    ("labour.share_inf_lo", 0.55),
    ("labour.share_inf_band", 0.20),
    // A15 (V3-442, D-282): what the informal share counts. 0 = the unplaced and unemployed of the general pool only (a tenth of it: farms, sheds and
    // shops were all "formal" plant here, so the fade died in 1963); 1 = every worker of the informal-type divisions (farm, headload, artisan, shop,
    // construction work) outside public posts, plus the unplaced and unemployed of the others.
    ("labour.share_inf_def", 0.0),
    ("labour.share_w_elast", 1.2),
    // D-247 (user 2026-12-06: Kerala's schooling of girls, and less stigma on women's paid work among the lower castes): women join the
    // labour force as a division's market tightens, at `labour.women_rate` points of the division's participation a year at full
    // tightness (unemployment at `labour.women_u_lo` or below; none at `labour.women_u_hi`), times the division's openness
    // (`econ_labour::WOMEN_OPEN`), up to `labour.women_cap` points. ESTIMATES: Korea's female participation rose about 3 points
    // 1963-72 and Malaysia's about 7 points 1957-70 (women are about half the working age: a division's rate moves half as much).
    // D-248 (Neon answer 2, section 4 item 4): scale economies in trade and transport. Their productivity rises with the volume of goods
    // the economy makes (farm, fish, forest, factory and building output at base prices against the 1962 opening), at
    // `tfp.trade_scale` (elasticity; 0 = off; ESTIMATE 0.20, the Verdoorn coefficient's lower range), at most `tfp.trade_scale_cap` a
    // year since the opening (ESTIMATE 0.02).
    // D-249 (user 2026-12-06: services cut off from the economy; Kerala's open border to Indian goods): every production line pays a
    // wholesale and transport margin, this share of the base value of the goods it buys (farm, fish, forest, mineral and factory goods,
    // made at home, imported, or brought in from other Indian states), to the trade sector (`households.retail_good`). The share Kerala's
    // traders keep (ESTIMATE 0.08: input-output trade margins on intermediate goods about 10-15%, less the part out-of-state traders and
    // lorry operators take). 0 = off.
    ("trade.input_margin", 0.0),
    // D-250 (Neon answer 4, 2.1-2.2): the wholesale and transport margin on production lines' goods inputs, by kind of good and source,
    // as a share of the base value (ESTIMATES from input-output margins: bulk farm, mineral and building goods 10% at home, 15% from other
    // Indian states, 10% from the sea; intermediates and fuels 7%, 10%, 8%; machinery 5%, 7%, 6%). Kerala keeps all of the home margin,
    // 0.90 of the sea margin (ocean freight is in the import price), and of the Indian margin 0.46 (bulk, mostly by rail), 0.56
    // (intermediates), 0.60 (machinery), with Kerala lorries carrying `trade.india_lorry_ker` (0.40) of the road leg. The rest stays
    // in the price of the goods (paid to the out-of-state traders through the import). `trade.freight_share` of what Kerala keeps is
    // freight, the rest wholesale. Off = 0; on replaces `trade.input_margin`.
    ("trade.margin_b2b_on", 0.0),
    ("trade.m_bulk_dom", 0.10),
    ("trade.m_bulk_ind", 0.15),
    ("trade.m_bulk_sea", 0.10),
    ("trade.m_int_dom", 0.07),
    ("trade.m_int_ind", 0.10),
    ("trade.m_int_sea", 0.08),
    ("trade.m_cap_dom", 0.05),
    ("trade.m_cap_ind", 0.07),
    ("trade.m_cap_sea", 0.06),
    ("trade.keep_sea", 0.90),
    ("trade.keep_ind_bulk", 0.46),
    ("trade.keep_ind_int", 0.56),
    ("trade.keep_ind_cap", 0.60),
    ("trade.india_lorry_ker", 0.40),
    ("trade.freight_share", 0.45),
    // D-251 (Neon answer 4, 2.3): bank output follows the loan book and deposits at constant 1962 spreads (loans 0.028, deposits 0.017
    // a year) plus account fees (0.0003 of deposits a month), deflated by the price level: `bank.fisim_share` of the banking output at
    // switch-on grows with that index. The banks pay for it out of their interest margin; the part used by companies is intermediate.
    ("bank.fisim_on", 0.0),
    ("bank.fisim_s_loan", 0.028),
    ("bank.fisim_s_dep", 0.017),
    ("bank.fisim_fee", 0.0003),
    ("bank.fisim_share", 0.9),
    // D-252 (Neon answer 4, 1.3 B): businesses buy passenger transport, repairs and hotel services in proportion to the growth of
    // non-farm output since switch-on (ESTIMATES 0.009, 0.005, 0.004 of its value), paid by the companies as running costs.
    ("svc.b2b_on", 0.0),
    ("svc.b2b_trans", 0.009),
    ("svc.b2b_repair", 0.005),
    ("svc.b2b_hotel", 0.004),
    // D-252 (Neon answer 4, 1.3 A): extra Engel slope of eating out, cinema and personal services, share points per unit of log living
    // standard since switch-on, taken from staple food (ESTIMATE 0.013: Neon's 0.023 less the 0.010 the living-standard tiers give). 0 = off.
    ("hh.engel_hosp", 0.0),
    // A1 (1963 builds; D45 DG-U2, a canon choice to date): wheat and kerosene on the ration card. The card sells `_cover` of a household's
    // purchases of the good at the market price less `_sub` of it; the Treasury pays the difference to the sellers. 0 = off.
    // A1b (user 2026-12-07: "add that as a company. A special vehicle company, such companies can be added in future for handling
    // government accounts like this"): from switch-on the Corporation is a state company of kind `spv` with its own deposits, bank loans
    // (Treasury-guaranteed) and depots and godowns (the warehousing line: staff, capacity, investment); the Treasury keeps the memo
    // account's bonds. Its depots handle `fsc.handling` of the value of the rice it issues (ESTIMATE 0.06: storage, transport to the
    // shops and the shops' commission). 0 = the memo account (as in 1962).
    // A14 (1963 builds; engine fault): replacement credit, ordered projects and the project bridge loans (D-240) lent outside the banks'
    // credit-growth ceiling (`credit.max_growth`, 18% a year net), so bank loans grew 40-48% a year from 1963 (peers' fastest single
    // year in the 1960s: Ceylon +31% in 1968, Malaysia +27% in 1961). 1 = they share the capped room. 0 = as before.
    ("credit.cap_all", 0.0),
    // A14 (1963 builds; engine fault): the small-firm pools paid out profit before depreciation (D-114), so all their replacement
    // was bank credit (about 300-390 a month in 1963 against repayments of about 60). 1 = they keep depreciation for replacement.
    ("firms.pool_keep_dep", 0.0),
    // A7 (1963 builds; engine fault): the corporation tax head also carries v3's residual heads (stamps and registration, motor
    // vehicles, land revenue, other duties; D-171) but was levied on company profit after interest, so it fell from 2.0% to 1.4% of GDP
    // 1963-72 as loan books grew (buoyancy 0.43; peers: Ceylon about 0.74, Malaysia about 1.56). 1 = the residual part is levied at
    // `tax.resid_rate` on taxable household spending (like the sales tax, reported apart), and the profit tax is cut by
    // `tax.resid_corp_cut`, the share of the head that was residual.
    ("tax.resid_on", 0.0),
    ("tax.resid_rate", 0.0),
    ("tax.resid_corp_cut", 0.5),
    // A29 (1964 builds; engine fault): the strike reputation's intensity is the month's lost days over a reference. The reference was
    // the first month with any lost days (a tiny base, so intensity ran 10-17x and cut foreign investment with no strikes). > 0 = this
    // calibrated reference (the sum of the sectors' lost-day shares counted as the normal level); 0 = the first month (old).
    ("fdi.strike_ref", 0.0),
    // A23 (1964 builds, D-270): agglomeration. All off until `cluster.on`.
    // A1 (1964 builds, D-273): local-body finance, off until `lb.on`.
    ("lb.on", 0.0),
    ("lb.own_gdp", 0.005),
    ("lb.tax_mult", 1.0),
    ("lb.grant_gdp", 0.005),
    ("lb.purp_mult", 1.0),
    ("lb.match_rate", 0.5),
    ("lb.carve", 1.0),
    ("lb.loan_lakh_pa", 0.0),
    ("lb.loan_rate", 0.055),
    ("lb.loan_term_months", 180.0),
    ("lb.cash_floor_months", 1.0),
    ("cluster.on", 0.0),
    ("cluster.mu_loc", 1.0),
    ("cluster.beta_loc", 0.75),
    ("cluster.beta_sup", 0.45),
    ("cluster.beta_start", 0.7),
    ("cluster.loc_cap", 0.22),
    ("cluster.theta_icor", 0.18),
    ("cluster.theta_build", 0.25),
    ("cluster.era_limits", 1.0),
    ("cluster.dfi_rate_cut", 0.025),
    ("fsc.spv_on", 0.0),
    ("fsc.handling", 0.06),
    ("ration.wheat_sub", 0.0),
    ("ration.wheat_cover", 0.6),
    ("ration.kero_sub", 0.0),
    ("ration.kero_cover", 0.5),
    ("tfp.trade_scale", 0.0),
    ("tfp.trade_scale_cap", 0.02),
    ("labour.women_on", 0.0),
    ("labour.women_rate", 0.0035),
    ("labour.women_cap", 0.03),
    ("labour.women_u_hi", 0.10),
    ("labour.women_u_lo", 0.05),
    ("credit.chitty_draw", 0.08),
    ("credit.chitty_lev", 0.55),
    ("credit.chitty_rate", 0.16),
    // D48 (D-233): the export-led manufacturing road, off by default. `export.fund_gap` 1 = a line whose export pull is positive orders
    // its whole plant gap (already held to the growth cap and the small-base floor) instead of `invest_kappa x pull` of its existing
    // plant, so a small line can grow; `export.book_wide` 1 = the new-industry lines with no 1962 plant (gloves, consumer electronics, chip
    // assembly, pharmaceuticals, auto components; `econ_world::BOOK_WIDE`) join the export book.
    ("export.fund_gap", 0.0),
    ("export.book_wide", 0.0),
    // D48 (D-233, M3): the preferential export credit rate, a year (below 0: off). Export-pulled plant and pioneers are judged at this rate
    // instead of the term lending rate, and the Treasury pays the banks the difference on the export-pulled plant's book value
    // (`export_subsidy_paid`), as Korea's export loans at 6.5% when ordinary loans cost 26% (1965-72).
    ("credit.export_rate", -1.0),
    // D48 (D-234): the export letter of credit as collateral. The share of a company's export-pulled investment wish that its lenders finance
    // outside the leverage and coverage gates (the order book secures it, as Korea's export L/C did from 1961); 0 = off.
    ("credit.export_lc", 0.0),
    // D48 (D-235): the learning curve of an export line. With `tfp.learn_on` 1 a book line's labour productivity is multiplied by
    // (K / K_ref)^(-log2 PR), K its plant and K_ref the larger of its baseline plant and one pioneer plant (plant stands in for cumulative
    // output, to which it is proportional on a steady growth path), capped at `tfp.learn_cap`. PR 0.85: Dutton and Thomas (1984), 108
    // studies, progress ratios mostly 0.75-0.90 (mode 0.81-0.82), taken at the upper side because it applies to labour cost only.
    // D48 (D-236): an incomes policy or tripartite pact: the price pass-through into wages (`phi_pi`, 0.70) is multiplied by this while it
    // is set (1 = none). Its political cost is the halt's to settle (unions' approval, strikes through `labour.militancy`).
    ("labour.index_scale", 1.0),
    // D49 (D-237): the banks' credit-growth ceiling a year (the config's `max_credit_growth_annual`, 0.18, when below 0). A policy of
    // financial deepening (Korea's 1965 interest reform: bank credit grew 30-50% a year in 1965-70) raises it.
    ("credit.max_growth", -1.0),
    // D49 (D-238): Kerala's own export lines, outside the Korean and Malaysian set: rubberwood plywood, cotton textiles, aluminium on cheap
    // hydro power, ship hulls, precision tools, petrochemicals and foreign tourism join the export book (`econ_world::BOOK_KERALA`).
    ("export.book_kerala", 0.0),
    // D49 (D-239): factory-entry training (FTZ-style short courses): scales the farm and unskilled surplus' routes into factory craft and
    // plant operation (0 = closed, the default; 1 = the full estimated flow).
    ("labour.factory_entry", 0.0),
    ("tfp.learn_on", 0.0),
    ("tfp.learn_progress", 0.85),
    ("tfp.learn_cap", 2.0),
    // 1963 builds W2 (D-219): the Plan ledger. `plan.ledger_on` 1 states the Plan as `plan.target_gdp_share` of the month's GDP
    // (`plan.mode` 0) or as `plan.envelope_crore_5yr` Rs crore of 1962 over five years from month index `plan.start_idx`, phased by
    // `plan.phase_1..5` (1), times `plan.scale`; allocated over nine classes (`plan.alloc.<class>`); `plan.quality` / the class's
    // overrun (x `plan.overrun_scale`, x (1 + `plan.delay_gamma` x the capital-goods licence shortfall)) of it builds; gestation
    // x `plan.gestation_scale`; `plan.rho_min` the floor of the FX and financing throttles; `plan.monetise_cap_gdp` the Reserve Bank's
    // monthly purchase of Treasury bills as a share of the month's GDP above which admissions slow. `finance.pf_rate` a Provident
    // Fund on payroll, paying `finance.pf_interest`.
    ("plan.ledger_on", 0.0),
    ("plan.mode", 0.0),
    ("plan.target_gdp_share", 0.051),
    ("plan.envelope_crore_5yr", 195.0),
    ("plan.start_idx", 20.0),
    ("plan.phase_1", 0.15),
    ("plan.phase_2", 0.18),
    ("plan.phase_3", 0.21),
    ("plan.phase_4", 0.23),
    ("plan.phase_5", 0.23),
    ("plan.quality", 0.85),
    ("plan.overrun_scale", 1.0),
    ("plan.delay_gamma", 0.5),
    ("plan.gestation_scale", 1.0),
    ("plan.rho_min", 0.15),
    ("plan.monetise_cap_gdp", 0.02),
    ("finance.pf_rate", 0.0),
    ("finance.pf_interest", 0.04),
    // 1963 builds W3 (D-220): the regional FDI pool as a historical ramp, Rs lakh a month: `fdi.pool_1963_66` until 1966, `fdi.pool_1967_71`
    // to 1971 (Kaohsiung and Masan), `fdi.pool_1972_76` from 1972 (Penang and Singapore), growing at `pool_growth_annual` after 1976.
    // 1963 builds W4 (D-221): bounded policy-linked productivity. 1 = a recipe's productivity growth is the base drift, schooling, FDI and
    // export learning terms plus technology imports (machinery and `tech.licence_open` licensing, scaled by `tfp.tech_imp_scale`) and the
    // development bank (`tfp.dfi_scale`, +/- by `dfi.export_test_on`), then bounded: (1 - A/frontier) x gmax x tanh(raw / gmax), the
    // frontier growing `tfp.front_growth` a year from a start ratio `tfp.a0_mfg` / `tfp.a0_other`; `tfp.infra_scale` scales the level gain
    // from the Plan's commissioned power, roads, port and irrigation.
    ("tfp.bounded_on", 0.0),
    ("tfp.front_growth", 0.0175),
    ("tfp.a0_mfg", 0.30),
    ("tfp.a0_other", 0.40),
    ("tfp.gmax_mfg", 0.045),
    ("tfp.gmax_agri", 0.025),
    ("tfp.gmax_serv", 0.020),
    ("tfp.tech_imp_scale", 1.0),
    ("tech.licence_open", 0.25),
    ("tfp.dfi_scale", 1.0),
    ("dfi.export_test_on", 0.0),
    ("tfp.infra_scale", 1.0),
    ("fdi.pool_ramp_on", 0.0),
    ("fdi.pool_1963_66", 150.0),
    ("fdi.pool_1967_71", 450.0),
    ("fdi.pool_1972_76", 1200.0),
    ("plan.alloc.power_hydro", 0.15),
    ("plan.alloc.power_thermal", 0.05),
    ("plan.alloc.irrigation", 0.15),
    ("plan.alloc.roads_transport", 0.17),
    ("plan.alloc.ports", 0.05),
    ("plan.alloc.fertiliser_chem", 0.08),
    ("plan.alloc.public_factories", 0.15),
    ("plan.alloc.schools", 0.12),
    ("plan.alloc.hospitals", 0.08),
];

/// (prefix, default) of the lever families declared for every company.
pub const COMPANY_FAMILIES: [(&str, f64); N_COMPANY_LEVERS] = [
    ("soe.price_cap_rel.", 0.0),
    ("soe.min_util.", 0.0),
    ("soe.capex_inject.", 0.0),
    ("own.state.", -1.0),
];

const FX_CLASS_NAMES: [&str; 5] = ["food_essential", "intermediate", "capital_machinery", "consumer", "luxury"];

#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct CompiledConfig {
    pub engine: EngineParams,
    pub goods: Vec<Good>,
    pub recipes: Vec<Recipe>,
    pub needs: Vec<Need>,
    pub sol_tiers: Vec<SolTier>,
    pub buffer: BufferStock,
    pub levers: Vec<Lever>,
    /// (lever, annual drift) pairs (`[lever_drift]`).
    pub lever_drift: Vec<(usize, f64)>,
    /// Development paths: (id, recipes).
    pub paths: Vec<(String, Vec<usize>)>,
    /// A23, A19 (1964 builds): the agglomeration tables and the recipe variants.
    #[serde(default)]
    pub cluster: crate::cluster::ClusterTables,
    pub core: CoreLevers,
    /// 1964 builds: indices of `B64_LEVERS` in the lever table (`bl::NAME`).
    #[serde(default)]
    pub b64: Vec<usize>,
    pub cells: Cells,
    pub opening: Opening,
    pub cutover: CutoverTargets,
    /// Recipe indices by stage.
    pub stages: Vec<Vec<usize>>,
    pub floor_staple: usize,
    pub floor_fuel: usize,
    /// The good of the ration-priority need, if there is one.
    pub ration_good: Option<usize>,
    /// (recipe, input good, lever): the share of this recipe's need of the input served ahead of everyone.
    pub dom_priority: Vec<(usize, usize, usize)>,
    pub good_levers: Vec<GoodLevers>,
    /// By company id, for every company in the files.
    pub company_levers: BTreeMap<String, CompanyLevers>,
    /// Sector registry, indexed by `SectorId`.
    pub sectors: Vec<Sector>,
    /// Labour groups, indexed by `LabourId`.
    pub labour_groups: Vec<String>,
    /// Labour divisions' behaviour, mobility edges and the `[labour]` block.
    pub labour: LabourCfg,
    pub construction: ConstructionCfg,
    pub spatial: SpatialCfg,
    /// Directed-credit weight levers by `SectorId`: the legacy sector's, then the sector's own if it has one.
    pub directed: Vec<(usize, Option<usize>)>,
    pub underwriting: Underwriting,
    pub distress: Distress,
    pub resolution: Resolution,
    pub fiscal: Fiscal,
    /// (construction good, machinery good) when capital spending is demand for goods.
    pub capex_goods: Option<(usize, usize)>,
    pub plan_good: usize,
    /// Milestone 8.5 (D-135): the head-office good the larger companies buy (`firms.hq_good`).
    pub hq_good: Option<usize>,
    pub firms: FirmParams,
    pub fdi: FdiParams,
    pub fdi_recipes: Vec<usize>,
    /// Milestone 9.5 (D-195 fix): non-importable goods `open_recipe` put into a CES input group at run time. Their
    /// weight in every group is phased in with their domestic supply (`econ_prod::ces_phase`), so an option with no
    /// plant takes no share of the group.
    #[serde(default)]
    pub ces_phased: Vec<usize>,
    pub companies: Vec<RawCompany>,
    pub finance: FinanceParams,
    pub portfolio: PortfolioParams,
    pub banks: Vec<RawBank>,
    pub world: World,
    /// Milestone 8: household adoption rules, and the recipes `soe.auto_infra_on` reviews.
    pub households: crate::raw::HouseholdParams,
    pub local_bodies: crate::raw::LocalBodiesParams,
    pub auto_infra: Vec<usize>,
}

fn invalid<T>(msg: impl Into<String>) -> Result<T, ConfigError> {
    Err(ConfigError::Invalid(msg.into()))
}

fn require(ok: bool, msg: impl Into<String>) -> Result<(), ConfigError> {
    if ok {
        Ok(())
    } else {
        invalid(msg)
    }
}

fn sorted_unique<T>(mut v: Vec<T>, key: impl Fn(&T) -> &str, what: &str) -> Result<Vec<T>, ConfigError> {
    v.sort_by(|a, b| key(a).cmp(key(b)));
    if let Some(w) = v.windows(2).find(|w| key(&w[0]) == key(&w[1])) {
        return invalid(format!("duplicate {what} id {}", key(&w[0])));
    }
    Ok(v)
}

fn sum_to_one(xs: impl IntoIterator<Item = f64>, what: &str) -> Result<(), ConfigError> {
    let s: f64 = xs.into_iter().sum();
    if (s - 1.0).abs() <= 1e-6 {
        Ok(())
    } else {
        Err(ConfigError::InvalidShareSum(format!("{what} sums to {s}")))
    }
}

fn parse_month(s: &str) -> Result<i32, ConfigError> {
    let parts = s.split_once('-').and_then(|(y, m)| Some((y.parse::<i32>().ok()?, m.parse::<u8>().ok()?)));
    match parts {
        Some((y, m)) if (1..=12).contains(&m) => Ok(month_index(y, m)),
        _ => invalid(format!("lever date {s} is not YYYY-MM")),
    }
}

/// Stage = longest chain of input producers below a recipe. An input whose producer is already on the chain
/// (a cycle) is drawn from opening stock instead.
fn graph_stages(recipes: &[Recipe], n_goods: usize) -> Vec<usize> {
    let mut producers = vec![Vec::new(); n_goods];
    // A2 (D-301): an appended recipe does not deepen the stages of the catalogue's recipes (their order of clearing is kept).
    for (r, rec) in recipes.iter().enumerate().filter(|(_, rec)| !rec.appended) {
        producers[rec.output].push(r);
        for b in &rec.byproducts {
            producers[b.good].push(r);
        }
    }
    fn depth(r: usize, rs: &[Recipe], prod: &[Vec<usize>], memo: &mut [Option<usize>], open: &mut [bool]) -> usize {
        if let Some(d) = memo[r] {
            return d;
        }
        open[r] = true;
        let inputs: Vec<usize> = rs[r]
            .essential
            .iter()
            .map(|i| i.good)
            .chain(rs[r].ces.iter().flat_map(|g| g.items.iter().map(|x| x.0)))
            .collect();
        let mut d = 0;
        for g in inputs {
            for &p in &prod[g] {
                if !open[p] {
                    d = d.max(depth(p, rs, prod, memo, open) + 1);
                }
            }
        }
        open[r] = false;
        memo[r] = Some(d);
        d
    }
    let mut memo = vec![None; recipes.len()];
    let mut open = vec![false; recipes.len()];
    (0..recipes.len()).map(|r| depth(r, recipes, &producers, &mut memo, &mut open)).collect()
}

/// Makes `(1 + markup) * unit cost == base price` at base input prices and a wage index of 1. The markup is solved
/// first; if inputs and wage already exceed the price, the markup is set to the minimum and the wage is solved.
fn calibrate_cutover(recipes: &mut [Recipe], goods: &[RawGood], min_markup: f64) -> Result<(), ConfigError> {
    for r in recipes.iter_mut() {
        let mut materials: f64 = r.essential.iter().map(|i| i.qty * goods[i.good].base_price).sum();
        for group in &r.ces {
            let total: f64 = group.items.iter().map(|x| x.1).sum();
            materials += group.items.iter().map(|&(g, a)| group.qty * a / total * goods[g].base_price).sum::<f64>();
        }
        let price = goods[r.output].base_price;
        let markup = price / (materials + r.wage_per_unit).max(1e-12) - 1.0;
        if markup >= min_markup {
            r.markup = markup;
        } else {
            r.markup = min_markup;
            r.wage_per_unit = price / (1.0 + min_markup) - materials;
            require(
                r.wage_per_unit >= 0.0,
                format!("recipe {}: its inputs cost more than its base price allows", r.id),
            )?;
        }
    }
    Ok(())
}

pub(crate) fn compile(raw: RawConfig) -> Result<CompiledConfig, ConfigError> {
    let e = &raw.engine;
    let bs = &raw.buffer_stock;
    require(e.base_year == 1961 && e.base_month == 12, "the cutover month is fixed at 1961-12")?;
    require(e.price_floor > 0.0, "price_floor must be > 0")?;
    require(e.ledger_tol > 0.0, "ledger_tol must be > 0")?;
    require(bs.theta_y > 0.0 && bs.theta_y <= 1.0, "theta_y must be in (0, 1]")?;
    require(bs.by_class.alpha2.iter().all(|&a| a > 0.0 && a < 1.0), "alpha2 must be in (0, 1)")?;
    require(bs.by_class.within_cell_sigma.iter().all(|&s| s > 0.0), "within_cell_sigma must be > 0")?;
    require(bs.subsistence_rs_head0 > 0.0, "subsistence_rs_head0 must be > 0")?;

    // Levers (BTreeMap keys are already sorted). Families are declared for every good, so that a misspelt member
    // is still an unknown lever.
    let e0 = &raw.engine;
    let mut declared = raw.levers.clone();
    for g in &raw.good {
        for (prefix, default) in GOOD_FAMILIES {
            declared.entry(format!("{prefix}{}", g.id)).or_insert(RawLever { default, changes: Vec::new() });
        }
    }
    require(e0.sector_names.len() == N_LEGACY_SECTORS, "engine.sector_names needs 13 names")?;
    // With no registry the legacy sectors are the registry.
    let sectors: Vec<Sector> = if raw.sector.is_empty() {
        e0.sector_names.iter().enumerate().map(|(i, s)| Sector { id: s.clone(), legacy: i }).collect()
    } else {
        sorted_unique(raw.sector.clone(), |s| &s.id, "sector")?
            .into_iter()
            .map(|s| Sector { id: s.id, legacy: s.legacy_13_sector as usize })
            .collect()
    };
    require(sectors.len() <= u16::MAX as usize, "too many sectors")?;
    require(sectors.iter().all(|s| s.legacy < N_LEGACY_SECTORS), "a sector's legacy_13_sector is out of range")?;
    let labour = compile_labour(&raw.labour_division, &raw.mobility_edge, raw.labour.clone())?;
    let labour_groups: Vec<String> = labour.divisions.iter().map(|d| d.id.clone()).collect();
    require(labour_groups.len() <= u8::MAX as usize, "too many labour groups")?;
    for (name, default) in ENGINE_LEVERS.iter().chain(B64_LEVERS.iter()).copied() {
        declared.entry(name.to_string()).or_insert(RawLever { default, changes: Vec::new() });
    }
    for s in &sectors {
        declared.entry(format!("bank.directed_weight.{}", s.id)).or_insert(RawLever { default: 1.0, changes: Vec::new() });
    }
    for s in &e0.sector_names {
        declared.entry(format!("bank.directed_weight.{s}")).or_insert(RawLever { default: 1.0, changes: Vec::new() });
    }
    for co in &raw.company {
        for (prefix, default) in COMPANY_FAMILIES {
            declared.entry(format!("{prefix}{}", co.id)).or_insert(RawLever { default, changes: Vec::new() });
        }
    }
    let mut levers = Vec::new();
    for (name, l) in &declared {
        let mut changes = l
            .changes
            .iter()
            .map(|c| Ok((parse_month(&c.from)?, c.value)))
            .collect::<Result<Vec<_>, ConfigError>>()?;
        changes.sort_by_key(|c| c.0);
        require(
            l.default.is_finite() && changes.iter().all(|c| c.1.is_finite()),
            format!("lever {name} is not finite"),
        )?;
        levers.push(Lever { name: name.clone(), default: l.default, changes });
    }
    let lever = |n: &str| {
        levers
            .binary_search_by(|l| l.name.as_str().cmp(n))
            .map_err(|_| ConfigError::UnknownLever(n.to_string()))
    };
    let lever_drift = raw
        .lever_drift
        .iter()
        .map(|(n, g)| {
            require(g.is_finite() && *g > -0.5 && *g < 0.5, format!("lever_drift {n}"))?;
            Ok((lever(n)?, *g))
        })
        .collect::<Result<Vec<_>, ConfigError>>()?;
    let core = CoreLevers {
        pit_scale: lever("tax.pit_scale")?,
        sales_rate: lever("tax.sales_rate")?,
        ration_price: lever("ration.issue_price")?,
        ration_qty: lever("ration.qty_per_ae")?,
        ration_offtake: lever("ration.offtake")?,
        tariff: lever("import.tariff_default")?,
        fx_regime: lever("fx.regime")?,
        fx_peg: lever("fx.peg_rate")?,
        fx_auto_on: lever("fx.auto_devalue_on")?,
        fx_auto_step: lever("fx.auto_devalue_step")?,
        quota: lever("trade.india_rice_quota")?,
        bank_rate: lever("rbk.bank_rate")?,
        rate_cap: lever("bank.rate_cap")?,
        crr: lever("rbk.crr")?,
        slr: lever("rbk.slr")?,
        corp_rate: lever("tax.corp_rate")?,
        invest_scale: lever("invest.scale")?,
        bailout: lever("soe.bailout_on")?,
        fdi_on: lever("fdi.endo_on")?,
        fdi_ftz: lever("fdi.ftz")?,
        fdi_holiday: lever("fdi.tax_holiday")?,
        fdi_unrest: lever("fdi.unrest")?,
        pi_override: lever("finance.pi_e_override")?,
        trust_override: lever("finance.bank_trust_override")?,
        capital_cap: lever("fx.capital_licence_cap")?,
        gold_cap: lever("fx.gold_licence_cap")?,
        resolution_mode: lever("bank.resolution_mode")?,
        fiscal_on: lever("fiscal.rule_on")?,
        debt_target: lever("fiscal.debt_gdp_target")?,
        da_pass_through: lever("pub.da_pass_through")?,
        pub_employment: lever("pub.employment_growth_annual")?,
        pub_index_on: lever("pub.index_on")?,
        plan_on: lever("plan.envelope_on")?,
        plan_scale: lever("plan.scale")?,
        ration_inkind: lever("ration.inkind_share")?,
        ration_inkind_aid: lever("ration.inkind_aid_share")?,
        emp_elast: lever("labour.emp_elasticity")?,
        fsc_on: lever("fsc.on")?,
        fsc_source: lever("fsc.borrow_source")?,
        fsc_capital: lever("fsc.opening_capital_lakh")?,
        fsc_grant: lever("fsc.grant_lakh")?,
        fsc_takeover: lever("fsc.debt_takeover_lakh")?,
        fsc_spv: lever("fsc.spv_on")?,
        credit_cap_all: lever("credit.cap_all")?,
        pool_keep_dep: lever("firms.pool_keep_dep")?,
        resid_on: lever("tax.resid_on")?,
        resid_rate: lever("tax.resid_rate")?,
        resid_corp_cut: lever("tax.resid_corp_cut")?,
        strike_ref: lever("fdi.strike_ref")?,
        lb_on: lever("lb.on")?,
        lb_own: lever("lb.own_gdp")?,
        lb_tax_mult: lever("lb.tax_mult")?,
        lb_grant: lever("lb.grant_gdp")?,
        lb_purp: lever("lb.purp_mult")?,
        lb_match: lever("lb.match_rate")?,
        lb_carve: lever("lb.carve")?,
        lb_loan: lever("lb.loan_lakh_pa")?,
        lb_rate: lever("lb.loan_rate")?,
        lb_term: lever("lb.loan_term_months")?,
        lb_floor: lever("lb.cash_floor_months")?,
        cl_on: lever("cluster.on")?,
        cl_mu: lever("cluster.mu_loc")?,
        cl_beta_loc: lever("cluster.beta_loc")?,
        cl_beta_sup: lever("cluster.beta_sup")?,
        cl_beta_start: lever("cluster.beta_start")?,
        cl_loc_cap: lever("cluster.loc_cap")?,
        cl_theta_icor: lever("cluster.theta_icor")?,
        cl_theta_build: lever("cluster.theta_build")?,
        cl_era: lever("cluster.era_limits")?,
        cl_dfi_cut: lever("cluster.dfi_rate_cut")?,
        fsc_handling: lever("fsc.handling")?,
        cover_excl_settled: lever("fx.cover_excl_settled")?,
        default_wave: lever("bank.default_wave")?,
        comp_share: lever("own.comp_share")?,
        maint_scale: lever("firm.maint_scale")?,
        labour_on: lever("labour.on")?,
        min_wage_rel: lever("labour.min_wage_rel")?,
        train_scale: lever("labour.train_scale")?,
        gulf_rate: lever("labour.gulf_rate")?,
        militancy: lever("labour.militancy")?,
        index_scale: lever("labour.index_scale")?,
        credit_maxg: lever("credit.max_growth")?,
        factory_entry: lever("labour.factory_entry")?,
        pop_growth: lever("labour.pop_growth_annual")?,
        tfp_on: lever("tfp.on")?,
        tfp_base: lever("tfp.base_scale")?,
        tfp_edu: lever("tfp.edu_scale")?,
        tfp_fdi: lever("tfp.fdi_scale")?,
        tfp_lbd: lever("tfp.lbd_scale")?,
        construction_on: lever("construction.on")?,
        pub_housing: lever("construction.pub_housing_budget")?,
        res_scale: lever("construction.res_scale")?,
        plan_capital: lever("construction.plan_capital_share")?,
        sterilise: lever("rbk.sterilise_share")?,
        res_target: lever("rbk.res_target_mult")?,
        crawl_cover_k: lever("fx.crawl_cover_k")?,
        fx_min_rate: lever("fx.min_rate")?,
        dfi: lever("credit.dfi_lakh_pa")?,
        infra_on: lever("soe.auto_infra_on")?,
        infra_util: lever("soe.auto_infra_util_thresh")?,
        infra_fill: lever("soe.auto_infra_fill_thresh")?,
        infra_cap: lever("soe.auto_infra_cap_gdp")?,
        ext_grant: lever("ext_aid.grant_lakh_pa")?,
        ext_loan: lever("ext_aid.loan_lakh_pa")?,
        ext_rate: lever("ext_debt.interest_rate")?,
        ext_amort: lever("ext_debt.amort_years")?,
        rbk_bond_interest: lever("rbk.bond_interest_on")?,
        rbk_remit: lever("rbk.profit_remit_share")?,
        india_rupee: lever("india.rupee")?,
        india_friction: lever("india.border_friction")?,
        row_cap_share: lever("world.row_rice_cap_share")?,
        row_cap_gain: lever("world.row_rice_cap_gain")?,
        row_prem_free: lever("world.row_rice_prem_free")?,
        row_cap_mult_max: lever("world.row_rice_cap_mult_max")?,
        recorded_prices: lever("world.recorded_prices_on")?,
        inf_writeoff: lever("inf.claim_writeoff")?,
        rice_settle: lever("india.rice_settle_share")?,
        retail_margin: lever("households.retail_margin_share")?,
        ext_other: lever("ext.other_imports_lakh_pa")?,
        prio_on: lever("fx.priority_waterfall_on")?,
        prio_retention: lever("fx.export_input_retention")?,
        prio_trigger: lever("fx.licence_trigger_months")?,
        prio_fuel: lever("fx.fuel_priority_share")?,
        prio_t3_floor: lever("fx.tier3_floor")?,
        prio_t3_zero: lever("fx.tier3_zero_months")?,
        prio_t4_floor: lever("fx.tier4_floor")?,
        prio_t4_months: lever("fx.tier4_floor_months")?,
        crisis_months: lever("fx.crisis_trigger_months")?,
        liberalise: lever("fx.liberalise_step")?,
        devalue_gap: lever("fx.auto_devalue_gap_months")?,
        imf_on: lever("bop.imf_standby_on")?,
        imf_months: lever("bop.imf_months")?,
        imf_tranches: lever("bop.imf_tranches")?,
        imf_cond_months: lever("bop.imf_condition_months")?,
        imf_rate_add: lever("bop.imf_bank_rate_add")?,
        imf_sales_add: lever("bop.imf_sales_add")?,
        imf_devalue: lever("bop.imf_devalue")?,
        imf_gap: lever("bop.imf_reuse_gap_months")?,
        cons_on: lever("bop.consortium_on")?,
        cons_share: lever("bop.consortium_gdp_share")?,
        cons_months: lever("bop.consortium_months")?,
        cons_cap: lever("bop.consortium_cover_cap")?,
        prepay_share: lever("rbk.prepay_share")?,
        cover_ceiling: lever("rbk.cover_ceiling_months")?,
        crawl_ppp: lever("fx.crawl_ppp_weight")?,
        crawl_follow: lever("fx.crawl_follow_trigger")?,
        crawl_k_low: lever("fx.crawl_k_low")?,
        crawl_margin: lever("fx.crawl_margin_months")?,
        india_export_tariff: lever("india.export_tariff")?,
        pass_mult: lever("trade.landed_weight_scale")?,
        eo_book: lever("trade.eo_book_on")?,
        eo_comp: lever("trade.eo_comp_scale")?,
        eo_tau: lever("trade.eo_mkt_tau")?,
        eo_tau_fast: lever("trade.eo_mkt_tau_fast")?,
        eo_gw: lever("trade.eo_gw_scale")?,
        imp_struct: lever("import.struct_on")?,
        imp_food_sigma: lever("import.food_sigma")?,
        imp_int_sigma: lever("import.int_sigma")?,
        imp_cap_sigma: lever("import.cap_sigma")?,
        imp_food_floor: lever("import.food_floor")?,
        imp_floor_int: lever("import.is_floor_int")?,
        imp_floor_mach: lever("import.is_floor_mach")?,
        plan_fx_import: lever("plan.fx_import_on")?,
        pf_is_debt: lever("finance.pf_is_debt")?,
        pf_formal: lever("finance.pf_formal")?,
        pf_withdraw: lever("finance.pf_withdraw")?,
        prepay_tiered: lever("rbk.prepay_tiered_on")?,
        prepay_short_cover: lever("rbk.prepay_short_cover")?,
        prepay_short_share: lever("rbk.prepay_short_share")?,
        prepay_conc_cover: lever("rbk.prepay_conc_cover")?,
        prepay_conc_share: lever("rbk.prepay_conc_share")?,
        imf_cover_stop: lever("bop.imf_cover_stop")?,
        sterilise_cover: lever("rbk.sterilise_cover")?,
        surplus_halt: lever("rbk.cover_surplus_halt")?,
        landed_pass: lever("trade.landed_pass_months")?,
        edu_feed_on: lever("tfp.edu_feed_on")?,
        edu_feed: lever("tfp.edu_feed")?,
        land_feed_on: lever("tfp.land_feed_on")?,
        land_feed: lever("tfp.land_feed")?,
        dfi_crowd: lever("credit.dfi.crowd_in")?,
        xi_on: lever("export.inv_on")?,
        cons_plant_fix: lever("construction.company_plant_fix")?,
        cons_bridge: lever("construction.bridge_loan")?,
        book_reval: lever("finance.book_revalue")?,
        pool_payout: lever("firms.pool_payout")?,
        chitty_on: lever("credit.chitty_on")?,
        svc_overtime: lever("prod.svc_overtime")?,
        share_fade: lever("labour.share_fade")?,
        share_u_hi: lever("labour.share_u_hi")?,
        share_u_lo: lever("labour.share_u_lo")?,
        share_inf_lo: lever("labour.share_inf_lo")?,
        share_inf_band: lever("labour.share_inf_band")?,
        share_inf_def: lever("labour.share_inf_def")?,
        share_w_elast: lever("labour.share_w_elast")?,
        women_on: lever("labour.women_on")?,
        trade_scale: lever("tfp.trade_scale")?,
        input_margin: lever("trade.input_margin")?,
        b2b_on: lever("trade.margin_b2b_on")?,
        b2b_m: [
            lever("trade.m_bulk_dom")?,
            lever("trade.m_bulk_ind")?,
            lever("trade.m_bulk_sea")?,
            lever("trade.m_int_dom")?,
            lever("trade.m_int_ind")?,
            lever("trade.m_int_sea")?,
            lever("trade.m_cap_dom")?,
            lever("trade.m_cap_ind")?,
            lever("trade.m_cap_sea")?,
        ],
        b2b_keep_sea: lever("trade.keep_sea")?,
        b2b_keep_ind: [lever("trade.keep_ind_bulk")?, lever("trade.keep_ind_int")?, lever("trade.keep_ind_cap")?],
        b2b_lorry: lever("trade.india_lorry_ker")?,
        b2b_freight: lever("trade.freight_share")?,
        fisim_on: lever("bank.fisim_on")?,
        fisim_s_loan: lever("bank.fisim_s_loan")?,
        fisim_s_dep: lever("bank.fisim_s_dep")?,
        fisim_fee: lever("bank.fisim_fee")?,
        fisim_share: lever("bank.fisim_share")?,
        svc_b2b_on: lever("svc.b2b_on")?,
        svc_b2b_mu: [lever("svc.b2b_trans")?, lever("svc.b2b_repair")?, lever("svc.b2b_hotel")?],
        engel_hosp: lever("hh.engel_hosp")?,
        ration_x: [
            (lever("ration.wheat_sub")?, lever("ration.wheat_cover")?),
            (lever("ration.kero_sub")?, lever("ration.kero_cover")?),
        ],
        trade_scale_cap: lever("tfp.trade_scale_cap")?,
        women_rate: lever("labour.women_rate")?,
        women_cap: lever("labour.women_cap")?,
        women_u_hi: lever("labour.women_u_hi")?,
        women_u_lo: lever("labour.women_u_lo")?,
        chitty_draw: lever("credit.chitty_draw")?,
        chitty_lev: lever("credit.chitty_lev")?,
        chitty_rate: lever("credit.chitty_rate")?,
        xi_fund_gap: lever("export.fund_gap")?,
        xi_wide: lever("export.book_wide")?,
        xi_kerala: lever("export.book_kerala")?,
        xi_credit: lever("credit.export_rate")?,
        xi_lc: lever("credit.export_lc")?,
        learn_on: lever("tfp.learn_on")?,
        learn_pr: lever("tfp.learn_progress")?,
        learn_cap: lever("tfp.learn_cap")?,
        xi_alpha: lever("export.alpha_x")?,
        xi_risk: lever("export.risk_x")?,
        xi_ag_light: lever("export.access_growth_light")?,
        xi_ag_prawn: lever("export.access_growth_prawns")?,
        xi_decay: lever("export.access_decay")?,
        xi_maxg: lever("export.max_growth")?,
        xi_units: lever("export.pioneer_units")?,
        xi_capex: lever("export.pioneer_capex_lakh")?,
        xi_hurdle: lever("export.pioneer_hurdle")?,
        xi_gap_m: lever("export.pioneer_gap_months")?,
        xi_fdi: lever("export.fdi_share")?,
        xi_dfi_first: lever("export.dfi_first")?,
        xi_chi: lever("export.chi_inc")?,
        xi_floor: lever("export.small_base_floor")?,
        plan_ledger: lever("plan.ledger_on")?,
        plan_mode: lever("plan.mode")?,
        plan_share: lever("plan.target_gdp_share")?,
        plan_envelope: lever("plan.envelope_crore_5yr")?,
        plan_start: lever("plan.start_idx")?,
        plan_phase: [lever("plan.phase_1")?, lever("plan.phase_2")?, lever("plan.phase_3")?, lever("plan.phase_4")?, lever("plan.phase_5")?],
        plan_quality: lever("plan.quality")?,
        plan_overrun: lever("plan.overrun_scale")?,
        plan_delay_gamma: lever("plan.delay_gamma")?,
        plan_gest: lever("plan.gestation_scale")?,
        plan_rho_min: lever("plan.rho_min")?,
        plan_mon_cap: lever("plan.monetise_cap_gdp")?,
        pf_rate: lever("finance.pf_rate")?,
        pf_interest: lever("finance.pf_interest")?,
        pool_ramp: lever("fdi.pool_ramp_on")?,
        tfp_bounded: lever("tfp.bounded_on")?,
        tfp_front: lever("tfp.front_growth")?,
        tfp_a0_mfg: lever("tfp.a0_mfg")?,
        tfp_a0_other: lever("tfp.a0_other")?,
        tfp_gmax_mfg: lever("tfp.gmax_mfg")?,
        tfp_gmax_agri: lever("tfp.gmax_agri")?,
        tfp_gmax_serv: lever("tfp.gmax_serv")?,
        tfp_tech: lever("tfp.tech_imp_scale")?,
        tech_licence: lever("tech.licence_open")?,
        tfp_dfi: lever("tfp.dfi_scale")?,
        dfi_test: lever("dfi.export_test_on")?,
        tfp_infra: lever("tfp.infra_scale")?,
        pool_p1: lever("fdi.pool_1963_66")?,
        pool_p2: lever("fdi.pool_1967_71")?,
        pool_p3: lever("fdi.pool_1972_76")?,
        plan_alloc: [lever("plan.alloc.power_hydro")?,lever("plan.alloc.power_thermal")?,lever("plan.alloc.irrigation")?,lever("plan.alloc.roads_transport")?,lever("plan.alloc.ports")?,lever("plan.alloc.fertiliser_chem")?,lever("plan.alloc.public_factories")?,lever("plan.alloc.schools")?,lever("plan.alloc.hospitals")?],
    };

    // Goods.
    let raw_goods = sorted_unique(raw.good.clone(), |g| &g.id, "good")?;
    let good = |n: &str| {
        raw_goods
            .binary_search_by(|g| g.id.as_str().cmp(n))
            .map_err(|_| ConfigError::UnknownGood(n.to_string()))
    };
    for g in &raw_goods {
        require(g.base_price > 0.0, format!("good {}: base_price must be > 0", g.id))?;
        require((0.0..=1.0).contains(&g.tradable_weight), format!("good {}: tradable_weight", g.id))?;
        require((0.0..=1.0).contains(&g.cost_push_weight), format!("good {}: cost_push_weight", g.id))?;
        let share = [g.cet_share0, g.armington_share0, g.max_deficit_import_share];
        require(share.iter().all(|x| (0.0..1.0001).contains(x)), format!("good {}: trade shares", g.id))?;
        require(!g.importable || g.armington_sigma > 0.0, format!("good {}: armington_sigma", g.id))?;
        require(g.port_intensity >= 0.0 && g.cet_omega >= 0.0, format!("good {}: port_intensity or cet_omega", g.id))?;
        if let Some(c) = &g.fx_class {
            require(FX_CLASS_NAMES.contains(&c.as_str()), format!("good {}: fx_class {c}", g.id))?;
        }
        if let Some(c) = &g.trade_group {
            require(FX_CLASS_NAMES.contains(&c.as_str()), format!("good {}: trade_group {c}", g.id))?;
        }
        require((0.0..1.0).contains(&g.spoilage_rate), format!("good {}: spoilage_rate", g.id))?;
    }

    let sector_of = |g: &RawGood| -> Result<SectorId, ConfigError> {
        let found = match &g.sector {
            SectorRef::Named(n) => sectors.iter().position(|s| s.id == *n),
            SectorRef::Legacy(i) if raw.sector.is_empty() => Some(*i as usize).filter(|i| *i < sectors.len()),
            SectorRef::Legacy(_) => None,
        };
        found.map(|i| SectorId(i as u16)).ok_or_else(|| ConfigError::Invalid(format!("good {}: unknown sector", g.id)))
    };
    let good_sectors = raw_goods.iter().map(&sector_of).collect::<Result<Vec<_>, _>>()?;

    // Recipes.
    // 1965 builds A2 (D-301): recipes flagged `appended` (added after the approved snapshots were taken) are indexed after the sorted
    // catalogue, so the existing recipes keep their indices and an older snapshot extends (`extend_recipes`).
    let raw_recipes = {
        let all = sorted_unique(raw.recipe.clone(), |r| &r.id, "recipe")?;
        let (late, mut base): (Vec<_>, Vec<_>) = all.into_iter().partition(|r| r.appended);
        base.extend(late);
        base
    };
    let inputs = |v: &[RawInput]| -> Result<Vec<Input>, ConfigError> {
        v.iter().map(|i| Ok(Input { good: good(&i.good)?, qty: i.qty })).collect()
    };
    let mut recipes = Vec::new();
    for r in &raw_recipes {
        let output = good(&r.output_good)?;
        let mut essential = inputs(&r.essential_inputs)?;
        let soft_in = inputs(&r.soft_inputs)?;
        let soft: Vec<usize> =
            if raw.firms.soft_inputs_on { soft_in.iter().map(|i| i.good).collect() } else { Vec::new() };
        require(
            soft_in.iter().all(|i| !essential.iter().any(|e| e.good == i.good)),
            format!("recipe {}: a good is both an essential and a soft input", r.id),
        )?;
        essential.extend(soft_in);
        let mut ces = Vec::new();
        for g in &r.substitutable_inputs {
            require(g.sigma > 0.0 && !g.items.is_empty(), format!("recipe {}: CES group {}", r.id, g.name))?;
            let items = g
                .items
                .iter()
                .map(|x| Ok((good(&x.good)?, x.alpha)))
                .collect::<Result<Vec<_>, ConfigError>>()?;
            ces.push(CesGroup { sigma: g.sigma, qty: g.qty, items });
        }
        require(r.init_capacity >= 0.0 && r.umax > 0.0, format!("recipe {}: capacity", r.id))?;
        require(essential.iter().all(|i| i.qty > 0.0), format!("recipe {}: input qty must be > 0", r.id))?;
        let mat = lever(&r.mat_eff_lever)?;
        recipes.push(Recipe {
            id: r.id.clone(),
            output,
            tier: r.tier,
            stage: 0,
            mode: r.mode,
            init_capacity: r.init_capacity,
            umax: r.umax,
            markup: r.markup,
            wage_per_unit: r.wage_per_unit,
            rain_elasticity: r.rain_elasticity,
            tdl_base: r.tdl_base,
            lagged_inputs: Vec::new(),
            calibrate: r.calibrate_capacity,
            essential,
            soft,
            ces,
            byproducts: inputs(&r.byproducts)?,
            mat_eff_lever: mat,
            en_eff_lever: lever(&r.en_eff_lever)?,
            tfp_lever: lever(&r.tfp_lever)?,
            grid_eff_lever: match &r.grid_eff_lever {
                Some(n) => lever(n)?,
                None => mat,
            },
            shed_rank: r.shed_rank,
            export_oriented: r.export_oriented,
            ranks: {
                let mut v = vec![r.shed_rank; raw_goods.len()];
                for (name, rank) in &r.shed_rank_by_good {
                    v[good(name)?] = *rank;
                }
                v
            },
            supply_price_elast: r.supply_price_elast,
            icor: {
                require(
                    r.icor > 0.0 && r.build_months >= 1 && (0.0..1.0).contains(&r.dep_annual) && (0.0..=1.0).contains(&r.fx_capex_share),
                    format!("recipe {}: investment parameters", r.id),
                )?;
                r.icor
            },
            build_months: r.build_months,
            dep_annual: r.dep_annual,
            fx_capex_share: r.fx_capex_share,
            appended: r.appended,
            season: r.season.unwrap_or([1.0; 12]),
            labour_mix: if r.labour_mix.is_empty() {
                vec![(LabourId(0), 1.0)]
            } else {
                sum_to_one(r.labour_mix.values().copied(), &format!("recipe {} labour_mix", r.id))?;
                r.labour_mix
                    .iter()
                    .map(|(name, share)| {
                        labour_groups
                            .iter()
                            .position(|x| x == name)
                            .map(|i| (LabourId(i as u8), *share))
                            .ok_or_else(|| ConfigError::Invalid(format!("recipe {}: unknown labour group {name}", r.id)))
                    })
                    .collect::<Result<Vec<_>, _>>()?
            },
        });
    }
    let st = graph_stages(&recipes, raw_goods.len());
    for (r, s) in recipes.iter_mut().zip(st) {
        r.stage = s;
    }
    // An unstorable input with any producer running no earlier than its user is last month's output (the pool at
    // the user's stage would miss that producer's month).
    let lagged: Vec<Vec<usize>> = recipes
        .iter()
        .map(|r| {
            let inputs = r.essential.iter().map(|i| i.good).chain(r.ces.iter().flat_map(|g| g.items.iter().map(|x| x.0)));
            inputs
                .filter(|&g| {
                    // A2 (D-301): an appended recipe does not make the catalogue's inputs lagged.
                    !raw_goods[g].storable && recipes.iter().any(|p| p.output == g && p.stage >= r.stage && (r.appended || !p.appended))
                })
                .collect()
        })
        .collect();
    for (r, l) in recipes.iter_mut().zip(lagged) {
        r.lagged_inputs = l;
    }
    let n_stages = recipes.iter().map(|r| r.stage + 1).max().unwrap_or(0);
    let mut stages = vec![Vec::new(); n_stages];
    for (i, r) in recipes.iter().enumerate() {
        stages[r.stage].push(i);
    }

    require((0.0..=1.0).contains(&e.unmet_demand_weight), "unmet_demand_weight must be in [0, 1]")?;
    if e.auto_calibrate_cutover {
        calibrate_cutover(&mut recipes, &raw_goods, e.calibrate_min_markup)?;
    }
    let mut dom_priority = Vec::new();
    {
        let (dg, di) = (good(&e.dom_priority_good)?, good(&e.dom_priority_input)?);
        let share = lever(&e.dom_priority_lever)?;
        for (i, _) in recipes.iter().enumerate().filter(|(_, r)| r.output == dg) {
            dom_priority.push((i, di, share));
        }
    }

    let goods: Vec<Good> = raw_goods
        .iter()
        .enumerate()
        .map(|(gi, g)| {
            let (mut num, mut den) = (0.0, 0.0);
            for r in recipes.iter().filter(|r| r.output == gi) {
                num += r.markup * r.init_capacity;
                den += r.init_capacity;
            }
            Good {
                id: g.id.clone(),
                sector: good_sectors[gi],
                energy: g.energy,
                storable: g.storable,
                sales_taxable: g.sales_taxable,
                tradable_weight: g.tradable_weight,
                base_price: g.base_price,
                init_inventory: g.init_inventory,
                init_sales: 0.0,
                inv_target_months: g.inv_target_months,
                price_eta: g.price_eta,
                price_clamp: g.price_clamp,
                cost_push_weight: g.cost_push_weight,
                exportable: g.exportable,
                importable: g.importable,
                port_intensity: g.port_intensity,
                fx_class: g
                    .fx_class
                    .as_ref()
                    .and_then(|c| FX_CLASS_NAMES.iter().position(|x| x == c))
                    .unwrap_or(1),
                trade_group: g
                    .trade_group
                    .as_ref()
                    .or(g.fx_class.as_ref())
                    .and_then(|c| FX_CLASS_NAMES.iter().position(|x| x == c))
                    .unwrap_or(1),
                cet_omega: g.cet_omega,
                cet_share0: g.cet_share0,
                armington_sigma: g.armington_sigma,
                armington_share0: g.armington_share0,
                max_deficit_import_share: g.max_deficit_import_share,
                spoilage_rate: g.spoilage_rate,
                local: g.spatial_clear.as_deref() == Some("local"),
                markup: if den > 0.0 { num / den } else { 0.0 },
            }
        })
        .collect();

    // Needs and SoL tiers.
    let raw_needs = sorted_unique(raw.need.clone(), |n| &n.id, "need")?;
    let mut needs = Vec::new();
    let mut ration_good = None;
    for n in &raw_needs {
        require(n.sigma > 0.0, format!("need {}: sigma must be > 0", n.id))?;
        let items = n
            .goods
            .iter()
            .map(|x| Ok((good(&x.id)?, x.weight, x.availability)))
            .collect::<Result<Vec<_>, ConfigError>>()?;
        require(
            items.iter().any(|x| x.1 * x.2 > 0.0),
            format!("need {}: no available good", n.id),
        )?;
        let rg = match (n.ration_priority, &n.ration_good) {
            (true, Some(g)) => {
                require(ration_good.is_none(), "only one need may be ration_priority")?;
                let g = good(g)?;
                require(items.iter().any(|x| x.0 == g), format!("need {}: ration_good not in goods", n.id))?;
                ration_good = Some(g);
                Some(g)
            }
            (true, None) => return invalid(format!("need {}: ration_priority needs a ration_good", n.id)),
            (false, _) => None,
        };
        for x in &n.goods {
            require(x.min_sol >= 0.0 && x.sol_steepness > 0.0, format!("need {}: {} min_sol or sol_steepness", n.id, x.id))?;
        }
        let gate = n.goods.iter().map(|x| (x.min_sol, x.sol_steepness)).collect();
        needs.push(Need { id: n.id.clone(), sigma: n.sigma, ration_good: rg, goods: items, gate });
    }

    require(!raw.sol_tiers.is_empty(), "sol_tiers is empty")?;
    if raw.sol_tiers.windows(2).any(|w| w[1].sol <= w[0].sol) {
        return Err(ConfigError::UnsortedSolTiers);
    }
    let mut sol_tiers = Vec::new();
    for t in &raw.sol_tiers {
        let what = format!("sol_tiers sol={}", t.sol);
        if t.shares.len() != needs.len() || needs.iter().any(|n| !t.shares.contains_key(&n.id)) {
            return Err(ConfigError::InvalidShareSum(format!("{what} must cover every need exactly")));
        }
        sum_to_one(t.shares.values().copied(), &what)?;
        sol_tiers.push(SolTier { sol: t.sol, shares: needs.iter().map(|n| t.shares[&n.id]).collect() });
    }

    // Cells: a factorised placeholder grid.
    let c = &raw.cells;
    sum_to_one(c.div_share, "cells.div_share")?;
    sum_to_one(c.set_share, "cells.set_share")?;
    sum_to_one(c.com_share, "cells.com_share")?;
    sum_to_one(c.cls_share, "cells.cls_share")?;
    let tables = [&c.table_persons, &c.table_income, &c.table_wealth];
    let tabled = tables.iter().any(|t| !t.is_empty());
    require(
        !tabled || tables.iter().all(|t| t.len() == N_CELLS && t.iter().all(|x| x.is_finite() && *x >= 0.0)),
        "cells tables need all three of table_persons, table_income and table_wealth, 450 values each",
    )?;
    let mut persons: Vec<f64> = (0..N_CELLS)
        .map(|i| {
            let (d, s, m, k) = cell_dims(i);
            c.persons * c.div_share[d] * c.set_share[s] * c.com_share[m] * c.cls_share[k]
        })
        .collect();
    if tabled {
        persons.copy_from_slice(&c.table_persons);
    }
    require(persons.iter().all(|&p| p > 0.0), "every cell needs people")?;
    let mut income_shares = vec![[0.0; 4]; N_CELLS];
    let mut income0 = vec![0.0; N_CELLS];
    for src in 0..4 {
        let w: Vec<f64> = (0..N_CELLS)
            .map(|i| {
                let (_, s, _, k) = cell_dims(i);
                persons[i] * c.income_class_weight[src][k] * c.income_set_weight[s]
            })
            .collect();
        let total: f64 = w.iter().sum();
        require(total > 0.0, "an income source has no recipients")?;
        for i in 0..N_CELLS {
            income_shares[i][src] = w[i] / total;
            let k = cell_dims(i).3;
            // Remittances are kept out of disposable income.
            if src < 3 {
                income0[i] += c.opening_income[src] * w[i] / total * (1.0 - bs.by_class.pit_rate[k]);
            }
        }
    }
    if tabled {
        income0.copy_from_slice(&c.table_income);
    }
    let cells = Cells {
        wealth0: c.table_wealth.clone(),
        adult_equiv: persons.iter().map(|p| p * c.adult_equiv_ratio).collect(),
        persons,
        income_shares,
        income0,
        opening_surplus: c.opening_income[1],
        opening_public: c.opening_income[2],
        opening_remit: c.opening_income[3],
        keep_table: tabled && c.keep_table_distribution,
        income_paid: [1.0, 1.0],
        income_cal: [0.0, 0.0],
        sol0: Vec::new(),
    };

    let mut good_levers = Vec::new();
    for g in &raw_goods {
        let id = |i: usize| lever(&format!("{}{}", GOOD_FAMILIES[i].0, g.id));
        good_levers.push(GoodLevers {
            export_quota: id(0)?,
            dom_reserve_min: id(1)?,
            export_duty: id(2)?,
            price_shock: id(3)?,
            rival_entry: id(4)?,
            cap_limit: id(5)?,
            avail: id(6)?,
            export_subsidy: id(7)?,
            demand_trend: id(8)?,
        });
    }
    let world = compile_world(raw.fx, raw.trade, raw.shocks, raw.region, raw.commodity_world, &raw_goods)?;

    let mut company_levers = BTreeMap::new();
    for co in &raw.company {
        let id = |i: usize| lever(&format!("{}{}", COMPANY_FAMILIES[i].0, co.id));
        let l = CompanyLevers { price_cap_rel: id(0)?, min_util: id(1)?, capex_inject: id(2)?, state_share: id(3)? };
        require(company_levers.insert(co.id.clone(), l).is_none(), format!("duplicate company {}", co.id))?;
        co.check()?;
        require(raw.bank.iter().any(|b| b.id == co.bank), format!("company {}: unknown bank", co.id))?;
        for name in co.can_expand_recipes.iter().chain(co.facilities.iter().map(|f| &f.recipe)) {
            require(recipes.iter().any(|r| r.id == *name), format!("company {}: unknown recipe {name}", co.id))?;
        }
    }
    let directed = sectors
        .iter()
        .map(|s| {
            let name = &raw.engine.sector_names[s.legacy];
            let base = lever(&format!("bank.directed_weight.{name}"))?;
            let own = if s.id == *name { None } else { Some(lever(&format!("bank.directed_weight.{}", s.id))?) };
            Ok((base, own))
        })
        .collect::<Result<Vec<_>, ConfigError>>()?;
    let capex_goods = match (&raw.firms.capex_construction_good, &raw.firms.capex_machinery_good) {
        (Some(c), Some(m)) => Some((good(c)?, good(m)?)),
        (None, None) => None,
        _ => return invalid("capex_construction_good and capex_machinery_good go together"),
    };
    require((0.0..=1.0).contains(&raw.firms.capex_const_share), "capex_const_share must be in [0, 1]")?;
    let plan_good = match &raw.fiscal.plan_good {
        Some(n) => good(n)?,
        None => capex_goods
            .map(|c| c.0)
            .or_else(|| raw_goods.iter().position(|g| !g.storable && g.sales_taxable))
            .unwrap_or(0),
    };
    require(raw.underwriting.dscr_min > 0.0, "dscr_min must be > 0")?;
    let rs = &raw.resolution;
    require(rs.car_fail < rs.car_warn && rs.car_warn < rs.car_target, "resolution: car_fail < car_warn < car_target")?;
    require(
        raw.portfolio.class_share0.iter().all(|c| c.iter().all(|x| *x > 0.0) && (c.iter().sum::<f64>() - 1.0).abs() < 1e-6),
        "portfolio.class_share0 rows must be positive and sum to 1",
    )?;
    for name in [&raw.firms.pool_company, &raw.fdi.company] {
        require(raw.company.iter().any(|x| x.id == *name), format!("unknown company {name}"))?;
    }
    let fdi_recipes = raw
        .fdi
        .recipes
        .iter()
        .map(|n| {
            recipes.iter().position(|r| r.id == *n).ok_or_else(|| ConfigError::Invalid(format!("fdi recipe {n}")))
        })
        .collect::<Result<Vec<_>, _>>()?;
    sum_to_one(raw.bank.iter().map(|b| b.deposit_share), "bank deposit shares")?;
    sum_to_one(raw.portfolio.share0, "portfolio.share0")?;
    require(raw.portfolio.share0.iter().all(|x| *x > 0.0), "portfolio.share0 must be positive")?;

    let recipe_ids: Vec<String> = recipes.iter().map(|r| r.id.clone()).collect();
    let paths = raw
        .path
        .iter()
        .map(|p| {
            let rs = p
                .recipes
                .iter()
                .map(|n| recipe_ids.iter().position(|x| x == n).ok_or_else(|| ConfigError::Invalid(format!("path {}: recipe {n}", p.id))))
                .collect::<Result<Vec<_>, _>>()?;
            Ok((p.id.clone(), rs))
        })
        .collect::<Result<Vec<_>, ConfigError>>()?;
    // A19: the recipe variants; A23: the agglomeration tables.
    let variants = raw
        .variant
        .iter()
        .map(|v| {
            let r = recipe_ids.iter().position(|x| *x == v.recipe).ok_or_else(|| ConfigError::Invalid(format!("variant {}: recipe {}", v.id, v.recipe)))?;
            let out_v = goods[recipes[r].output].base_price;
            let add_inputs = v
                .inputs
                .iter()
                .map(|i| {
                    let g = goods.iter().position(|x| x.id == i.good).ok_or_else(|| ConfigError::Invalid(format!("variant {}: good {}", v.id, i.good)))?;
                    Ok((g, i.share * out_v / goods[g].base_price.max(1e-12)))
                })
                .collect::<Result<Vec<_>, ConfigError>>()?;
            let until = match &v.until {
                None => 0,
                Some(t) => {
                    let bad = || ConfigError::Invalid(format!("variant {}: until {t} must be YYYY-MM", v.id));
                    let (y, m) = t.split_once('-').ok_or_else(bad)?;
                    let (y, m): (i32, i32) = (y.parse().map_err(|_| bad())?, m.parse().map_err(|_| bad())?);
                    require((1..=12).contains(&m), format!("variant {}: until month", v.id))?;
                    y * 12 + m - 1
                }
            };
            require(v.wage_mult > 0.0 && v.tfp_mult > 0.0, format!("variant {}: multipliers must be positive", v.id))?;
            Ok(crate::cluster::Variant {
                id: v.id.clone(),
                recipe: r,
                wage_mult: v.wage_mult,
                tfp_mult: v.tfp_mult,
                fx_add: v.fx_capex_share.map_or(0.0, |x| x - recipes[r].fx_capex_share),
                add_inputs,
                until,
            })
        })
        .collect::<Result<Vec<_>, ConfigError>>()?;
    let cluster = crate::cluster::build(&recipes, &goods, &needs, &sectors, labour_groups.len(), labour_groups.iter().position(|g| g == "engineers_scientists_it"), variants);
    // Legacy sector of each recipe's output, and the opening import share of each good (construction FX, D-88).
    let recipe_legacy: Vec<String> =
        recipes.iter().map(|r| e0.sector_names[sectors[goods[r.output].sector.0 as usize].legacy].clone()).collect();
    let import_share: Vec<f64> = goods.iter().map(|g| if g.importable { g.armington_share0 } else { 0.0 }).collect();
    let construction = compile_construction(
        &raw.archetype,
        raw.construction.clone(),
        &|n: &str| good(n).ok(),
        &|n: &str| labour_groups.iter().position(|x| x == n),
        &recipe_ids,
        &recipe_legacy,
        &import_share,
    )?;

    let recipe_outputs: Vec<String> = recipes.iter().map(|r| goods[r.output].id.clone()).collect();
    let spatial = compile_spatial(
        &raw.engine.spatial_mode,
        &raw.taluk,
        &raw.location,
        raw.spatial.clone(),
        &recipe_ids,
        &recipe_outputs,
    )?;
    let auto_infra = raw
        .firms
        .auto_infra_recipes
        .iter()
        .map(|n| recipe_ids.iter().position(|x| x == n).ok_or_else(|| ConfigError::Invalid(format!("firms.auto_infra_recipes: {n}"))))
        .collect::<Result<Vec<_>, _>>()?;
    for g in &raw_goods {
        if let Some(c) = &g.spatial_clear {
            require(c == "local" || c == "state", format!("good {}: spatial_clear {c}", g.id))?;
        }
    }

    let hq_good = match &raw.firms.hq_good {
        Some(id) if raw.firms.hq_overhead_share > 0.0 => Some(good(id)?),
        _ => None,
    };
    require((0.0..=1.0).contains(&raw.firms.hq_overhead_share), "firms.hq_overhead_share".to_string())?;
    // Milestone 9A.5 (D-154): own-account upkeep takes its share out of the market depreciation.
    for (id, share) in &raw.firms.own_account_upkeep {
        let r = recipe_ids.iter().position(|x| x == id).ok_or_else(|| ConfigError::Invalid(format!("firms.own_account_upkeep: {id}")))?;
        require((0.0..1.0).contains(share), format!("firms.own_account_upkeep.{id}"))?;
        recipes[r].dep_annual *= 1.0 - share;
    }
    // Milestone 9A.5B (D-161): the retail margin's service and needs must exist.
    if !raw.households.retail_good.is_empty() {
        good(&raw.households.retail_good)?;
        for n in &raw.households.retail_margin_needs {
            require(raw.need.iter().any(|x| &x.id == n), format!("households.retail_margin_needs: {n}"))?;
        }
    }
    let b64 = B64_LEVERS.iter().map(|(n, _)| lever(n)).collect::<Result<Vec<_>, ConfigError>>()?;
    Ok(CompiledConfig {
        b64,
        households: raw.households.clone(),
        local_bodies: raw.local_bodies.clone(),
        auto_infra,
        labour,
        construction,
        spatial,
        company_levers,
        directed,
        sectors,
        labour_groups,
        underwriting: raw.underwriting,
        distress: raw.distress,
        resolution: raw.resolution,
        fiscal: raw.fiscal,
        capex_goods,
        plan_good,
        hq_good,
        firms: raw.firms,
        fdi: raw.fdi,
        fdi_recipes,
        ces_phased: Vec::new(),
        companies: raw.company,
        finance: raw.finance,
        portfolio: raw.portfolio,
        banks: raw.bank,
        good_levers,
        world,
        floor_staple: good(&e.floor_staple_good)?,
        floor_fuel: good(&e.floor_fuel_good)?,
        engine: raw.engine,
        goods,
        recipes,
        needs,
        sol_tiers,
        buffer: raw.buffer_stock,
        levers,
        lever_drift,
        paths,
        cluster,
        core,
        cells,
        opening: raw.opening,
        cutover: raw.cutover,
        stages,
        ration_good,
        dom_priority,
    })
}
