//! 1963 builds (Rust track): W1 the FX priority waterfall and the crisis route (D-217, D-218).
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
fn w1_off_by_default_changes_nothing() {
    let a = run(6, &[]);
    let b = run(6, &[("fx.priority_waterfall_on", 0.0), ("bop.imf_standby_on", 0.0), ("bop.consortium_on", 0.0)]);
    assert_eq!(a, b);
    assert!(a.iter().all(|o| o.bop_imf_drawn == 0.0 && o.bop_consortium_drawn == 0.0 && o.bop_imf_active == 0.0));
}

#[test]
fn w1_the_waterfall_throttles_capital_and_intermediates_to_the_tier3_floor_and_consumer_goods_to_the_tier4_floor() {
    // A trigger far above the cover keeps every tier throttled: tier 3 at its floor 0.35, tier 4 at its floor 0.10.
    let o = run(30, &[("fx.priority_waterfall_on", 1.0), ("fx.licence_trigger_months", 99.0)]);
    let l = o[29].fx_licence;
    assert!(l[0] == 1.0, "{l:?}");
    assert!((l[1] - 0.35).abs() < 0.02 && (l[2] - 0.35).abs() < 0.02, "{l:?}");
    assert!(l[3] < 0.25 && l[4] < 0.25, "{l:?}");
}

#[test]
fn w1_the_stand_by_pays_four_quarterly_tranches_as_external_debt_and_its_conditions_lapse() {
    let o = run(40, &[("bop.imf_standby_on", 1.0), ("fx.crisis_trigger_months", 99.0)]);
    let plain = run(40, &[("fx.crisis_trigger_months", 99.0)]);
    assert!(o[2].bop_imf_active == 1.0 && o[2].bop_imf_drawn > 0.0);
    assert!(o[39].bop_imf_drawn > o[2].bop_imf_drawn && o[39].ext_debt > plain[39].ext_debt);
    assert!(o[20].bop_imf_active == 1.0 && o[30].bop_imf_active == 0.0, "conditions last 24 months");
    // The sales tax is higher under the conditions.
    assert!(o[10].rev_sales_tax > plain[10].rev_sales_tax);
}

#[test]
fn w1_the_consortium_lends_its_share_of_gdp_for_its_term() {
    let o = run(14, &[("bop.consortium_on", 1.0), ("bop.consortium_months", 6.0), ("bop.consortium_gdp_share", 0.02)]);
    assert!(o[5].bop_consortium_drawn > o[0].bop_consortium_drawn);
    assert_eq!(o[6].bop_consortium_drawn, o[13].bop_consortium_drawn, "the loan stops after the term");
    let share = o[13].bop_consortium_drawn / (12.0 * o[13].nominal_gdp) * 12.0 / 6.0;
    assert!(share > 0.005 && share < 0.06, "{share}");
}
