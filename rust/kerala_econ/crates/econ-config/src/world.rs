//! `world.toml`: regions, traded commodities, the FX regime and the optional historical price file.
use std::collections::BTreeMap;

use serde::Deserialize;

use crate::raw::RawGood;
use crate::ConfigError;

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct FxParams {
    pub cover_safe_months: f64,
    pub cover_halt_months: f64,
    pub max_monthly_move: f64,
    pub crawl_speed: f64,
    pub float_speed: f64,
    pub world_inflation_annual: f64,
    pub cif_ema_alpha: f64,
    pub licence_floor: [f64; 5],
    #[serde(default)]
    pub price_history_csv: String,
    /// Payments abroad are cut within the month so that reserves never fall below the floor.
    #[serde(default = "yes")]
    pub hard_floor_on: bool,
    #[serde(default)]
    pub fx_hard_floor: f64,
    /// Milestone 7.5 (D-118): share of the gap to the cover rule's licence that a class closes each month (1 = at
    /// once; below 1 damps the month-to-month swing of a narrow band).
    #[serde(default = "one")]
    pub licence_adjust: f64,
    /// Milestone 7.5 (D-118): the cover the crawl's cover term (`fx.crawl_cover_k`) aims at, months (0 = the licence
    /// band's `cover_safe_months`).
    #[serde(default)]
    pub crawl_cover_target: f64,
    /// `halt_flags.fx_licence_squeeze`: the import-weighted mean non-food licence under `licence_halt_thresh` for
    /// `licence_halt_months` months running, or under `licence_halt_hard` in any month.
    #[serde(default = "d_lic_thresh")]
    pub licence_halt_thresh: f64,
    #[serde(default = "d_lic_hard")]
    pub licence_halt_hard: f64,
    #[serde(default = "d_lic_months")]
    pub licence_halt_months: u32,
    /// Pre-9A (D-141): the crawl's cover deadband, months. Inside `[cover_band_lo, cover_band_hi]` the cover term is
    /// zero; outside it leans on the excess over the nearer edge, relative to that edge. Off while `hi <= lo`
    /// (default 0/0: the old term against `crawl_cover_target`).
    #[serde(default)]
    pub cover_band_lo: f64,
    #[serde(default)]
    pub cover_band_hi: f64,
    /// Pre-9A (D-141): weight of the inflation gap in the crawl (partial PPP pass-through). None = `crawl_speed`.
    #[serde(default)]
    pub crawl_ppp_weight: Option<f64>,
    /// Pre-9A (D-141): the most the crawl moves in a year (log), relaxed to `max_monthly_move` only while cover is
    /// under `cover_halt_months`. 0 = no cap.
    #[serde(default)]
    pub max_crawl_annual: f64,
    /// Pre-9A (D-142): `"staggered"` (default: each class ramps linearly over a quarter of the band) or
    /// `"smoothstep"` (wide overlapping smoothstep ramps over the whole band, with a soft floor above
    /// `licence_ration_months` that eases smoothly to `licence_floor` at `cover_halt_months`).
    #[serde(default = "d_ramp")]
    pub licence_ramp: String,
    #[serde(default)]
    pub licence_ration_months: f64,
    /// Soft floor by class above `licence_ration_months` (None = `licence_floor`).
    #[serde(default)]
    pub licence_soft_floor: Option<[f64; 5]>,
    /// Milestone 9A.5B (D-159): the FX priority waterfall. When the hard floor binds, the month's FX (export earnings,
    /// remittances, aid and reserves above the floor) funds imports tier by tier instead of cutting every non-food
    /// import in proportion: 1 essential food, the fuel survival floor and export feedstocks; 2 intermediates;
    /// 3 capital machinery; 4 consumer and luxury goods (gold and profit repatriation get only what tier 4 leaves).
    #[serde(default)]
    pub waterfall_on: bool,
    /// Tier 1's fuel: this share of each imported energy good's opening use (licence free and protected by the floor).
    #[serde(default = "d_fuel_floor")]
    pub fuel_survival_floor: f64,
    /// Tier 1's export-earning feedstocks (e.g. raw cashew nuts for the Kollam factories): licence free, protected.
    #[serde(default)]
    pub tier1_goods: Vec<String>,
    /// Milestone 9.5 (D-178 fix): essential food (waterfall tier 1b, or the food slot without the waterfall) may not draw
    /// reserves below this many months of the average import bill (`cif_ema`); the tiers after it still can (0 = off).
    #[serde(default)]
    pub food_reserve_floor_months: f64,
}

fn d_fuel_floor() -> f64 {
    0.55
}

fn d_clear_region() -> String {
    "ussr_comecon".into()
}

fn d_ramp() -> String {
    "staggered".into()
}

impl FxParams {
    /// Pre-9A (D-142): the licence a class's rule aims at for `months` of reserve cover.
    pub fn licence_target(&self, class: usize, months: f64) -> f64 {
        if class == 0 {
            return 1.0;
        }
        let span = (self.cover_safe_months - self.cover_halt_months).max(1e-12);
        let x = ((months - self.cover_halt_months) / span).clamp(0.0, 1.0);
        let position = match class {
            4 => 3.0, // luxury goes first
            3 => 2.0, // consumer
            2 => 1.0, // capital machinery
            _ => 0.0, // intermediate
        };
        let hard = self.licence_floor[class];
        if self.licence_ramp != "smoothstep" {
            let ramp = (4.0 * x - position).clamp(0.0, 1.0);
            return hard + (1.0 - hard) * ramp;
        }
        let smooth = |z: f64| {
            let z = z.clamp(0.0, 1.0);
            z * z * (3.0 - 2.0 * z)
        };
        let a = position / 6.0;
        let s = smooth((x - a) / (1.0 - a));
        let soft = self.licence_soft_floor.map(|f| f[class]).unwrap_or(hard).max(hard);
        let ration = self.licence_ration_months.max(self.cover_halt_months);
        let floor = if ration > self.cover_halt_months {
            hard + (soft - hard) * smooth((months - self.cover_halt_months) / (ration - self.cover_halt_months))
        } else {
            soft
        };
        floor + (1.0 - floor) * s
    }
}

fn one() -> f64 {
    1.0
}
fn d_lic_thresh() -> f64 {
    0.60
}
fn d_lic_hard() -> f64 {
    0.45
}
fn d_lic_months() -> u32 {
    3
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct TradeParams {
    pub price_maker_min_share: f64,
    pub import_spare_capacity: f64,
    pub region_choice_elast: f64,
    pub slide_max_rate: f64,
    pub slide_base_months: usize,
    pub quota_region: String,
    pub quota_good: String,
    pub port_good: String,
    /// Milestone 7.5 (D-119): export orders for export-oriented demand-led lines (off by default).
    #[serde(default)]
    pub export_orders_on: bool,
    #[serde(default = "d_eo_elast")]
    pub export_order_elast: f64,
    /// Milestone 9A: trade with `clearing_region` settles in non-convertible clearing rupees (`WorldState::clearing_bal`);
    /// a positive balance does not count as usable reserves (cover, the crawl, debt service). Off by default.
    #[serde(default)]
    pub bilateral_clearing_on: bool,
    #[serde(default = "d_clear_region")]
    pub clearing_region: String,
    /// Milestone 9A.5 (D-157): the account is signed: a balance Kerala owes is financed by the partner (usable reserves
    /// are FX less the balance), and the region's trade is left out of the import floor's reserve test.
    #[serde(default)]
    pub clearing_signed: bool,
    #[serde(default = "d_eo_u0")]
    pub export_order_u0: f64,
    #[serde(default = "d_eo_margin")]
    pub export_min_margin: f64,
    /// A demand-led recipe is export-oriented when it is on a development path or its good's `cet_share0` is at
    /// least this.
    #[serde(default = "d_eo_cet")]
    pub export_order_cet_min: f64,
    /// Inputs imported for export orders clear under a bonded licence (1.0, duty free) whatever `fdi.ftz` is.
    #[serde(default)]
    pub bonded_export: bool,
}

fn d_eo_elast() -> f64 {
    2.0
}
fn d_eo_u0() -> f64 {
    0.80
}
fn d_eo_margin() -> f64 {
    0.05
}
fn d_eo_cet() -> f64 {
    0.50
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawShocks {
    pub groups: Vec<String>,
    pub correlation: Vec<Vec<f64>>,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawRegion {
    pub id: String,
    pub port_share: f64,
    pub base_freight: f64,
    pub gdp_growth_annual: f64,
    pub fx_rel_base: f64,
    #[serde(default)]
    pub demand_weights: BTreeMap<String, f64>,
    #[serde(default)]
    pub supply_weights: BTreeMap<String, f64>,
}

fn yes() -> bool {
    true
}

fn default_clamp() -> [f64; 2] {
    [0.3, 3.0]
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawCommodity {
    pub id: String,
    pub shock_group: String,
    pub shock_rho: f64,
    pub shock_sigma: f64,
    pub kerala_share0: f64,
    pub eps_d: f64,
    pub eps_s: f64,
    pub rival_lag_months: usize,
    pub rival_lam_annual: f64,
    #[serde(default)]
    pub synth_drag_annual: f64,
    #[serde(default = "default_clamp")]
    pub price_clamp: [f64; 2],
    #[serde(default)]
    pub base_inflation_annual: Option<f64>,
    #[serde(default)]
    pub slide_enabled: bool,
    #[serde(default)]
    pub slide_rate: f64,
    #[serde(default)]
    pub slide_reserve_share: f64,
    #[serde(default)]
    pub slide_release_months: u32,
}

#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct Region {
    pub id: String,
    pub port_share: f64,
    pub base_freight: f64,
    pub gdp_growth_annual: f64,
    pub fx_rel_base: f64,
}

#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct Commodity {
    pub good: usize,
    pub p: RawCommodity,
    pub shock_group: usize,
    /// Weights by region, each summing to 1 (or all 0).
    pub demand_w: Vec<f64>,
    pub supply_w: Vec<f64>,
}

#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct World {
    pub fx: FxParams,
    pub trade: TradeParams,
    pub regions: Vec<Region>,
    pub commodities: Vec<Commodity>,
    /// Commodity index of a good.
    pub of_good: Vec<Option<usize>>,
    /// Lower-triangular Cholesky factor of the shock-group correlation.
    pub cholesky: Vec<Vec<f64>>,
    pub quota_region: usize,
    pub quota_good: usize,
    pub port_good: usize,
    /// Annual rows (year, value) of the history file, by column name.
    pub history: BTreeMap<String, Vec<(f64, f64)>>,
    /// Milestone 9A.5B (D-159): goods in the waterfall's tier 1 by name (`fx.tier1_goods`).
    pub tier1_good: Vec<bool>,
    /// Milestone 9A.5B (D-160): the region whose rice (`quota_good`) can be settled in rupees (`india`).
    pub india_region: Option<usize>,
}

impl World {
    /// A history column at a month, linearly interpolated between its rows and held flat outside them.
    pub fn history_at(&self, column: &str, year: i32, month: u8) -> Option<f64> {
        let rows = self.history.get(column)?;
        let t = year as f64 + (month as f64 - 1.0) / 12.0;
        let hi = rows.partition_point(|r| r.0 <= t);
        Some(if hi == 0 {
            rows[0].1
        } else if hi == rows.len() {
            rows[hi - 1].1
        } else {
            let (a, b) = (rows[hi - 1], rows[hi]);
            a.1 + (b.1 - a.1) * (t - a.0) / (b.0 - a.0)
        })
    }

    /// CSV: `year[,month],<good id or gdp_<region>>...`; price columns are indices with the cutover at 1.
    pub fn attach_history(&mut self, text: &str) -> Result<(), ConfigError> {
        let bad = |m: String| ConfigError::Invalid(format!("price history: {m}"));
        let mut lines = text.lines().map(str::trim).filter(|l| !l.is_empty() && !l.starts_with('#'));
        let head: Vec<&str> = lines.next().ok_or_else(|| bad("empty".into()))?.split(',').map(str::trim).collect();
        if head.first() != Some(&"year") {
            return Err(bad("the first column must be year".into()));
        }
        let monthly = head.get(1) == Some(&"month");
        let first = if monthly { 2 } else { 1 };
        let mut cols: BTreeMap<String, Vec<(f64, f64)>> = BTreeMap::new();
        for line in lines {
            let cells: Vec<&str> = line.split(',').map(str::trim).collect();
            let num = |s: &str| s.parse::<f64>().map_err(|_| bad(format!("not a number: {s}")));
            if cells.len() != head.len() {
                return Err(bad(format!("row has {} cells, header {}", cells.len(), head.len())));
            }
            let mut t = num(cells[0])?;
            if monthly {
                t += (num(cells[1])? - 1.0) / 12.0;
            }
            for i in first..head.len() {
                if !cells[i].is_empty() {
                    let v = num(cells[i])?;
                    if !(v.is_finite() && (v > 0.0 || head[i].starts_with("gdp_"))) {
                        return Err(bad(format!("bad value {v} in {}", head[i])));
                    }
                    cols.entry(head[i].to_string()).or_default().push((t, v));
                }
            }
        }
        for rows in cols.values_mut() {
            rows.sort_by(|a, b| a.0.total_cmp(&b.0));
        }
        self.history = cols;
        Ok(())
    }
}

fn cholesky(m: &[Vec<f64>]) -> Option<Vec<Vec<f64>>> {
    let n = m.len();
    let mut l = vec![vec![0.0; n]; n];
    for i in 0..n {
        if m[i].len() != n {
            return None;
        }
        for j in 0..=i {
            let s: f64 = (0..j).map(|k| l[i][k] * l[j][k]).sum();
            if i == j {
                let d = m[i][i] - s;
                if d <= 0.0 {
                    return None;
                }
                l[i][i] = d.sqrt();
            } else {
                l[i][j] = (m[i][j] - s) / l[j][j];
            }
        }
    }
    Some(l)
}

pub(crate) fn compile_world(
    fx: FxParams,
    trade: TradeParams,
    shocks: RawShocks,
    regions: Vec<RawRegion>,
    commodities: Vec<RawCommodity>,
    goods: &[RawGood],
) -> Result<World, ConfigError> {
    let bad = |m: String| ConfigError::Invalid(m);
    let good = |n: &str| {
        goods.binary_search_by(|g| g.id.as_str().cmp(n)).map_err(|_| ConfigError::UnknownGood(n.to_string()))
    };
    if regions.is_empty() || regions.len() > 32 {
        return Err(bad("world needs 1 to 32 regions".into()));
    }
    // Regions keep file order: their position is their id.
    for r in &regions {
        for name in r.demand_weights.keys().chain(r.supply_weights.keys()) {
            good(name)?;
        }
        if !(0.0..=1.0).contains(&r.port_share) || r.fx_rel_base <= 0.0 || r.base_freight < 0.0 {
            return Err(bad(format!("region {}: port_share, fx_rel_base or base_freight", r.id)));
        }
    }
    let cholesky = cholesky(&shocks.correlation)
        .filter(|l| l.len() == shocks.groups.len())
        .ok_or_else(|| bad("shock correlation must be positive definite, one row per group".into()))?;
    let mut of_good = vec![None; goods.len()];
    let mut out = Vec::new();
    for c in commodities {
        let g = good(&c.id)?;
        if of_good[g].is_some() {
            return Err(bad(format!("commodity_world {} appears twice", c.id)));
        }
        if !(c.eps_d > 0.0 && c.price_clamp[0] > 0.0 && c.price_clamp[0] <= 1.0 && c.price_clamp[1] >= 1.0) {
            return Err(bad(format!("commodity_world {}: eps_d or price_clamp", c.id)));
        }
        let weights = |supply: bool| -> Vec<f64> {
            let raw: Vec<f64> = regions
                .iter()
                .map(|r| *if supply { &r.supply_weights } else { &r.demand_weights }.get(&c.id).unwrap_or(&0.0))
                .collect();
            let total: f64 = raw.iter().sum();
            raw.iter().map(|w| if total > 0.0 { w / total } else { 0.0 }).collect()
        };
        let (demand_w, supply_w) = (weights(false), weights(true));
        if goods[g].exportable && demand_w.iter().sum::<f64>() == 0.0 {
            return Err(bad(format!("exportable good {} has no demanding region", c.id)));
        }
        if goods[g].importable && supply_w.iter().sum::<f64>() == 0.0 {
            return Err(bad(format!("importable good {} has no supplying region", c.id)));
        }
        let shock_group = shocks
            .groups
            .iter()
            .position(|x| *x == c.shock_group)
            .ok_or_else(|| bad(format!("unknown shock group {}", c.shock_group)))?;
        of_good[g] = Some(out.len());
        out.push(Commodity { good: g, shock_group, demand_w, supply_w, p: c });
    }
    for (g, raw) in goods.iter().enumerate() {
        if (raw.exportable || raw.importable) && of_good[g].is_none() {
            return Err(bad(format!("traded good {} has no commodity_world entry", raw.id)));
        }
    }
    let mut tier1_good = vec![false; goods.len()];
    for name in &fx.tier1_goods {
        tier1_good[good(name)?] = true;
    }
    if !(0.0..=1.0).contains(&fx.fuel_survival_floor) {
        return Err(bad("fx.fuel_survival_floor must be in [0, 1]".into()));
    }
    let india_region = regions.iter().position(|r| r.id == "india");
    let quota_region = regions
        .iter()
        .position(|r| r.id == trade.quota_region)
        .ok_or_else(|| bad("unknown quota_region".into()))?;
    Ok(World {
        quota_good: good(&trade.quota_good)?,
        port_good: good(&trade.port_good)?,
        regions: regions
            .into_iter()
            .map(|r| Region {
                id: r.id,
                port_share: r.port_share,
                base_freight: r.base_freight,
                gdp_growth_annual: r.gdp_growth_annual,
                fx_rel_base: r.fx_rel_base,
            })
            .collect(),
        quota_region,
        commodities: out,
        of_good,
        cholesky,
        history: BTreeMap::new(),
        tier1_good,
        india_region,
        fx,
        trade,
    })
}
