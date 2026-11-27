#![allow(dead_code)]
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

pub fn config_dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config")
}

pub fn engine(overlay: Option<&str>) -> Engine {
    Engine::from_config_dir(&config_dir(), overlay, 1962).unwrap()
}

/// The baseline external flows. Phase 2 has no investment, so government spending and remittances are the
/// injections that offset the surplus firms retain.
pub fn baseline(e: &Engine) -> MonthlyInput {
    MonthlyInput {
        public_wage_bill: 250.0,
        gov_purchases_by_good: vec![("services_retail".into(), 200.0)],
        cell_remittances: remittances(e, 60.0),
        ..Default::default()
    }
}

pub fn remittances(e: &Engine, total: f64) -> Vec<f64> {
    e.config().cells.income_shares.iter().map(|s| s[3] * total).collect()
}

pub fn run(e: &mut Engine, months: usize, input: &MonthlyInput) -> Vec<MonthlyOutput> {
    (0..months).map(|_| e.tick_month(input).unwrap()).collect()
}

pub fn patch(input: &mut MonthlyInput, key: &str, value: f64) {
    input.lever_patches.push(LeverPatch { key: key.into(), value });
}
