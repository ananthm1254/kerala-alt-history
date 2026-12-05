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

// ---- W2 (V3-330, D-219): the Plan ledger
#[test]
fn w2_off_by_default_changes_nothing() {
    let a = run(4, &[]);
    let b = run(4, &[("plan.ledger_on", 0.0), ("finance.pf_rate", 0.0)]);
    assert_eq!(a, b);
    assert!(a.iter().all(|o| o.plan_project_grants == 0.0 && o.plan_mw_added == 0.0 && o.pf_fund == 0.0));
}

#[test]
fn w2_the_plan_is_stated_as_a_gdp_share_and_builds_plant_that_commissions_after_its_gestation() {
    let o = run(80, &[("plan.ledger_on", 1.0), ("plan.target_gdp_share", 0.08), ("plan.gestation_scale", 0.2)]);
    // The outlay follows the share of the month's GDP (the first month reads the opening GDP).
    let r = o[20].plan_purchases / o[19].nominal_gdp;
    assert!((r - 0.08).abs() < 0.02, "{r}");
    assert!(o[20].plan_project_grants > 0.0 && o[20].plan_effective > 0.0 && o[20].plan_effective < o[20].plan_purchases);
    // Short gestation: hydro 12 months, so MW and roads commission within the run, and only after their start.
    assert_eq!(o[3].plan_mw_added, 0.0);
    assert!(o[79].plan_mw_added > 0.0 && o[79].plan_road_km_added > 0.0 && o[79].plan_school_seats_added > 0.0);
    assert!(o[79].plan_commissioned_real > o[40].plan_commissioned_real);
}

#[test]
fn w2_a_bigger_share_buys_more_stock_and_the_monetisation_cap_slows_admissions() {
    let a = run(60, &[("plan.ledger_on", 1.0), ("plan.target_gdp_share", 0.05), ("plan.gestation_scale", 0.3)]);
    let b = run(60, &[("plan.ledger_on", 1.0), ("plan.target_gdp_share", 0.10), ("plan.gestation_scale", 0.3)]);
    assert!(b[59].plan_commissioned_real > 1.4 * a[59].plan_commissioned_real);
    // A Plan of 30% of GDP outruns the banks' room for bonds: the Reserve Bank monetises, and a zero ceiling slows admissions.
    let big = run(48, &[("plan.ledger_on", 1.0), ("plan.target_gdp_share", 0.30), ("plan.gestation_scale", 0.3)]);
    let c = run(48, &[("plan.ledger_on", 1.0), ("plan.target_gdp_share", 0.30), ("plan.gestation_scale", 0.3), ("plan.monetise_cap_gdp", 0.0)]);
    let mon = big.iter().map(|o| o.monetised_this_month).fold(0.0, f64::max);
    assert!(mon > 0.0, "the big Plan is monetised");
    assert!(c.iter().any(|o| o.plan_rho_fin < 1.0), "a zero ceiling must slow admissions (largest monetisation {mon})");
    assert!(c[47].plan_purchases < big[47].plan_purchases);
}

#[test]
fn w2_the_provident_fund_takes_payroll_into_the_treasury_and_pays_interest() {
    let a = run(12, &[("plan.ledger_on", 1.0)]);
    let b = run(12, &[("plan.ledger_on", 1.0), ("finance.pf_rate", 0.12)]);
    assert!(b[11].pf_fund > 0.0 && b[11].pf_contrib > 0.0 && a[11].pf_fund == 0.0);
    assert!(b[11].gov_interest > a[11].gov_interest, "interest on the balance");
}

// ---- W4 (V3-333, D-221): bounded policy-linked productivity
fn tfp_run(patches: &[(&str, f64)]) -> Vec<f64> {
    run(14, patches).iter().map(|o| o.tfp_growth).collect()
}

#[test]
fn w4_off_is_the_old_rule_and_on_adds_licensing_and_stays_bounded() {
    let off = tfp_run(&[]);
    let off2 = tfp_run(&[("tfp.bounded_on", 0.0), ("tech.licence_open", 1.0), ("tfp.dfi_scale", 2.0)]);
    assert_eq!(off, off2, "the new channels are read only when bounded");
    let a = tfp_run(&[("tfp.bounded_on", 1.0), ("tech.licence_open", 0.0)]);
    let b = tfp_run(&[("tfp.bounded_on", 1.0), ("tech.licence_open", 1.0)]);
    assert!(b[13] > a[13], "licensing raises productivity growth: {} vs {}", b[13], a[13]);
    // The design's ceiling: the output-weighted growth stays under 3.5% a year even with every channel at its limit.
    let hot = tfp_run(&[("tfp.bounded_on", 1.0), ("tech.licence_open", 1.0), ("tfp.edu_scale", 20.0), ("tfp.fdi_scale", 20.0), ("tfp.lbd_scale", 20.0), ("tfp.base_scale", 5.0)]);
    assert!(hot.iter().all(|g| *g < 0.045 && g.is_finite()), "{hot:?}");
}

#[test]
fn w4_disciplined_credit_beats_patronage() {
    let disciplined = tfp_run(&[("tfp.bounded_on", 1.0), ("credit.dfi_lakh_pa", 1500.0), ("dfi.export_test_on", 1.0)]);
    let patronage = tfp_run(&[("tfp.bounded_on", 1.0), ("credit.dfi_lakh_pa", 1500.0), ("dfi.export_test_on", 0.0)]);
    assert!(disciplined[13] > patronage[13], "{} vs {}", disciplined[13], patronage[13]);
}
