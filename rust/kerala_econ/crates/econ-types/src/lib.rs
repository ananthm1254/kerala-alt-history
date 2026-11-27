//! Shared types: ids, persistent state and the black-box monthly input/output contract.
use serde::{Deserialize, Serialize};

pub mod ids;
pub use econ_ledger::{Institution, Instrument, LedgerMatrix, INSTITUTIONS, INSTRUMENTS, N_INST, N_INSTR};
pub use ids::*;

pub const N_DIV: usize = 5;
pub const N_SET: usize = 3;
pub const N_COM: usize = 5;
pub const N_CLS: usize = 6;
pub const N_CELLS: usize = N_DIV * N_SET * N_COM * N_CLS;
pub const N_SECTORS: usize = 13;
pub const RING: usize = 12;
/// FX licence classes: food_essential, intermediate, capital_machinery, consumer, luxury.
pub const FX_CLASSES: usize = 5;

/// Persistent state of the world side.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct WorldState {
    /// Rupees per foreign unit; 1 at the cutover.
    pub fx_rate: f64,
    pub shock: Vec<f64>,
    /// `[commodity * regions + region]`.
    pub rival_supply: Vec<f64>,
    pub factor_history: Vec<Vec<f64>>,
    pub price_history: Vec<Vec<f64>>,
    pub months_below: Vec<u32>,
    /// Stabilisation fund by good: an earmark inside the Treasury's deposits.
    pub stab_fund: Vec<f64>,
    pub export_ref: Vec<f64>,
    pub export_last: Vec<f64>,
    pub parity_ref: Vec<f64>,
    pub price0: Vec<f64>,
    /// Average monthly import bill; negative until the first month.
    pub cif_ema: f64,
    pub licence: [f64; FX_CLASSES],
    /// Cumulated automatic devaluations on top of the peg lever.
    pub peg_step: f64,
}

#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct HaltFlags {
    pub fx_cover_crisis: bool,
    pub bank_stress: bool,
    pub fiscal_monetisation: bool,
}

/// Household assets: currency, deposits, small savings, chitty and informal claims, gold.
pub const N_ASSETS: usize = 5;
/// Owners of a company: state, domestic private, Indian external, foreign.
pub const N_OWNERS: usize = 4;

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct CompanyState {
    pub id: String,
    /// 0 soe, 1 private_dom, 2 foreign_fdi, 3 sme_pool.
    pub kind: u8,
    pub bank: usize,
    pub ownership: [f64; N_OWNERS],
    pub payout: f64,
    pub reinvest_share: f64,
    pub max_leverage: f64,
    pub can_expand: Vec<usize>,
    /// Capacity by recipe, units a month.
    pub capacity: Vec<f64>,
    /// Sub-ledger of the Firm sector's deposits and loans.
    pub deposits: f64,
    pub wc_loan: f64,
    pub term_loan: f64,
    pub arrears_months: u32,
    /// Output cut after missed debt service, 1 = none.
    pub util_cap: f64,
    /// Last month's operating cash flow and running costs.
    pub op_cash: f64,
    pub running_cost: f64,
    /// (recipe, capacity units by months to completion; slot 0 matures next).
    pub wip: Vec<(usize, Vec<f64>)>,
}

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct BankState {
    pub id: String,
    pub deposit_share: f64,
    pub equity: f64,
    /// Recent write-offs, decaying.
    pub bad_loans: f64,
    /// This month's profit, part of it paid out next month.
    pub profit: f64,
}

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct FinanceState {
    pub companies: Vec<CompanyState>,
    pub banks: Vec<BankState>,
    /// Smoothed utilisation by recipe, for investment.
    pub util_ema: Vec<f64>,
    pub gold_qty: f64,
    /// Bank holdings of public debt over deposits at the cutover.
    pub opening_bond_share: f64,
    /// Softmax constants that reproduce the cutover shares.
    pub asset_const: [f64; N_ASSETS],
    pub fdi_backlog: f64,
    /// Public debt the central bank has had to buy, and all deficit borrowing, cumulated.
    pub monetised: f64,
    pub borrowed: f64,
}

#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct CompanyOut {
    pub id: String,
    pub deposits: f64,
    pub wc_loan: f64,
    pub term_loan: f64,
    pub capacity: f64,
    pub wip: f64,
    pub output_value: f64,
    pub op_cash: f64,
    pub capex: f64,
    pub new_term_loan: f64,
    pub interest: f64,
    pub corp_tax: f64,
    pub dividends_gov: f64,
    pub dividends_hh: f64,
    pub repatriated: f64,
    pub default_amount: f64,
    pub arrears_months: u32,
}

#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct BankOut {
    pub id: String,
    pub equity: f64,
    pub deposits: f64,
    pub loans: f64,
    pub npl_ratio: f64,
    pub car: f64,
    pub credit_room: f64,
    pub wc_rate: f64,
    pub term_rate: f64,
    pub new_wc: f64,
    pub new_term: f64,
}

/// (division, settlement, community, class) of a cell index.
pub fn cell_dims(i: usize) -> (usize, usize, usize, usize) {
    (i / (N_SET * N_COM * N_CLS), (i / (N_COM * N_CLS)) % N_SET, (i / N_CLS) % N_COM, i % N_CLS)
}

#[derive(Debug, thiserror::Error)]
pub enum EconError {
    #[error("ledger invariant violated: {0}")]
    LedgerInvariantViolation(String),
    #[error("bad input: {0}")]
    BadInput(String),
    #[error("snapshot: {0}")]
    Snapshot(String),
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct EconState {
    pub month_idx: u32,
    pub year: i32,
    pub month: u8,
    pub ledger: LedgerMatrix,

    pub good_price: Vec<f64>,
    pub good_inventory: Vec<f64>,
    /// EMA of real sales, or of real demand (`engine.ema_tracks_demand`), units/month.
    pub good_sales_ema: Vec<f64>,
    pub good_ration_stock: Vec<f64>,

    pub rec_capacity: Vec<f64>,
    pub rec_output: Vec<f64>,
    pub rec_util: Vec<f64>,
    pub rec_unit_cost: Vec<f64>,
    pub rec_condition: Vec<f64>,
    /// Planted-area factor of supply-led recipes.
    pub rec_supply_factor: Vec<f64>,
    /// Output of each good last month (all producers).
    pub good_prev_output: Vec<f64>,
    pub world: WorldState,
    pub finance: FinanceState,

    pub hh_persons: Vec<f64>,
    pub hh_adult_equiv: Vec<f64>,
    pub hh_ye: Vec<f64>,
    pub hh_wealth: Vec<f64>,
    pub hh_sol_ema: Vec<f64>,
    pub hh_sol_ring: Vec<f64>,
    pub hh_inc_ring: Vec<f64>,
    pub hh_money_gap: f64,

    pub cpi: f64,
    /// CPI of the last 12 months, indexed by calendar month - 1.
    pub cpi_ring: [f64; RING],
    pub wage_index: f64,
    /// Last month's firm sales receipts less wages: the surplus paid out this month.
    pub firm_surplus: f64,
}

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, deny_unknown_fields)]
pub struct MonthlyInput {
    /// 0 = take the engine's next month.
    pub year: i32,
    pub month: u8,
    pub cell_persons: Vec<f64>,
    pub cell_adult_equiv: Vec<f64>,
    /// None = normal (1.0).
    pub rain_ratio: Option<f64>,
    pub sector_lost_days: [f64; N_SECTORS],
    pub border_price_overrides: Vec<(String, f64)>,
    pub public_wage_bill: f64,
    /// Government spending by good, Rs lakh.
    pub gov_purchases_by_good: Vec<(String, f64)>,
    pub cell_remittances: Vec<f64>,
    pub lever_patches: Vec<LeverPatch>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct LeverPatch {
    pub key: String,
    pub value: f64,
}

#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct MonthlyOutput {
    pub month_idx: u32,
    pub year: i32,
    pub month: u8,
    pub nominal_gdp: f64,
    pub real_gdp: f64,
    pub cpi: f64,
    pub cpi_yoy: f64,
    pub poverty_headcount: f64,
    pub mean_sol: f64,
    pub fiscal_revenue: f64,
    pub fiscal_expenditure: f64,
    pub fiscal_balance: f64,
    pub sector_output_real: [f64; N_SECTORS],
    pub sector_output_nom: [f64; N_SECTORS],
    pub sector_price: [f64; N_SECTORS],
    pub sector_util: [f64; N_SECTORS],
    pub good_prices: Vec<f64>,
    pub good_supply: Vec<f64>,
    pub good_demand: Vec<f64>,
    pub good_ration_ratio: Vec<f64>,
    pub good_imports: Vec<f64>,
    pub good_exports: Vec<f64>,
    pub recipe_output: Vec<f64>,
    pub recipe_bottleneck_good: Vec<Option<u16>>,
    pub recipe_unit_cost: Vec<f64>,
    /// Energy inputs used per unit of output.
    pub recipe_energy_intensity: Vec<f64>,
    pub cell_consumption: Vec<f64>,
    pub cell_saving: Vec<f64>,
    pub cell_sol: Vec<f64>,
    pub cell_dsol: Vec<f64>,
    pub cell_p_eff: Vec<f64>,
    pub cell_deprived: Vec<f64>,
    /// Aggregate saving over disposable income plus remittances.
    pub saving_rate: f64,
    /// Household spending share by need, in compiled need order (sorted by id).
    pub need_spend_share: Vec<f64>,
    pub fx_reserves: f64,
    pub ledger_max_row_err: f64,
    pub hh_reconciliation_err: f64,
    pub world_price: Vec<f64>,
    pub fx_rate: f64,
    pub reserve_cover_months: f64,
    pub fx_licence: [f64; FX_CLASSES],
    pub export_value: f64,
    pub import_value: f64,
    /// Units shipped to and from each region, all goods.
    pub region_exports: Vec<f64>,
    pub region_imports: Vec<f64>,
    /// Port units asked for by trade, and the share of non-food maritime volume shipped.
    pub port_trade_demand: f64,
    pub port_ratio: f64,
    pub export_duty_revenue: f64,
    pub slide_duty_revenue: f64,
    pub stab_subsidy_paid: f64,
    pub stab_fund: Vec<f64>,
    pub slide_rate: Vec<f64>,
    pub halt_flags: HaltFlags,
    pub companies: Vec<CompanyOut>,
    pub banks: Vec<BankOut>,
    pub bank_rate: f64,
    pub deposit_rate: f64,
    pub bond_stock: f64,
    pub small_savings: f64,
    pub gov_interest: f64,
    pub monetised_this_month: f64,
    /// Shares of currency, deposits, small savings, chitty and gold.
    pub portfolio: [f64; N_ASSETS],
    pub gold_qty: f64,
    pub investment: f64,
    pub fdi_commitments: f64,
    pub fdi_disbursed: f64,
    pub wage_index: f64,
}
