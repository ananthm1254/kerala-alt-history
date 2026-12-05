//! 1962 builds R1 (V3-292, D-215): the Food Security Corporation on the full catalogue.
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

fn engine() -> Engine {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    Engine::from_config_dir(&dir, None, 1962).unwrap()
}

fn run(months: usize, patches: &[(&str, f64)]) -> Vec<MonthlyOutput> {
    let mut e = engine();
    let mut x = e.opening_input();
    x.lever_patches = patches.iter().map(|(k, v)| LeverPatch { key: k.to_string(), value: *v }).collect();
    (0..months)
        .map(|_| {
            let o = e.tick_month(&x).unwrap();
            assert!(o.ledger_max_row_err <= 1e-9 && o.hh_reconciliation_err <= 1e-9, "{} {}", o.ledger_max_row_err, o.hh_reconciliation_err);
            o
        })
        .collect()
}

#[test]
fn off_by_default_leaves_the_corporation_out() {
    let a = run(3, &[]);
    let b = run(3, &[("fsc.on", 0.0)]);
    assert_eq!(a, b);
    assert!(a.iter().all(|o| o.fsc_cash == 0.0 && o.fsc_debt == 0.0));
}

#[test]
fn the_corporation_takes_the_ration_off_the_treasury_and_keeps_the_ledger_closed() {
    let a = run(4, &[]);
    let b = run(4, &[("fsc.on", 1.0)]);
    for m in 0..4 {
        // The Treasury's revenue and expenditure are net of the issue payments and the procurement.
        let dr = a[m].fiscal_revenue - b[m].fiscal_revenue;
        assert!((dr - b[m].rev_ration).abs() < 1e-6 * b[m].rev_ration.max(1.0), "{dr} {}", b[m].rev_ration);
        assert!((b[m].fsc_result - (b[m].rev_ration - b[m].gov_procurement - b[m].fsc_interest)).abs() < 1e-9);
    }
    assert!((b[0].fsc_cash - 443.0 - b[0].fsc_result).abs() < 1e-9);
}

#[test]
fn a_loss_is_borrowed_and_bears_interest_and_a_takeover_clears_it() {
    // Opening capital 0 and an issue price 20% below cost: the Corporation borrows from its second month.
    let b = run(6, &[("fsc.on", 1.0), ("fsc.opening_capital_lakh", 0.0), ("ration.issue_price", 0.8)]);
    assert!(b[0].fsc_debt > 0.0 && b[5].fsc_debt > b[0].fsc_debt);
    assert!(b[5].fsc_interest > 0.0 && b[5].fsc_cash == 0.0);
    let t = run(6, &[("fsc.on", 1.0), ("fsc.opening_capital_lakh", 0.0), ("ration.issue_price", 0.8), ("fsc.debt_takeover_lakh", 1e9)]);
    assert!(t[5].fsc_debt < b[5].fsc_debt && t[5].fsc_takeover > 0.0);
}

// 1962 builds R4 (V3-295, D-216): `labour.emp_elasticity`.
#[test]
fn emp_elasticity_one_is_the_old_engine_and_less_keeps_more_jobs() {
    let a = run(36, &[]);
    let b = run(36, &[("labour.emp_elasticity", 1.0)]);
    assert_eq!(a, b);
    let c = run(36, &[("labour.emp_elasticity", 0.0)]);
    assert_eq!(a[0], c[0]);                                     // productivity starts at 1: neutral at the cutover
    assert!(c[35].unemp_total < a[35].unemp_total, "{} {}", c[35].unemp_total, a[35].unemp_total);
}
