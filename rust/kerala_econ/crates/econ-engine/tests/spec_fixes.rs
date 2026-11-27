//! Tests for the fixes to the spec (DEVIATIONS.md) that the spec's own acceptance tests do not cover.
mod common;
use common::*;
use econ_config::{ConfigCompiler, ConfigSources};
use econ_engine::Engine;

/// The engine with config text swapped back to the spec as written.
fn with(file: &str, from: &str, to: &str) -> Engine {
    let mut s = ConfigSources::read(&config_dir()).unwrap();
    assert!(s.file_mut(file).contains(from), "{from}");
    *s.file_mut(file) = s.file_mut(file).replace(from, to);
    Engine::new(ConfigCompiler::compile(&s, None).unwrap(), 1962).unwrap()
}

#[test]
fn tier_staging_as_written_starves_the_port() {
    let mut old = with("engine.toml", "staging = \"graph\"", "staging = \"tier\"");
    let mut new = engine(None);
    let input = baseline(&new);
    let port = new.config().recipe_id("cochin_port_ops").unwrap();
    assert_eq!(old.tick_month(&input).unwrap().recipe_output[port], 0.0);
    assert!(new.tick_month(&input).unwrap().recipe_output[port] > 0.0);
}

#[test]
fn grid_lever_cuts_line_losses_without_also_cutting_the_input_coefficient() {
    let mut base = engine(None);
    let mut better = base.clone();
    let input = baseline(&base);
    let mut lever = input.clone();
    patch(&mut lever, "prod.eff.grid_tdl", 1.2);
    let grid = base.config().recipe_id("grid_industrial").unwrap();
    let a = base.tick_month(&input).unwrap();
    let b = better.tick_month(&lever).unwrap();
    assert_eq!(a.recipe_energy_intensity[grid], b.recipe_energy_intensity[grid]);
    // Under a lost-input-free month the lever shows in maximum output only.
    assert!(b.recipe_output[grid] >= a.recipe_output[grid]);
}

#[test]
fn imports_fill_a_rice_shortage_and_are_paid_out_of_reserves() {
    let mut open = engine(None);
    let mut closed = with("goods.toml", "import_share_max = 0.50", "import_share_max = 0.0");
    let mut input = baseline(&open);
    input.sector_lost_days[0] = 0.5;
    let rice = open.config().good_id("rice").unwrap();
    let (a, b) = (run(&mut open, 12, &input), run(&mut closed, 12, &input));
    let imported: f64 = a.iter().map(|o| o.good_imports[rice]).sum();
    assert!(imported > 0.0);
    assert!(b.iter().all(|o| o.good_imports[rice] == 0.0));
    assert!(a[11].good_ration_ratio[rice] >= b[11].good_ration_ratio[rice]);
    assert!(a[11].fx_reserves < b[11].fx_reserves);
    assert!(a.iter().all(|o| o.ledger_max_row_err <= 1e-9 && o.hh_reconciliation_err <= 1e-9));
}
