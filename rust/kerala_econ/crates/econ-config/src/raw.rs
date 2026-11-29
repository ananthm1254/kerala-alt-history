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

#[derive(Copy, Clone, Debug, Deserialize, PartialEq)]
#[serde(rename_all = "snake_case")]
pub enum Rationing {
    Proportional,
    Priority,
}

#[derive(Copy, Clone, Debug, Default, Deserialize, PartialEq)]
#[serde(rename_all = "snake_case")]
pub enum PriceRule {
    /// Bounded flow-gap and inventory-gap pressure: bigger shortages move prices more.
    #[default]
    FlowInventory,
    /// The Phase 1-4 rule: log of demand over stock-adjusted supply.
    LogRatio,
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

#[derive(Clone, Debug, Deserialize)]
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
    pub base_year: i32,
    pub base_month: u8,
    pub ledger_tol: f64,
    pub price_floor: f64,
    pub price_eps: f64,
    pub inv_gap_speed: f64,
    pub prod_adjust: f64,
    pub onam_month: u8,
    pub sales_ema_alpha: f64,
    /// Share of unmet demand counted in the sales average: 0 = sales only (the first spec), 1 = full demand.
    pub unmet_demand_weight: f64,
    pub auto_calibrate_cutover: bool,
    /// Correlated world-price shocks (ensemble runs).
    pub shocks_on: bool,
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
#[derive(Clone, Debug, Deserialize)]
#[serde(untagged)]
pub enum SectorRef {
    Legacy(u16),
    Named(String),
}

/// An entry of the optional sector registry. Other keys are catalogue metadata.
#[derive(Clone, Debug, Deserialize)]
pub struct RawSector {
    pub id: String,
    pub legacy_13_sector: u16,
}

#[derive(Clone, Debug, Deserialize)]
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

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RawInput {
    pub good: String,
    pub qty: f64,
}

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RawCesItem {
    pub good: String,
    pub alpha: f64,
}

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RawCesGroup {
    pub name: String,
    pub sigma: f64,
    /// Total units of the group per unit of output.
    pub qty: f64,
    pub items: Vec<RawCesItem>,
}

#[derive(Copy, Clone, Debug, Deserialize, PartialEq)]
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

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RawRecipe {
    pub id: String,
    pub output_good: String,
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

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ByClass {
    pub alpha1: [f64; 6],
    pub alpha2: [f64; 6],
    pub lambda: [f64; 6],
    pub pit_rate: [f64; 6],
    pub ration_class_tilt: [f64; 6],
    pub within_cell_sigma: [f64; 6],
}

#[derive(Clone, Debug, Deserialize)]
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

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RawSolTier {
    pub sol: f64,
    pub shares: BTreeMap<String, f64>,
}

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RawNeedGood {
    pub id: String,
    pub weight: f64,
    pub availability: f64,
}

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RawNeed {
    pub id: String,
    pub sigma: f64,
    pub ration_priority: bool,
    #[serde(default)]
    pub ration_good: Option<String>,
    pub goods: Vec<RawNeedGood>,
}

#[derive(Clone, Debug, Deserialize)]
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
}

#[derive(Clone, Debug, Deserialize)]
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
}

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RawLeverChange {
    pub from: String,
    pub value: f64,
}

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RawLever {
    pub default: f64,
    #[serde(default)]
    pub changes: Vec<RawLeverChange>,
}

#[derive(Clone, Debug, Deserialize)]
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
    pub good: Vec<RawGood>,
    pub recipe: Vec<RawRecipe>,
    pub buffer_stock: BufferStock,
    pub sol_tiers: Vec<RawSolTier>,
    pub need: Vec<RawNeed>,
    pub levers: BTreeMap<String, RawLever>,
    pub cells: RawCells,
    pub opening: Opening,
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
