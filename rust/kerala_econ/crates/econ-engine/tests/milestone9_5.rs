//! Milestone 9.5: engine-fault closure before Milestone 10.
//! - D-195: unlocking the `korea_hci` path phases `thermal_renew_power` into the grids' CES `gen` group with its plants.
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

fn engine() -> Engine {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    Engine::from_config_dir(&dir, None, 1962).unwrap()
}

/// `UnlockPath("korea_hci")` in month 13: no power or GDP cliff against the free run while the first thermal plant builds,
/// and thermal generation enters the grids once it stands.
#[test]
fn test_korea_hci_unlock_phases_thermal_in() {
    const MONTHS: usize = 72;
    let mut free = engine();
    let mut hci = engine();
    let base = free.opening_input();
    let cfg = free.config().clone();
    let thermal = cfg.recipe_id("thermal_gas_solar_gen").unwrap();
    let grids: Vec<usize> =
        ["grid_dist_industrial", "grid_dist_domestic"].iter().map(|r| cfg.recipe_id(r).unwrap()).collect();
    let (mut worst_gdp, mut worst_power) = (f64::INFINITY, f64::INFINITY);
    let mut thermal_out = 0.0;
    for m in 1..=MONTHS {
        let a = free.tick_month(&base).unwrap();
        let mut x = base.clone();
        if m == 13 {
            x.directives.push(Directive::UnlockPath { path_name: "korea_hci".into() });
        }
        let b = hci.tick_month(&x).unwrap();
        if m >= 13 {
            worst_gdp = worst_gdp.min(b.real_gdp / a.real_gdp);
            let pa: f64 = grids.iter().map(|&i| a.recipe_output[i]).sum();
            let pb: f64 = grids.iter().map(|&i| b.recipe_output[i]).sum();
            worst_power = worst_power.min(pb / pa.max(1e-12));
            assert!(b.ledger_max_row_err <= 1e-9 && b.real_gdp.is_finite(), "month {m}");
        }
        if m > MONTHS - 12 {
            thermal_out += b.recipe_output[thermal];
        }
    }
    println!("korea_hci: worst GDP ratio {worst_gdp:.4}, worst grid-output ratio {worst_power:.4}, last-year thermal {thermal_out:.2}");
    assert!(hci.state().unlocked.contains(&thermal), "thermal opened");
    assert!(worst_gdp > 0.95, "no GDP crash: worst ratio {worst_gdp}");
    assert!(worst_power > 0.95, "no power crash: worst grid ratio {worst_power}");
    assert!(thermal_out > 0.0, "thermal plants phase in once built");
}
