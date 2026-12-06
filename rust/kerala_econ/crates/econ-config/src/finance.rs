//! `companies.toml` and `banks.toml`.
use serde::Deserialize;

use crate::ConfigError;

/// Lenders' gates on new term credit.
#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(default, deny_unknown_fields)]
pub struct Underwriting {
    pub on: bool,
    pub dscr_min: f64,
    pub ebitda_ema_weight: f64,
    /// Coverage floor for the replacement part of a company's plan (none = `dscr_min`): lenders refinance the
    /// upkeep of plant that already earns at a lower floor than they fund expansion.
    pub dscr_replace_min: Option<f64>,
    /// Milestone 8.5 (D-136): a private or foreign company's working capital is held to this many months of its
    /// running cost; the overdraft beyond it is not bridged, so the payments it would have covered fall into arrears
    /// (0 = no cap; the pools and state companies are not capped).
    pub max_wc_months: f64,
    /// Milestone 8.5 (D-136): the buyer at a bankruptcy auction borrows only what keeps its coverage, with the plant's
    /// margin, at `dscr_replace_min` (or `dscr_min`). Off = the acquisition loan is not underwritten.
    pub auction_dscr_on: bool,
}

impl Default for Underwriting {
    fn default() -> Self {
        Underwriting {
            on: true,
            dscr_min: 1.25,
            ebitda_ema_weight: 0.25,
            dscr_replace_min: None,
            max_wc_months: 0.0,
            auction_dscr_on: false,
        }
    }
}

/// Corporate distress: restructuring of viable firms, auction of unviable ones. Off = the Phase 4 default rule.
#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(default, deny_unknown_fields)]
pub struct Distress {
    pub on: bool,
    pub restruct_haircut: f64,
    pub dividend_freeze_months: u32,
    pub auction_haircut: f64,
    pub auction_lag_months: u32,
    pub entry_unmet_thresh: f64,
    pub auction_discount: f64,
}

impl Default for Distress {
    fn default() -> Self {
        Distress {
            on: true,
            restruct_haircut: 0.35,
            dividend_freeze_months: 12,
            auction_haircut: 0.60,
            auction_lag_months: 6,
            entry_unmet_thresh: 0.15,
            auction_discount: 0.40,
        }
    }
}

/// Bank corrective action and resolution.
#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(default, deny_unknown_fields)]
pub struct Resolution {
    pub on: bool,
    pub car_warn: f64,
    pub car_fail: f64,
    pub car_target: f64,
    pub insured_share: f64,
    /// Under corrective action, new term credit is at most this share of the month's term repayments.
    pub pca_term_growth: f64,
}

impl Default for Resolution {
    fn default() -> Self {
        Resolution { on: true, car_warn: 0.06, car_fail: 0.025, car_target: 0.08, insured_share: 0.70, pca_term_growth: 0.50 }
    }
}

/// The debt rule and the plan envelope. Switched by the levers `fiscal.rule_on` and `plan.envelope_on`.
#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(default, deny_unknown_fields)]
pub struct Fiscal {
    pub debt_gdp_target: f64,
    pub step_max: f64,
    pub step_gain: f64,
    pub ratchet_band: f64,
    /// Ceiling of the tax multiplier.
    pub mult_max: f64,
    pub rev_buoy: f64,
    pub ss_share: f64,
    pub min_share_gdp: f64,
    /// The good plan purchases buy (default: the construction good, else the first non-storable taxable good).
    pub plan_good: Option<String>,
    /// Milestone 8.5 (D-133): the plan envelope opens on the calibrated opening income (the base the cutover
    /// calibration sizes plan demand to), so month 1 buys its plan, and buoyancy compares the trailing twelve months'
    /// revenue with the first year's mean rather than one month's. Off = the first month's GDP and revenue.
    pub cutover_anchor: bool,
    /// The boot month's nominal GDP, set by the refine passes when `cutover_anchor` is on (0 = Σ opening income).
    #[serde(skip)]
    pub gdp_anchor: f64,
}

impl Default for Fiscal {
    fn default() -> Self {
        Fiscal {
            debt_gdp_target: 0.55,
            step_max: 0.08,
            step_gain: 0.25,
            ratchet_band: 0.05,
            mult_max: 3.0,
            rev_buoy: 0.50,
            ss_share: 0.60,
            min_share_gdp: 0.04,
            plan_good: None,
            cutover_anchor: false,
            gdp_anchor: 0.0,
        }
    }
}

fn default_maint_rate() -> f64 {
    0.01
}
fn default_cond_decay() -> f64 {
    0.02
}
fn default_cond_recover() -> f64 {
    0.01
}
fn default_const_share() -> f64 {
    0.70
}
fn one() -> f64 {
    1.0
}
fn yes() -> bool {
    true
}
fn default_inf_default() -> f64 {
    0.02
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct FirmParams {
    /// Annual maintenance bill over the book value of plant, bought from the pool company.
    #[serde(default = "default_maint_rate")]
    pub maint_rate_annual: f64,
    /// Condition lost a month with no maintenance, and regained a month with full maintenance.
    #[serde(default = "default_cond_decay")]
    pub cond_decay: f64,
    #[serde(default = "default_cond_recover")]
    pub cond_recover: f64,
    /// With both goods named, capital spending is demand for them; with neither, the Phase 4 wage-and-pool split.
    #[serde(default)]
    pub capex_construction_good: Option<String>,
    #[serde(default)]
    pub capex_machinery_good: Option<String>,
    #[serde(default = "default_const_share")]
    pub capex_const_share: f64,
    pub pool_company: String,
    pub corp_tax_by_kind: [f64; 4],
    pub amort_months: f64,
    pub insolvency_months: u32,
    pub default_share: f64,
    pub cash_buffer_months: f64,
    pub target_utilisation: f64,
    pub invest_kappa: f64,
    pub alpha_util: f64,
    pub alpha_profit: f64,
    pub risk_premium: f64,
    pub max_monthly_invest: f64,
    pub capex_wage_share: f64,
    pub util_ema_alpha: f64,
    /// Basis of the recipes' ICOR: capital over a year of gross output (the starter fixtures) or of value added
    /// (`value_added`: the research catalogue's ICORs are value-added ratios).
    #[serde(default)]
    pub icor_basis: IcorBasis,
    /// Expansion on up to `pool_top_k` recipes a month (pool companies) instead of the single best; replacement of
    /// a recipe's plant falls off below `replace_util_min` smoothed utilisation (scaled by utilisation over it).
    #[serde(default)]
    pub multi_recipe_capex: bool,
    #[serde(default = "default_top_k")]
    pub pool_top_k: usize,
    /// D-92: pools count only utilisation above target in the pull, and rank recipes by pull x labour share^tilt.
    #[serde(default)]
    pub pool_util_pressure: bool,
    /// D-95: the market growth firms expect, a year: plant in use is widened at this rate (0 = off).
    #[serde(default)]
    pub trend_growth_annual: f64,
    /// D-96: dividends and corporate tax come out of profit after depreciation at book value.
    #[serde(default)]
    pub profit_after_depreciation: bool,
    /// D-98: cash above this many months of running costs (and committed project money) is paid out at
    /// `cash_sweep_rate` a month. None = no sweep.
    #[serde(default)]
    pub cash_sweep_months: Option<f64>,
    #[serde(default = "default_sweep_rate")]
    pub cash_sweep_rate: f64,
    /// Milestone 7.5 (D-114): the payout of the small-firm pools (`sme_pool`), which stand for own-account farms,
    /// artisans and traders whose surplus is the household's mixed income. None = each pool's `dividend_payout`.
    #[serde(default)]
    pub sme_pool_payout: Option<f64>,
    /// Milestone 7.5 (D-114): the pools' profit is struck before depreciation (mixed income; their replacement is
    /// paid from deposits and credit like any outlay), whatever `profit_after_depreciation` says for the others.
    #[serde(default)]
    pub sme_pool_gross_profit: bool,
    /// First plant ordered when a directive unlocks a recipe, Rs lakh (0 = none).
    #[serde(default = "default_unlock_seed")]
    pub unlock_seed_capex: f64,
    /// Milestone 8 (`soe.auto_infra_on`): infrastructure recipes whose state operator builds more plant when they run
    /// short, and the months of a quarter between reviews.
    #[serde(default)]
    pub auto_infra_recipes: Vec<String>,
    #[serde(default = "d_infra_review")]
    pub auto_infra_review_months: u32,
    #[serde(default)]
    pub pool_labour_tilt: f64,
    #[serde(default = "default_replace_util")]
    pub replace_util_min: f64,
    /// No dividend while forward debt-service coverage is under `underwriting.dscr_min`.
    #[serde(default)]
    pub dividend_lockup_on: bool,
    /// Condition a plant loses a month per unit of soft-input shortfall.
    #[serde(default = "default_soft_wear")]
    pub soft_wear: f64,
    /// Off: soft inputs are ordinary Leontief inputs again.
    #[serde(default = "yes")]
    pub soft_inputs_on: bool,
    /// Milestone 8.5 (D-135): head-office services. The named companies (not the pools) with plant in
    /// `hq_client_sectors` (legacy 13-sector indices) buy `hq_overhead_share` of last month's sales of that plant as
    /// `hq_good`, from home plant only and at most what it made last month. None or a zero share = off.
    #[serde(default)]
    pub hq_good: Option<String>,
    #[serde(default)]
    pub hq_overhead_share: f64,
    #[serde(default)]
    pub hq_client_sectors: Vec<usize>,
    /// Milestone 9A.5 (D-154): share of a recipe's plant upkeep done by its owners' own labour (bunds, channels, sheds,
    /// boats, kutcha houses), not bought as construction. The recipe's market depreciation is scaled by one minus it,
    /// which moves wear, replacement wishes, the cutover pipeline and the depreciation charge together.
    #[serde(default)]
    pub own_account_upkeep: std::collections::BTreeMap<String, f64>,
}

fn default_soft_wear() -> f64 {
    0.015
}

#[derive(Copy, Clone, Debug, Default, Deserialize, PartialEq, serde::Serialize)]
#[serde(rename_all = "snake_case")]
pub enum IcorBasis {
    #[default]
    GrossOutput,
    ValueAdded,
}

fn default_top_k() -> usize {
    3
}
fn default_replace_util() -> f64 {
    0.70
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct FdiParams {
    pub global_pool: f64,
    /// Milestone 7 (D-109): the regional pool grows at this rate a year.
    #[serde(default)]
    pub pool_growth_annual: f64,
    /// Milestone 7 (D-109): share of disbursed FDI that goes to unlocked export recipes of an opened development
    /// path (the rest to `recipes` as before).
    #[serde(default)]
    pub unlocked_route_share: f64,
    /// Milestone 7 (D-109): an unlocked path recipe's output opens with this export share (0 = the catalogue's), and
    /// its world demand grows at `unlocked_world_growth` a year from the unlock.
    #[serde(default)]
    pub unlocked_cet_share: f64,
    #[serde(default)]
    pub unlocked_world_growth: f64,
    /// Milestone 7 (D-109): an offset added to Kerala's site-choice score (the logit intercept; 0 = none).
    #[serde(default)]
    pub kerala_intercept: f64,
    pub disburse_rate: f64,
    pub company: String,
    pub recipes: Vec<String>,
    pub rival_attractiveness: Vec<f64>,
    pub w_unit_cost: f64,
    pub w_tax: f64,
    pub w_ftz: f64,
    pub w_rer: f64,
    pub w_infra: f64,
    pub w_unrest: f64,
    /// Milestone 8.5 (D-138, Core v3 V3-253): the strike reputation. Strike intensity is the month's working days lost
    /// over the first month's (1 = normal); the reputation's excess over normal rises at `strike_rep_up` a month
    /// towards the intensity above normal x (1 + `strike_rep_band`) and is lived down at `strike_rep_dn`, so a
    /// stationary stream at the normal level never moves it. `w_strike` is its weight in the site choice. Off by default.
    #[serde(default)]
    pub strike_rep_on: bool,
    #[serde(default = "d_rep_up")]
    pub strike_rep_up: f64,
    #[serde(default = "d_rep_dn")]
    pub strike_rep_dn: f64,
    #[serde(default = "d_rep_band")]
    pub strike_rep_band: f64,
    #[serde(default)]
    pub w_strike: f64,
    /// Pre-9A (D-143): an opened export line whose six-month mean utilisation is under this gets FDI in proportion to
    /// `(u / thresh)^2`; the money it does not take goes to the other FDI recipes (0 = off).
    #[serde(default)]
    pub util_route_thresh: f64,
}

fn d_rep_up() -> f64 {
    0.25
}
fn d_rep_dn() -> f64 {
    0.025
}
fn d_rep_band() -> f64 {
    0.25
}

#[derive(Copy, Clone, Debug, Deserialize, PartialEq, serde::Serialize)]
#[serde(rename_all = "snake_case")]
pub enum CompanyKind {
    Soe,
    PrivateDom,
    ForeignFdi,
    SmePool,
    /// A special-purpose vehicle: a state company carrying a Government account (the Food Security Corporation from 1963): no
    /// corporation tax, no dividends, guaranteed by the Treasury (never resolved as insolvent).
    Spv,
}

#[derive(Copy, Clone, Debug, Default, Deserialize, serde::Serialize)]
#[serde(default, deny_unknown_fields)]
pub struct Ownership {
    pub state: f64,
    pub dom_priv: f64,
    pub indian_ext: f64,
    pub foreign_fdi: f64,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawFacility {
    pub recipe: String,
    #[serde(default)]
    pub capacity: f64,
    /// A share of the recipe's opening capacity instead of a quantity (set when capacities are calibrated).
    #[serde(default)]
    pub capacity_share: Option<f64>,
    /// Milestone 8: the taluk the plant stands in (taluk mode; a spawned company's facility).
    #[serde(default)]
    pub taluk: Option<String>,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawCompany {
    pub id: String,
    #[serde(default)]
    pub name: String,
    pub kind: CompanyKind,
    pub bank: String,
    pub ownership: Ownership,
    #[serde(default)]
    pub deposit_weight: f64,
    #[serde(default)]
    pub init_deposits: f64,
    #[serde(default)]
    pub init_wc_loan: f64,
    #[serde(default)]
    pub init_term_loan: f64,
    pub dividend_payout: f64,
    #[serde(default)]
    pub reinvest_share: f64,
    pub max_leverage: f64,
    /// Scales the effective capacity of the company's plant.
    #[serde(default = "one")]
    pub mgmt_efficiency: f64,
    #[serde(default)]
    pub can_expand_recipes: Vec<String>,
    #[serde(default)]
    pub facilities: Vec<RawFacility>,
}

impl RawCompany {
    pub fn check(&self) -> Result<(), ConfigError> {
        let o = self.ownership;
        let parts = [o.state, o.dom_priv, o.indian_ext, o.foreign_fdi];
        let ok = parts.iter().all(|x| *x >= 0.0)
            && (parts.iter().sum::<f64>() - 1.0).abs() < 1e-6
            && (0.0..=1.0).contains(&self.dividend_payout)
            && (0.0..=1.0).contains(&self.reinvest_share)
            && self.max_leverage >= 0.0
            && [self.init_deposits, self.init_wc_loan, self.init_term_loan, self.deposit_weight]
                .iter()
                .all(|x| x.is_finite() && *x >= 0.0)
            && self.facilities.iter().all(|f| f.capacity.is_finite() && f.capacity >= 0.0);
        if ok {
            Ok(())
        } else {
            Err(ConfigError::Invalid(format!("company {}: ownership must sum to 1 and amounts be non-negative", self.id)))
        }
    }
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct FinanceParams {
    pub spread_dep: f64,
    pub spread_wc: f64,
    pub spread_term: f64,
    pub spread_npl: f64,
    pub spread_bond: f64,
    pub small_savings_premium: f64,
    pub chitty_premium: f64,
    pub car: f64,
    pub car_halt: f64,
    pub phi_npl: f64,
    pub npl_decay: f64,
    pub bank_payout: f64,
    pub bond_appetite: f64,
    pub dfi_lakh_pa: f64,
    pub monetise_warn: f64,
    pub bank_trust_npl_weight: f64,
    pub wage_pi_weight: f64,
    pub wage_util_weight: f64,
    pub wage_util_threshold: f64,
    /// Chitty and informal lenders pay households their rate less this default rate, collected from borrowers.
    #[serde(default = "yes")]
    pub chitty_return_on: bool,
    #[serde(default = "default_inf_default")]
    pub inf_default_rate: f64,
    /// Share of a bank's bonds above the statutory ratio it will run down to fund loans (0 = held to maturity:
    /// they count against lending liquidity in full).
    #[serde(default)]
    pub bond_liquidity_share: f64,
    /// Ceiling on a bank's loan growth, a year (D-89): the month's new room is at most loans times the monthly rate,
    /// with a floor of `credit_growth_floor` of its deposits so a bank with few loans can start. None = no ceiling.
    #[serde(default)]
    pub max_credit_growth_annual: Option<f64>,
    #[serde(default = "d_credit_floor")]
    pub credit_growth_floor: f64,
    /// Milestone 7 (D-108): the growth ceiling applies to net expansion only: a bank's monthly room adds back the
    /// term repayments it received, and replacement credit (underwritten at `dscr_replace_min`) is held only to the
    /// capital and liquidity ceilings.
    #[serde(default)]
    pub credit_cap_net_of_amort: bool,
    /// Milestone 7 (D-108): an approved term loan the company's own bank has no room for is syndicated across the
    /// other solvent banks with room, pro rata to their room.
    #[serde(default)]
    pub syndicate_on: bool,
    /// Milestone 8: a bank whose capital over loans is under this ratio pays no dividend, so its profit compounds
    /// into capital (0 = off).
    #[serde(default)]
    pub car_retain_thresh: f64,
    /// Milestone 8 (`credit.dfi_lakh_pa`): refinance not lent within this many months' accrual lapses, and the
    /// banks repay the RBK this share of their refinance a month (ASSUMPTION: a ten-year facility).
    #[serde(default = "d_dfi_carry")]
    pub dfi_carry_months: f64,
    #[serde(default = "d_dfi_amort")]
    pub dfi_amort_monthly: f64,
    /// Milestone 9.5 (D-209): the rate on the RBK's holdings of government debt is the Bank Rate plus this spread
    /// (the debt priced as ways-and-means advances). None = the bond rate (Milestone 9A).
    #[serde(default)]
    pub wma_spread: Option<f64>,
    /// Milestone 9.5 (D-209): the RBK remits `rbk.profit_remit_share` of its profit every month instead of each
    /// January (D-35).
    #[serde(default)]
    pub rbk_remit_monthly: bool,
}

fn d_dfi_carry() -> f64 {
    12.0
}

fn d_dfi_amort() -> f64 {
    1.0 / 120.0
}

fn default_sweep_rate() -> f64 {
    0.1
}

fn d_infra_review() -> u32 {
    3
}

fn default_unlock_seed() -> f64 {
    25.0
}

fn d_credit_floor() -> f64 {
    0.005
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct PortfolioParams {
    pub share0: [f64; 5],
    pub adj_speed: f64,
    pub return_beta: [f64; 5],
    pub gold_inflation_beta: f64,
    pub trust_beta: [f64; 5],
    pub gold_price: f64,
    pub gold_inflation_annual: f64,
    /// Portfolios by household class. Off = one aggregate portfolio.
    #[serde(default = "yes")]
    pub by_class: bool,
    /// `[class][asset]` shares before they are fitted to `share0`.
    #[serde(default = "default_class_share")]
    pub class_share0: [[f64; 5]; 6],
    /// Milestone 9A: an insured-merger haircut falls on the classes by their deposits and a chitty crash by their
    /// chitty claims (`hh_class_assets`), then on each class's cells by wealth. Off: pro rata to cell wealth.
    #[serde(default)]
    pub class_incidence_on: bool,
}

/// PLACEHOLDER mixes of [currency, deposits, small savings, chitty, gold] for
/// [owner, tenant, labourer, worker, middle, business].
fn default_class_share() -> [[f64; 5]; 6] {
    [
        [0.12, 0.55, 0.08, 0.15, 0.10],
        [0.22, 0.45, 0.06, 0.22, 0.05],
        [0.45, 0.20, 0.03, 0.29, 0.03],
        [0.30, 0.45, 0.10, 0.12, 0.03],
        [0.05, 0.66, 0.18, 0.07, 0.04],
        [0.05, 0.64, 0.04, 0.10, 0.17],
    ]
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawBank {
    pub id: String,
    pub deposit_share: f64,
    pub opening_equity: f64,
}
