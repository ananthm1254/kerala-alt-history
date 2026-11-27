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
}
