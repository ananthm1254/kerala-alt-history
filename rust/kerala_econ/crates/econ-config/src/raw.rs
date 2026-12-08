//! Serde shapes of the TOML files.
use std::collections::BTreeMap;

use serde::Deserialize;

use crate::finance::{
    Distress, FdiParams, FinanceParams, FirmParams, Fiscal, PortfolioParams, RawBank, RawCompany, Resolution, Underwriting,
};
use crate::construction::{ConstructionParams, RawArchetype};
use crate::labour::{LabourParams, RawLabour, RawMobilityEdge};
use crate::spatial::{RawLocation, RawTaluk, SpatialParams};
use crate::world::{FxParams, RawCommodity, RawRegion, RawShocks, TradeParams};

#[derive(Copy, Clone, Debug, Deserialize, PartialEq, serde::Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Rationing {
    Proportional,
    Priority,
}

#[derive(Copy, Clone, Debug, Default, Deserialize, PartialEq, serde::Serialize)]
#[serde(rename_all = "snake_case")]
pub enum PriceRule {
    /// Bounded flow-gap and inventory-gap pressure: bigger shortages move prices more.
    #[default]
    FlowInventory,
    /// The Phase 1-4 rule: log of demand over stock-adjusted supply.
    LogRatio,
    /// Milestone 9A (D-44): the flow-inventory pressure with a smooth hyperbolic clamp,
    /// `clamp * tanh(eta * pressure / clamp)`: equal to the old rule near balance, and a deeper shortage always moves
    /// the price more (never pinned at `price_clamp`).
    SmoothFlow,
}

fn default_flow_weight() -> f64 {
    0.70
}
fn default_inv_weight() -> f64 {
    0.30
}
fn default_spatial_mode() -> String {
    "single".into()
}

/// Milestone 9D: multi-channel ensemble shocks. Every channel is off by default and needs `engine.shocks_on = true`;
/// each draws from its own keyed stream, so switching one never moves another's numbers.
#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields, default)]
pub struct EnsembleCfg {
    /// Monsoon block bootstrap: a whole historical weather year's twelve rain ratios (IMD table) multiplies the input
    /// rain ratio. Mean-preserving (the table is rescaled to a mean ratio of 1 in every month).
    pub monsoon_on: bool,
    /// Rows `year, m1..m12` in the config directory (read by the loader).
    pub rain_csv: String,
    /// The loaded table, one row of 12 ratios per weather year.
    pub rain_years: Vec<[f64; 12]>,
    /// Amplitude of the bootstrap's deviations from the normal: ratio = 1 + amp * (drawn - 1); 1 = the history as it was. Default 0.5 (ASSUMPTION, D-190): at 1 the one-year real GDP spread is about 8% and Jensen convexity costs 3% of mean GDP.
    pub monsoon_amp: f64,
    /// Construction delay and cost overrun, by archetype class, per project.
    pub project_on: bool,
    /// Spread factors (the ratio of a project's 90th percentile outcome to its median; 1 = none) for delay and cost.
    pub hydro_delay: f64,
    pub hydro_cost: f64,
    pub thermal_delay: f64,
    pub thermal_cost: f64,
    pub factory_delay: f64,
    pub factory_cost: f64,
    pub civil_delay: f64,
    pub civil_cost: f64,
    /// Share of a project's sigma that is redrawn every month (the rest is fixed for the project's life).
    pub project_monthly_share: f64,
    /// Financial stress hazard: a share of company bank loans written off each month through the default-wave path.
    pub finance_on: bool,
    pub hazard_base: f64,
    pub hazard_sigma: f64,
    /// Added hazard per unit of rain shortfall (1 - ratio, floored at 0) and of world-price slump.
    pub hazard_rain_sens: f64,
    pub hazard_world_sens: f64,
    pub hazard_cap: f64,
}

impl Default for EnsembleCfg {
    fn default() -> Self {
        EnsembleCfg {
            monsoon_on: false,
            rain_csv: String::new(),
            rain_years: Vec::new(),
            monsoon_amp: 0.5,
            project_on: false,
            hydro_delay: 1.4,
            hydro_cost: 1.3,
            thermal_delay: 1.05,
            thermal_cost: 1.15,
            factory_delay: 1.1,
            factory_cost: 1.1,
            civil_delay: 1.25,
            civil_cost: 1.2,
            project_monthly_share: 0.5,
            finance_on: false,
            hazard_base: 0.001,
            hazard_sigma: 0.5,
            hazard_rain_sens: 0.004,
            hazard_world_sens: 0.01,
            hazard_cap: 0.03,
        }
    }
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct EngineParams {
    #[serde(default)]
    pub price_rule: PriceRule,
    #[serde(default = "default_flow_weight")]
    pub price_flow_weight: f64,
    #[serde(default = "default_inv_weight")]
    pub price_inv_weight: f64,
    /// "single" (one statewide node) or "taluk" (the `[[taluk]]` registry).
    #[serde(default = "default_spatial_mode")]
    pub spatial_mode: String,
    /// A cutover file in the config directory merged after `overlay.toml` (read by the loader; Milestone 6).
    #[serde(default)]
    pub cutover: Option<String>,
    pub base_year: i32,
    pub base_month: u8,
    pub ledger_tol: f64,
    pub price_floor: f64,
    pub price_eps: f64,
    pub inv_gap_speed: f64,
    pub prod_adjust: f64,
    pub onam_month: u8,
    pub sales_ema_alpha: f64,
    /// Milestone 6: demand-led makers plan for the market's sales net of the imports that serve it (an EMA), not
    /// for the whole of it, so imports the calibration assumed are not displaced by a home glut. Off: the old rule.
    #[serde(default)]
    pub plan_net_of_imports: bool,
    /// Milestone 7 (D-110): GDP adds the value added outside the recipes: the public payroll (government
    /// compensation of employees) and construction crews' wages and design fees. Off: output less inputs only.
    #[serde(default)]
    pub gdp_full_accounts: bool,
    /// Share of unmet demand counted in the sales average: 0 = sales only (the first spec), 1 = full demand.
    pub unmet_demand_weight: f64,
    pub auto_calibrate_cutover: bool,
    /// Correlated world-price shocks (ensemble runs).
    pub shocks_on: bool,
    /// Milestone 9D: the other ensemble channels (monsoon block bootstrap, project execution, financial stress), each
    /// switched on by its own flag and live only when `shocks_on` is true.
    #[serde(default)]
    pub ensemble: EnsembleCfg,
    /// Markup kept when a recipe's wage has to be back-solved instead of its markup.
    pub calibrate_min_markup: f64,
    /// Monthly speed of the planted-area response of supply-led crops.
    pub supply_adjust: f64,
    pub supply_factor_clip: [f64; 2],
    pub dom_priority_good: String,
    pub dom_priority_input: String,
    pub dom_priority_lever: String,
    /// The wage bridge to inflation and tight capacity, until a labour market exists.
    pub wage_bridge_on: bool,
    /// Reporting names of the 13 sectors, for the directed-credit levers.
    pub sector_names: Vec<String>,
    pub init_utilisation: f64,
    pub bottleneck_threshold: f64,
    pub rain_clip: [f64; 2],
    pub season_index_clip: [f64; 2],
    pub condition_min: f64,
    pub tdl_min: f64,
    pub tdl_max: f64,
    pub tdl_cond: f64,
    pub ration_budget_cap: f64,
    pub ration_stock_months: f64,
    pub floor_staple_good: String,
    pub floor_fuel_good: String,
    pub floor_staple_weight: f64,
    pub floor_ration_share: f64,
    pub rationing: Rationing,
}

/// A good's sector: a registry id, or (with no `[[sector]]` registry) a legacy sector number.
#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(untagged)]
pub enum SectorRef {
    Legacy(u16),
    Named(String),
}

/// An entry of the optional sector registry. Other keys are catalogue metadata.
#[derive(Clone, Debug, Deserialize, serde::Serialize)]
pub struct RawSector {
    pub id: String,
    pub legacy_13_sector: u16,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawGood {
    pub id: String,
    /// Metadata only (D-1).
    #[serde(default)]
    #[allow(dead_code)]
    pub tier: u8,
    pub sector: SectorRef,
    /// Share of closing stock lost each month.
    #[serde(default)]
    pub spoilage_rate: f64,
    #[serde(default)]
    pub energy: bool,
    pub storable: bool,
    pub sales_taxable: bool,
    pub tradable_weight: f64,
    pub base_price: f64,
    pub init_inventory: f64,
    pub inv_target_months: f64,
    pub price_eta: f64,
    pub price_clamp: f64,
    pub cost_push_weight: f64,
    #[serde(default)]
    pub exportable: bool,
    #[serde(default)]
    pub importable: bool,
    /// Port units needed to ship one unit by sea.
    #[serde(default)]
    pub port_intensity: f64,
    /// food_essential, intermediate, capital_machinery, consumer or luxury.
    #[serde(default)]
    pub fx_class: Option<String>,
    /// Milestone 8.5 (D-134): Core v3's import or export group the cutover calibration counts the good in, when it
    /// differs from its licence class (`fx_class`). None = the licence class.
    #[serde(default)]
    pub trade_group: Option<String>,
    #[serde(default)]
    pub cet_omega: f64,
    /// Export share of tradable supply at cutover prices.
    #[serde(default)]
    pub cet_share0: f64,
    #[serde(default)]
    pub armington_sigma: f64,
    #[serde(default)]
    pub armington_share0: f64,
    /// Largest share of demand that imports may add to cover a home shortage.
    #[serde(default)]
    pub max_deficit_import_share: f64,
    /// "local" (clears by taluk in taluk mode) or "state".
    #[serde(default)]
    pub spatial_clear: Option<String>,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawInput {
    pub good: String,
    pub qty: f64,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawCesItem {
    pub good: String,
    pub alpha: f64,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawCesGroup {
    pub name: String,
    pub sigma: f64,
    /// Total units of the group per unit of output.
    pub qty: f64,
    pub items: Vec<RawCesItem>,
}

#[derive(Copy, Clone, Debug, Deserialize, PartialEq, serde::Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Mode {
    SupplyLed,
    DemandLed,
}

fn default_icor() -> f64 {
    3.0
}
fn default_build() -> usize {
    12
}
fn default_dep() -> f64 {
    0.06
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawRecipe {
    pub id: String,
    pub output_good: String,
    /// Milestone 8.5 (D-119 follow-up): whether the line takes export orders. None = the good's opening export share
    /// (`trade.export_order_cet_min`), or the line was opened on a development path.
    #[serde(default)]
    pub export_oriented: Option<bool>,
    #[serde(default)]
    pub tier: u8,
    pub mode: Mode,
    pub init_capacity: f64,
    pub umax: f64,
    pub markup: f64,
    pub wage_per_unit: f64,
    pub rain_elasticity: f64,
    pub tdl_base: f64,
    pub essential_inputs: Vec<RawInput>,
    /// Deferrable inputs (maintenance, overheads): bought like essential ones, but a shortage wears the plant's
    /// condition instead of capping output.
    #[serde(default)]
    pub soft_inputs: Vec<RawInput>,
    pub substitutable_inputs: Vec<RawCesGroup>,
    #[serde(default)]
    pub byproducts: Vec<RawInput>,
    pub mat_eff_lever: String,
    pub en_eff_lever: String,
    pub tfp_lever: String,
    /// Grid-loss efficiency lever of a transmission recipe; if absent the material lever is read for it too.
    #[serde(default)]
    pub grid_eff_lever: Option<String>,
    /// Under priority rationing: lower ranks are served first, equal ranks share pro rata.
    #[serde(default)]
    pub shed_rank: u8,
    /// Per-input overrides of `shed_rank`.
    #[serde(default)]
    pub shed_rank_by_good: BTreeMap<String, u8>,
    /// Elasticity of a supply-led recipe's planted area to its real price.
    #[serde(default)]
    pub supply_price_elast: f64,
    /// Capital over a year of output at full capacity.
    #[serde(default = "default_icor")]
    pub icor: f64,
    #[serde(default = "default_build")]
    pub build_months: usize,
    #[serde(default = "default_dep")]
    pub dep_annual: f64,
    /// Share of capital spending that is imported machinery.
    #[serde(default)]
    pub fx_capex_share: f64,
    /// 1965 builds A2 (D-301): a recipe added after the cluster tables were calibrated (the D47 export lines) stays out of them: not
    /// eligible for localisation and not counted in other recipes' buyer, supplier or relatedness profiles.
    #[serde(default)]
    pub appended: bool,
    /// Share of the wage bill by labour group (default: all in the first group).
    #[serde(default)]
    pub labour_mix: BTreeMap<String, f64>,
    /// Monthly output factors of a supply-led recipe (default all 1).
    #[serde(default)]
    pub season: Option<[f64; 12]>,
    /// The engine solves this recipe's opening capacity from cutover demand (catalogues without capacities).
    #[serde(default)]
    pub calibrate_capacity: bool,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct ByClass {
    pub alpha1: [f64; 6],
    pub alpha2: [f64; 6],
    pub lambda: [f64; 6],
    pub pit_rate: [f64; 6],
    pub ration_class_tilt: [f64; 6],
    pub within_cell_sigma: [f64; 6],
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct BufferStock {
    pub theta_y: f64,
    pub draw_psi: f64,
    pub remit_save: f64,
    pub cons_seasonality: f64,
    pub onam_pulse: f64,
    pub sol_ema_weight: f64,
    pub subsistence_rs_head0: f64,
    pub pov_zeta: f64,
    pub settlement_mult: [f64; 3],
    pub surplus_payout_share: f64,
    pub by_class: ByClass,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawSolTier {
    pub sol: f64,
    pub shares: BTreeMap<String, f64>,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawNeedGood {
    pub id: String,
    pub weight: f64,
    pub availability: f64,
    /// Milestone 8 (`households.sol_adoption_on`): a cell's availability of the good is scaled by
    /// `1 / (1 + exp(-sol_steepness (SoL - min_sol)))` of its smoothed SoL (min_sol 0 = no gate).
    #[serde(default)]
    pub min_sol: f64,
    #[serde(default = "d_sol_steep")]
    pub sol_steepness: f64,
}

fn d_sol_steep() -> f64 {
    2.5
}

/// 1965 builds A9 (V3-477, D-307): local-body finance v2 (`local_bodies.toml`, read with `lb.v2_on`). Every number is a design ESTIMATE
/// from Neon's answer (`collab/core-v3/gemini/raw/neon-answers-7.md`) until Hydrogen's data answer
/// (`collab/core-v3/gemini/prompts-2026-12-07-local-bodies.md`) calibrates it. Order of the five divisions as everywhere; tiers
/// (panchayat, municipality).
#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields, default)]
pub struct LocalBodiesParams {
    /// Municipal population share by division (1961 census review anchor).
    pub muni_pop_share: [f64; 5],
    /// House tax on annual rental value (panchayat, municipality), and the municipal rent per head over the panchayat's.
    pub house_rate: [f64; 2],
    pub muni_rent_ratio: f64,
    /// Profession tax on the non-farm classes' income (worker, middle, business), effective rate by tier.
    pub prof_rate: [f64; 2],
    /// Land cess: a share of the land revenue, itself a share of the farm goods' output value (panchayats only).
    pub land_cess_rate: f64,
    pub land_rev_share: f64,
    /// Entertainment tax: the rate on the cinema share of the entertainment goods' output; urban weight of the base.
    pub ent_rate: f64,
    pub ent_base_share: f64,
    pub ent_muni_weight: f64,
    /// Non-motor vehicle fees on passenger transport output; the motor vehicle tax compensation (a share of the Kingdom's motor vehicle
    /// tax, itself a rate on the vehicle and passenger transport output; intra-Government), municipal share of it.
    pub veh_fee_rate: f64,
    pub mvt_rate: f64,
    pub mvtc_share: f64,
    pub mvtc_muni: f64,
    /// Collection efficiency (panchayat, municipality).
    pub coll_eff: [f64; 2],
    pub rent_goods: Vec<String>,
    pub farm_goods: Vec<String>,
    pub ent_goods: Vec<String>,
    pub transport_goods: Vec<String>,
    pub vehicle_goods: Vec<String>,
    /// Grants: the statutory basic-tax grant's share of the Kingdom's grant envelope (protected from the squeeze); the rest is purpose
    /// grants. The squeeze: central cash below this many months of central purchases cuts matching grants first (up to the max cut), then
    /// purpose grants.
    pub btg_share: f64,
    pub central_cash_floor_months: f64,
    pub squeeze_cut_max: f64,
    /// Borrowing caps: annual debt service over 12 months' own revenue and statutory grants; debt over annual own revenue; the share of a
    /// municipality's capital works it may fund from banks (`lb.bank_borrow_on`).
    pub ds_cap_share: f64,
    pub debt_rev_cap: f64,
    pub bank_capex_share: f64,
    /// Functions (roads, water, schools, sanitation, markets): spending shares by tier, the wage share of each, and the goods each buys.
    pub func_share: [[f64; 5]; 2],
    pub func_wage: [f64; 5],
    pub func_goods: Vec<Vec<(String, f64)>>,
    /// Corporations: a municipality upgraded (census review) from the month its lever names: extra municipal population share and a
    /// higher municipal rate.
    pub corporation: Vec<LbCorporation>,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct LbCorporation {
    pub name: String,
    pub division: usize,
    pub from_lever: String,
    pub add_muni_share: f64,
    pub rate_mult: f64,
}

impl Default for LocalBodiesParams {
    fn default() -> Self {
        let s = |v: &[&str]| v.iter().map(|x| x.to_string()).collect::<Vec<_>>();
        let g = |v: &[(&str, f64)]| v.iter().map(|(a, b)| (a.to_string(), *b)).collect::<Vec<_>>();
        LocalBodiesParams {
            muni_pop_share: [0.16, 0.21, 0.13, 0.13, 0.17],
            house_rate: [0.06, 0.15],
            muni_rent_ratio: 2.5,
            prof_rate: [0.004, 0.008],
            land_cess_rate: 0.10,
            land_rev_share: 0.01,
            ent_rate: 0.20,
            ent_base_share: 0.25,
            ent_muni_weight: 3.0,
            veh_fee_rate: 0.01,
            mvt_rate: 0.03,
            mvtc_share: 0.20,
            mvtc_muni: 0.60,
            coll_eff: [0.75, 0.85],
            rent_goods: s(&["svc_housing_rent"]),
            farm_goods: s(&["paddy_rice", "tapioca_tubers", "veg_fruits", "coconuts_raw", "raw_rubber", "tea_made", "coffee_beans", "black_pepper", "cardamom", "raw_cashew_nuts"]),
            ent_goods: s(&["svc_hospitality_tour", "svc_media_broadcast"]),
            transport_goods: s(&["svc_passenger_trans"]),
            vehicle_goods: s(&["vehicles_auto_parts"]),
            btg_share: 0.35,
            central_cash_floor_months: 1.0,
            squeeze_cut_max: 0.5,
            ds_cap_share: 0.15,
            debt_rev_cap: 1.5,
            bank_capex_share: 0.10,
            func_share: [[0.40, 0.18, 0.18, 0.12, 0.12], [0.25, 0.22, 0.12, 0.28, 0.13]],
            func_wage: [0.30, 0.25, 0.65, 0.70, 0.35],
            func_goods: vec![
                g(&[("civil_infra_works", 0.6), ("bricks_tiles_glass", 0.2), ("timber_bamboo", 0.2)]),
                g(&[("civil_infra_works", 0.5), ("electricity_dom", 0.2), ("bricks_tiles_glass", 0.3)]),
                g(&[("plywood_paper_furn", 0.35), ("svc_personal_repair", 0.65)]),
                g(&[("electricity_dom", 0.3), ("svc_personal_repair", 0.7)]),
                g(&[("civil_infra_works", 0.5), ("svc_trade_retail", 0.5)]),
            ],
            corporation: vec![
                LbCorporation { name: "Kozhikode".into(), division: 2, from_lever: "lb.corp.kozhikode_from".into(), add_muni_share: 0.02, rate_mult: 1.25 },
                LbCorporation { name: "Cochin".into(), division: 1, from_lever: "lb.corp.cochin_from".into(), add_muni_share: 0.03, rate_mult: 1.25 },
            ],
        }
    }
}

/// Milestone 8: household adoption of goods.
#[derive(Clone, Debug, Default, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct HouseholdParams {
    /// The per-good `min_sol` gate of each cell's availability.
    #[serde(default)]
    pub sol_adoption_on: bool,
    /// A recipe or path opened by a directive ramps its good's availability over this many months (0 = at once).
    #[serde(default)]
    pub unlock_ramp_months: u16,
    /// Milestone 9A (D-145): the SoL tiers' axis is read at `SoL / need_sol_scale` (0 or 1 = as written). With
    /// `need_food_share_target` above 0 the boot solves the scale so that the opening households spend that share
    /// of their budgets on `food_needs` (NSS 1961 Kerala: food and basic fuel about 0.70 of spending).
    #[serde(default)]
    pub need_sol_scale: f64,
    #[serde(default)]
    pub need_food_share_target: f64,
    #[serde(default)]
    pub food_needs: Vec<String>,
    /// Milestone 9A.5B (D-161): `households.retail_margin_share` of the market budget of each of these needs goes to
    /// the retail distribution service `retail_good` (shops' margin on physical goods); total spending is unchanged.
    #[serde(default)]
    pub retail_good: String,
    #[serde(default)]
    pub retail_margin_needs: Vec<String>,
    /// 1964 builds A11 (D-n): the read-only poverty measure (`[households.pov]`).
    #[serde(default)]
    pub pov: PovParams,
}

/// 1964 builds A11: parameters of the poverty measure (v2). It reads the households and writes only its own state and outputs. Levers
/// `pov.v2_live_from` (YYYYMM), `pov.sigma_u_slope` and `pov.include_ration` are on the lever table; the rest is here.
#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields, default)]
pub struct PovParams {
    /// Target 1962-63 annual headcount the offline fit hit (anchor preset cds_dev); informational (the fit is offline).
    pub cal_target_1962_63: f64,
    /// Rs a head a month at 1960-61 Kerala prices (Rs 15 all-India x Kerala price level).
    pub base_line_rs0: f64,
    /// The NAS-to-NSS bridge scalar, fitted once offline (bisection) and frozen.
    pub zeta: f64,
    pub settlement_mult: [f64; 3],
    pub division_mult: [f64; 5],
    /// The need basket is read on the tiers' axis at this SoL (1.0).
    pub basket_sol_ref: f64,
    pub sigma_class0: [f64; 6],
    /// One scalar on `sigma_class0`, fitted once offline to the 1962-63 rural and urban Ginis.
    pub sigma_scale: f64,
    /// The same scalar for town and city cells (settlement 1 and 2): urban within-cell inequality sits above rural (Datt: rural 0.30-0.34,
    /// urban 0.37-0.39), fitted once offline with `sigma_scale` and frozen.
    pub sigma_scale_urban: f64,
    pub sigma_bounds: [f64; 2],
    /// Unemployment (a fraction) at which the within-cell spread is unscaled, and the unit the slope acts on (1 = per fraction of the labour
    /// force, 0.1 = per ten points).
    pub sigma_u_ref: f64,
    pub sigma_u_unit: f64,
}

impl Default for PovParams {
    fn default() -> Self {
        Self {
            cal_target_1962_63: 0.498,
            base_line_rs0: 15.80,
            zeta: 1.156,
            settlement_mult: [1.00, 1.12, 1.20],
            division_mult: [1.0; 5],
            basket_sol_ref: 1.0,
            sigma_class0: [0.42, 0.38, 0.35, 0.40, 0.48, 0.60],
            sigma_scale: 1.28,
            sigma_scale_urban: 1.28,
            sigma_bounds: [0.25, 0.75],
            sigma_u_ref: 0.05,
            sigma_u_unit: 1.0,
        }
    }
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawNeed {
    pub id: String,
    pub sigma: f64,
    pub ration_priority: bool,
    #[serde(default)]
    pub ration_good: Option<String>,
    pub goods: Vec<RawNeedGood>,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawCells {
    pub persons: f64,
    pub adult_equiv_ratio: f64,
    pub div_share: [f64; 5],
    pub set_share: [f64; 3],
    pub com_share: [f64; 5],
    pub cls_share: [f64; 6],
    pub opening_income: [f64; 4],
    pub income_class_weight: [[f64; 6]; 4],
    pub income_set_weight: [f64; 3],
    /// A calibrated 450-cell table replacing the factorised placeholders (all three, or none).
    #[serde(default)]
    pub table_persons: Vec<f64>,
    #[serde(default)]
    pub table_income: Vec<f64>,
    #[serde(default)]
    pub table_wealth: Vec<f64>,
    /// Milestone 6 cutover: the boot calibrator keeps the table's distribution of income over the cells and only
    /// rescales it to the calibrated total (wage, surplus and public income are spread like the table's income).
    #[serde(default)]
    pub keep_table_distribution: bool,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct Opening {
    pub firm_deposits: f64,
    pub gov_deposits: f64,
    pub fx_reserves: f64,
    /// Calibrated catalogues: opening firm deposits as months of gross operating cost (each company its own), in
    /// place of `firm_deposits` and the companies' deposit weights.
    #[serde(default)]
    pub deposit_months: Option<f64>,
    /// Calibrated catalogues: opening bank equity as a share of opening deposits, split by deposit share.
    #[serde(default)]
    pub bank_equity_share: Option<f64>,
    /// Milestone 6 cutover: `firm_deposits` is the exported total and `deposit_months` only spreads it over the
    /// companies; `bank_equity` (total) replaces `bank_equity_share`; `firm_loans` rescales the companies' loans.
    #[serde(default)]
    pub totals_fixed: bool,
    #[serde(default)]
    pub bank_equity: Option<f64>,
    #[serde(default)]
    pub firm_loans: Option<f64>,
    /// Floor on the cutover's bank equity as a share of the opening loans (0 = none; D-94).
    #[serde(default)]
    pub bank_equity_min_car: f64,
    /// Milestone 9A: external public debt at the cutover, Rs lakh (`ExtDebt`, Row's claim on Gov).
    #[serde(default)]
    pub gov_ext_debt: f64,
    /// Milestone 9D (D-177): spread `firm_loans` over the companies by deposits when none carries an opening loan.
    #[serde(default)]
    pub loans_by_deposits: bool,
    /// Milestone 9.5 (D-177 fix): spread `firm_loans` over the companies as working-capital loans by their opening
    /// operating cost (wins over `loans_by_deposits`).
    #[serde(default)]
    pub loans_by_cost: bool,
    /// Milestone 9.5 (D-177 fix): `rbk.res_target_mult` opens at the banks' opening reserves over what the cash reserve
    /// ratio asks of their opening deposits, so sterilisation absorbs only new excess reserves, not the opening stock.
    #[serde(default)]
    pub res_target_at_open: bool,
    /// Milestone 9.5 (D-179 fix): the companies the cutover gives v3's 1961 outside owners, and the part of v3's other payments
    /// abroad (`ext.other_imports_lakh_pa`, Rs lakh a year) netted against their opening repatriation. The boot's import
    /// corrections are searched with those companies domestically owned and the payments gross, then the opening is rebuilt
    /// with the owners (the import search is a heuristic whose kept pass moves with any change in the opening flows).
    #[serde(default)]
    pub owned_companies: Vec<String>,
    #[serde(default)]
    pub other_imports_netted_lakh_pa: f64,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawPath {
    pub id: String,
    pub recipes: Vec<String>,
    /// What the path stands for (documentation only).
    #[serde(default)]
    #[allow(dead_code)]
    pub note: String,
}

/// A19 (1964 builds, D-271): an era variant of a recipe, switched on and off at run time by `SetRecipeVariant`.
#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawVariant {
    pub id: String,
    pub recipe: String,
    /// Wage bill per unit over the modern recipe's.
    #[serde(default = "one")]
    pub wage_mult: f64,
    /// Productivity over the modern recipe's (below 1).
    #[serde(default = "one")]
    pub tfp_mult: f64,
    /// The variant's `fx_capex_share` (None = the recipe's).
    #[serde(default)]
    pub fx_capex_share: Option<f64>,
    /// Extra inputs, as shares of the output's base value: `[{ good = "...", share = 0.14 }]`.
    #[serde(default)]
    pub inputs: Vec<RawVariantInput>,
    /// "YYYY-MM": the modern variant takes over again from this month.
    #[serde(default)]
    pub until: Option<String>,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawVariantInput {
    pub good: String,
    pub share: f64,
}

fn one() -> f64 {
    1.0
}

/// Targets of the Milestone 6 cutover calibrator, from Core v3 at 1961-12 (`tools/export_econ_rs_cutover.py`).
/// Empty vectors switch a target off.
#[derive(Clone, Debug, Default, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct CutoverTargets {
    /// Source label, e.g. "core_v3 1961-12".
    #[serde(default)]
    pub source: String,
    /// Exports by legacy 13-sector, Rs lakh a month: pass 2 solves the exportables' opening CET shares to them.
    #[serde(default)]
    pub export_by_sector: Vec<f64>,
    /// Value added by legacy sector, Rs lakh a month (Milestone 9A: the sector calibration's targets).
    #[serde(default)]
    pub va_by_sector: Vec<f64>,
    /// Milestone 9A: Core v3's employment by legacy sector at the cutover, persons (reported against).
    #[serde(default)]
    pub emp_by_sector: Vec<f64>,
    /// Milestone 9A.5: Core v3's autonomous demand by legacy sector (output above its modelled demand), Rs lakh a month.
    #[serde(default)]
    pub va_autonomous_by_sector: Vec<f64>,
    /// Core v3's opening monthly GDP, disposable income and imports (reported against).
    #[serde(default)]
    pub gdp: f64,
    #[serde(default)]
    pub income: f64,
    #[serde(default)]
    pub imports: f64,
    /// Outside flows at the cutover, Rs lakh a month: the public payroll and remittances.
    #[serde(default)]
    pub public_wage_bill: f64,
    #[serde(default)]
    pub remittances: f64,
    /// Pass 2 rounds that rescale the opening to the engine's own first-month demand (0 = off).
    #[serde(default)]
    pub refine_passes: usize,
    /// Milestone 8.5 (D-132): the refine passes open the households on what the boot month pays them (the wage bill
    /// with construction wages, and property income after corporate tax, the state's and outside owners' shares and
    /// interest, where the calibration assumes the whole margin), and the SoL ring at the realised SoL. Off by default.
    #[serde(default)]
    pub hh_anchor: bool,
    /// Milestone 9A.5 (D-156): the boot scales the base-era recipes' input coefficients on energy goods with no home
    /// maker (refined fuels, coal) so that intermediate energy use plus final use meets Core v3's energy import group;
    /// the freed cost share goes to the recipe's margin, so base prices hold. Off by default.
    #[serde(default)]
    pub energy_intensity_solve: bool,
    /// The lowest share of the research energy coefficients the solve may keep.
    #[serde(default = "d_energy_floor")]
    pub energy_intensity_floor: f64,
    /// Milestone 7 (D-106): Core v3's imports by FX group (food_essential, energy_fuel, intermediate,
    /// capital_machinery, consumer), Rs lakh a month. With `import_passes` > 0 the calibrator solves one Armington
    /// factor per group so that the engine's own imports `import_months` months in hold these (scaled to
    /// `imports_total`, when given, so services and other imports are carried in proportion).
    #[serde(default)]
    pub imports_by_group: Vec<f64>,
    #[serde(default)]
    pub imports_total: f64,
    #[serde(default)]
    pub import_passes: usize,
    #[serde(default = "d_import_months")]
    pub import_months: usize,
    /// Milestone 7.5: months averaged, ending two after `import_months` (6 = months 3 to 8 by default).
    #[serde(default = "d_import_window")]
    pub import_window: usize,
    /// v3's import bill in the cutover month (information; `imports_total` is the target).
    #[serde(default)]
    pub imports_cutover: f64,
    /// Milestone 7 (D-111): the poverty headcount the opening year should show (Core v3's); the boot solves
    /// `pov_zeta` so the engine's mean headcount over its first twelve months matches. None = keep the file's zeta.
    #[serde(default)]
    pub poverty_target: Option<f64>,
    /// Milestone 7.5: months the poverty target is a mean over (from the cutover).
    #[serde(default = "d_pov_months")]
    pub poverty_months: usize,
}

fn d_import_months() -> usize {
    6
}

fn d_pov_months() -> usize {
    12
}

fn d_import_window() -> usize {
    6
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawLeverChange {
    pub from: String,
    pub value: f64,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawLever {
    pub default: f64,
    #[serde(default)]
    pub changes: Vec<RawLeverChange>,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawConfig {
    pub engine: EngineParams,
    #[serde(default)]
    pub sector: Vec<RawSector>,
    #[serde(default)]
    pub labour_division: Vec<RawLabour>,
    #[serde(default)]
    pub mobility_edge: Vec<RawMobilityEdge>,
    #[serde(default)]
    pub labour: LabourParams,
    #[serde(default)]
    pub archetype: Vec<RawArchetype>,
    #[serde(default)]
    pub construction: ConstructionParams,
    #[serde(default)]
    pub taluk: Vec<RawTaluk>,
    #[serde(default)]
    pub location: Vec<RawLocation>,
    #[serde(default)]
    pub spatial: SpatialParams,
    #[serde(default)]
    pub underwriting: Underwriting,
    #[serde(default)]
    pub distress: Distress,
    #[serde(default)]
    pub resolution: Resolution,
    #[serde(default)]
    pub fiscal: Fiscal,
    #[serde(default)]
    pub households: HouseholdParams,
    /// 1965 builds A9: local-body finance v2 (`local_bodies.toml`).
    #[serde(default)]
    pub local_bodies: LocalBodiesParams,
    pub good: Vec<RawGood>,
    pub recipe: Vec<RawRecipe>,
    pub buffer_stock: BufferStock,
    pub sol_tiers: Vec<RawSolTier>,
    pub need: Vec<RawNeed>,
    pub levers: BTreeMap<String, RawLever>,
    /// Milestone 6: steady annual drift of a lever's scheduled value, compounding monthly from the cutover (a
    /// baseline productivity trend on `prod.tfp.*`). Patches still set the lever outright.
    #[serde(default)]
    pub lever_drift: BTreeMap<String, f64>,
    /// Development paths: named sets of era-gated recipes a directive opens together (Milestone 6).
    #[serde(default)]
    pub path: Vec<RawPath>,
    /// A19 (1964 builds): era variants of recipes.
    #[serde(default)]
    pub variant: Vec<RawVariant>,
    pub cells: RawCells,
    pub opening: Opening,
    #[serde(default)]
    pub cutover: CutoverTargets,
    pub fx: FxParams,
    pub trade: TradeParams,
    pub shocks: RawShocks,
    pub region: Vec<RawRegion>,
    pub commodity_world: Vec<RawCommodity>,
    pub firms: FirmParams,
    pub fdi: FdiParams,
    pub company: Vec<RawCompany>,
    pub finance: FinanceParams,
    pub portfolio: PortfolioParams,
    pub bank: Vec<RawBank>,
}

fn d_energy_floor() -> f64 {
    0.4
}
