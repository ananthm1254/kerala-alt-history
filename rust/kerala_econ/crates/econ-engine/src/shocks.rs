//! Milestone 9D: the ensemble's extra stochastic channels. All are dead unless `engine.shocks_on` and the channel's own
//! flag (`[engine.ensemble]`) are set, and each draws from its own keyed ChaCha8 stream, so switching one channel never
//! changes the numbers another one draws (nor the world-price stream).
//!
//! 1. Monsoon block bootstrap: a whole historical weather year's 12 monthly rain ratios, keyed ("monsoon", year).
//! 2. Project execution: per-project lognormal (mean 1, Jensen-corrected) schedule and cost multipliers, keyed
//!    ("project_exec/<id>", month) with a project-lifetime component at month `u32::MAX`.
//! 3. Financial stress: a hazard share of company bank loans written off in the month through the default-wave path,
//!    keyed ("fin_hazard", month), scaled up by a rain shortfall and by a slump in world commodity prices.
use econ_config::CompiledConfig;
use econ_types::*;
use econ_world::{keyed_rng, normal};
use rand::RngCore;

/// z of the 90th percentile of a standard normal: a spread factor s (= p90 / median) means sigma = ln s / Z90.
const Z90: f64 = 1.2815515655446004;

pub(crate) fn monsoon_on(cfg: &CompiledConfig) -> bool {
    let e = &cfg.engine.ensemble;
    cfg.engine.shocks_on && e.monsoon_on && !e.rain_years.is_empty()
}

pub(crate) fn project_on(cfg: &CompiledConfig) -> bool {
    cfg.engine.shocks_on && cfg.engine.ensemble.project_on
}

pub(crate) fn finance_on(cfg: &CompiledConfig) -> bool {
    cfg.engine.shocks_on && cfg.engine.ensemble.finance_on
}

/// The bootstrap year's rain ratio for a calendar year and month (1-12): the year is drawn at random, once per
/// calendar year, from the table.
pub(crate) fn rain_ratio(cfg: &CompiledConfig, seed: u64, year: i32, month: u8) -> f64 {
    let t = &cfg.engine.ensemble.rain_years;
    let mut rng = keyed_rng(seed, "monsoon", year as u32);
    let row = (rng.next_u64() % t.len() as u64) as usize;
    (1.0 + cfg.engine.ensemble.monsoon_amp * (t[row][(month - 1) as usize] - 1.0)).max(0.0)
}

/// A project's schedule speed (at most 1: a site cannot beat its plan) and cost multiplier for the month.
#[derive(Clone, Copy, Debug)]
pub(crate) struct Exec {
    pub speed: f64,
    pub cost: f64,
}

fn fnv(h: u64, x: u64) -> u64 {
    x.to_le_bytes().iter().fold(h, |h, b| (h ^ *b as u64).wrapping_mul(0x100000001b3))
}

/// A stable identity for a project (there is no id field): its archetype, owner, company, recipe, size and start CPI.
fn project_id(p: &Project) -> u64 {
    let mut h = 0xcbf29ce484222325_u64;
    for x in [
        p.archetype as u64,
        p.owner as u64,
        p.company as u64,
        p.recipe.map_or(u64::MAX, |r| r as u64),
        p.value.to_bits(),
        p.months as u64,
        p.cpi0.to_bits(),
        p.mat_units.first().map_or(0, |u| u.to_bits()),
    ] {
        h = fnv(h, x);
    }
    h
}

/// (delay spread, cost spread) of an archetype by its class.
fn spreads(cfg: &CompiledConfig, archetype: usize) -> (f64, f64) {
    let e = &cfg.engine.ensemble;
    let id = cfg.construction.archetypes[archetype].id.as_str();
    if id.contains("hydro") {
        (e.hydro_delay, e.hydro_cost)
    } else if id.contains("thermal") || id.contains("smelter") || id.contains("heavy_process") {
        (e.thermal_delay, e.thermal_cost)
    } else if id.contains("highway") || id.contains("rail") || id.contains("port") {
        (e.civil_delay, e.civil_cost)
    } else {
        (e.factory_delay, e.factory_cost)
    }
}

/// The month's execution multipliers of a project. Both lognormal with mean 1 (the exponent carries -sigma^2/2); the
/// project's own draw (month `u32::MAX`) is fixed for its life and a share `project_monthly_share` of sigma is redrawn
/// each month. The schedule multiplier is capped at 1 (delay only), the cost multiplier is not.
pub(crate) fn exec(cfg: &CompiledConfig, seed: u64, month_idx: u32, p: &Project) -> Exec {
    let e = &cfg.engine.ensemble;
    let (d, c) = spreads(cfg, p.archetype);
    let name = format!("project_exec/{:016x}", project_id(p));
    let mut fixed = keyed_rng(seed, &name, u32::MAX);
    let mut monthly = keyed_rng(seed, &name, month_idx);
    let (zd0, zc0) = (normal(&mut fixed), normal(&mut fixed));
    let (zd1, zc1) = (normal(&mut monthly), normal(&mut monthly));
    let share = e.project_monthly_share.clamp(0.0, 1.0);
    let draw = |spread: f64, z0: f64, z1: f64| {
        let sigma = spread.max(1.0).ln() / Z90;
        let (s1, s0) = (sigma * share, sigma * (1.0 - share));
        (s0 * z0 + s1 * z1 - 0.5 * (s0 * s0 + s1 * s1)).exp()
    };
    Exec { speed: draw(d, zd0, zd1).min(1.0), cost: draw(c, zc0, zc1) }
}

/// The month's extra default wave, a share of every company's bank loans (0 when the channel is off). `rain` is the
/// month's effective rain ratio.
pub(crate) fn hazard_wave(cfg: &CompiledConfig, st: &EconState, seed: u64, rain: f64) -> f64 {
    if !finance_on(cfg) {
        return 0.0;
    }
    let e = &cfg.engine.ensemble;
    let mut rng = keyed_rng(seed, "fin_hazard", st.month_idx);
    let z = normal(&mut rng);
    let n = st.world.shock.len().max(1) as f64;
    let slump = (-st.world.shock.iter().sum::<f64>() / n).max(0.0);
    let stress = e.hazard_rain_sens * (1.0 - rain).max(0.0) + e.hazard_world_sens * slump;
    let draw = (e.hazard_sigma * z - 0.5 * e.hazard_sigma * e.hazard_sigma).exp();
    ((e.hazard_base + stress) * draw).clamp(0.0, e.hazard_cap)
}
