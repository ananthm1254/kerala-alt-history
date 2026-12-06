//! Growth analysis fixes (collab/core-v3/GROWTH-STRUCTURE-VS-ASIA.md): D-232, a company's civil or civic project becomes its plant.
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

fn run(months: usize, patches: &[(&str, f64)]) -> Vec<MonthlyOutput> {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    let mut e = Engine::from_config_dir(&dir, None, 1962).unwrap();
    let mut x = e.opening_input();
    x.lever_patches = patches.iter().map(|(k, v)| LeverPatch { key: k.to_string(), value: *v }).collect();
    (0..months).map(|_| e.tick_month(&x).unwrap()).collect()
}

fn capacity(o: &MonthlyOutput, id: &str) -> f64 {
    o.companies.iter().find(|c| c.id == id).map_or(0.0, |c| c.capacity)
}

#[test]
fn d232_off_by_default_changes_nothing() {
    assert_eq!(run(8, &[]), run(8, &[("construction.company_plant_fix", 0.0)]));
}

#[test]
fn d232_the_port_trusts_finished_works_become_its_plant() {
    let n = 48;
    let off = run(n, &[]);
    let on = run(n, &[("construction.company_plant_fix", 1.0)]);
    let (a, b) = (capacity(&off[n - 1], "cochin_port_trust"), capacity(&on[n - 1], "cochin_port_trust"));
    assert!(b > a * 1.02, "port plant with the fix {b} against {a} without");
    assert!(on.iter().all(|o| o.ledger_max_row_err <= 1e-9));
}
