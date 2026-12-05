//! Monte Carlo ensembles (Milestone 6): one booted engine run under many seeds in parallel (rayon), the same
//! monthly inputs for each, summarised as the 10th, 50th and 90th percentiles of the headline series by month.
use rayon::prelude::*;

use econ_types::*;

use crate::Engine;

/// The series an ensemble summarises, in this order.
pub const METRICS: [&str; 9] = [
    "real_gdp",
    "cpi_yoy",
    "cover_months",
    "unemp_total",
    "unemp_ed",
    "poverty_headcount",
    "mean_sol",
    "fiscal_balance",
    "public_debt_gdp",
];

fn metric(o: &MonthlyOutput, i: usize) -> f64 {
    match i {
        0 => o.real_gdp,
        1 => o.cpi_yoy,
        2 => o.reserve_cover_months,
        3 => o.unemp_total,
        4 => o.unemp_ed,
        5 => o.poverty_headcount,
        6 => o.mean_sol,
        7 => o.fiscal_balance,
        _ => o.public_debt / (12.0 * o.nominal_gdp).max(1e-12),
    }
}

#[derive(Clone, Debug, Default)]
pub struct Band {
    pub p10: Vec<f64>,
    pub p50: Vec<f64>,
    pub p90: Vec<f64>,
}

#[derive(Clone, Debug, Default)]
pub struct Ensemble {
    pub seeds: Vec<u64>,
    pub months: usize,
    /// One band per `METRICS` entry.
    pub bands: Vec<Band>,
}

/// Percentile `q` (0..1) of a sorted slice, linear between ranks.
fn percentile(sorted: &[f64], q: f64) -> f64 {
    if sorted.is_empty() {
        return f64::NAN;
    }
    let x = q * (sorted.len() - 1) as f64;
    let (lo, hi) = (x.floor() as usize, x.ceil() as usize);
    sorted[lo] + (sorted[hi] - sorted[lo]) * (x - lo as f64)
}

/// Milestone 9D: the overlay TOML that switches ensemble shocks on for the named channels: "world" (correlated world
/// commodity prices), "monsoon", "project" and "finance". Unknown names are an error.
pub fn channels_overlay(channels: &[String]) -> Result<String, EconError> {
    let mut out = String::from("[engine]
shocks_on = true
[engine.ensemble]
");
    for c in channels {
        match c.as_str() {
            "world" => {}
            "monsoon" | "project" | "finance" => out.push_str(&format!("{c}_on = true
")),
            other => return Err(EconError::BadInput(format!("unknown ensemble channel {other} (world, monsoon, project, finance)"))),
        }
    }
    Ok(out)
}

/// Runs `base` under each seed for `inputs.len()` months. Deterministic: a seed's run depends only on the seed.
pub fn run(base: &Engine, inputs: &[MonthlyInput], seeds: &[u64]) -> Result<Ensemble, EconError> {
    let runs: Vec<Vec<[f64; 9]>> = seeds
        .par_iter()
        .map(|&s| {
            let mut e = base.reseeded(s);
            inputs
                .iter()
                .map(|i| e.tick_month(i).map(|o| std::array::from_fn(|k| metric(&o, k))))
                .collect::<Result<Vec<_>, _>>()
        })
        .collect::<Result<_, _>>()?;
    let months = inputs.len();
    let bands = (0..METRICS.len())
        .map(|k| {
            let mut b = Band::default();
            for m in 0..months {
                let mut v: Vec<f64> = runs.iter().map(|r| r[m][k]).collect();
                v.sort_by(f64::total_cmp);
                b.p10.push(percentile(&v, 0.1));
                b.p50.push(percentile(&v, 0.5));
                b.p90.push(percentile(&v, 0.9));
            }
            b
        })
        .collect();
    Ok(Ensemble { seeds: seeds.to_vec(), months, bands })
}
