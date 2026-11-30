//! Milestone 9A (docs/new_engine/milestone_9_design_subphase_handover.md section 1) and the pre-9A stabilisation patch
//! (D-141 to D-143) on the full catalogue at Core v3's real 1961-12 cutover.
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full")
}

fn engine(overlay: Option<&str>) -> Engine {
    Engine::from_config_dir(&dir(), overlay, 1962).unwrap()
}

#[allow(dead_code)]
fn clean(o: &MonthlyOutput) {
    assert!(o.ledger_max_row_err <= 1e-9 && o.hh_reconciliation_err <= 1e-9, "{} {}", o.ledger_max_row_err, o.hh_reconciliation_err);
    assert!(o.real_gdp.is_finite() && o.cpi.is_finite() && o.real_gdp > 0.0);
}

/// D-142: the smoothstep licence ramp has no regime cliff near 3 months, keeps consumer licences at 0.40 or more above
/// 2.5 months, rations only below, and is monotone in cover for every class.
#[test]
fn licence_ramp_has_no_cliff() {
    let e = engine(None);
    let f = &e.config().world.fx;
    assert_eq!(f.licence_ramp, "smoothstep");
    for class in 0..FX_CLASSES {
        let (a, b) = (f.licence_target(class, 2.98), f.licence_target(class, 3.02));
        // A continuous ramp: the old staggered 3.0-2.5 band moved a class up to 0.29 over the same 0.04 months.
        assert!((b - a).abs() < 0.03, "class {class}: {a} at 2.98 against {b} at 3.02");
        let mut last = -1.0;
        for i in 0..=120 {
            let x = f.licence_target(class, 1.0 + 0.04 * i as f64);
            assert!(x >= last - 1e-12, "class {class} not monotone at {}", 1.0 + 0.04 * i as f64);
            last = x;
        }
    }
    for months in [2.5, 2.7, 3.0, 3.5] {
        assert!(f.licence_target(3, months) >= 0.40 - 1e-12);
    }
    assert!(f.licence_target(3, 2.2) < 0.40 && f.licence_target(3, 2.0) <= f.licence_floor[3] + 1e-12);
    assert!((f.licence_target(3, 4.0) - 1.0).abs() < 1e-12);
}
