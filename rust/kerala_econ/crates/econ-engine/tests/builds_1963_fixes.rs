//! 1963 builds, A12-D fixes (D-222): the reserve rules (need-based consortium, early repayment above a cover ceiling) and the crawl's
//! consistency with the licence trigger.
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

#[test]
fn fixes_off_by_default_change_nothing() {
    let a = run(8, &[]);
    let b = run(
        8,
        &[("bop.consortium_cover_cap", 0.0), ("rbk.prepay_share", 0.0), ("fx.crawl_ppp_weight", -1.0), ("fx.crawl_follow_trigger", 0.0), ("fx.crawl_k_low", 0.0)],
    );
    assert_eq!(a, b);
    assert!(a.iter().all(|o| o.ext_prepaid == 0.0));
}

#[test]
fn the_consortium_with_a_cover_cap_lends_only_to_fill_a_gap() {
    let on = [("bop.consortium_on", 1.0), ("bop.consortium_months", 12.0)];
    let free = run(10, &on);
    let mut capped_low: Vec<(&str, f64)> = on.to_vec();
    capped_low.push(("bop.consortium_cover_cap", 1.0)); // cover is above 1 month: nothing is lent
    let mut capped_high: Vec<(&str, f64)> = on.to_vec();
    capped_high.push(("bop.consortium_cover_cap", 99.0));
    let a = run(10, &capped_low);
    let b = run(10, &capped_high);
    assert!(free[9].bop_consortium_drawn > 0.0);
    assert_eq!(a[9].bop_consortium_drawn, 0.0, "the cap is under the cover");
    assert_eq!(b[9].bop_consortium_drawn, free[9].bop_consortium_drawn, "a cap far above the cover changes nothing");
}

#[test]
fn reserves_above_the_ceiling_repay_external_debt_early() {
    let plain = run(12, &[]);
    let pre = run(12, &[("rbk.prepay_share", 0.5), ("rbk.cover_ceiling_months", 1.0)]);
    let high = run(12, &[("rbk.prepay_share", 0.5), ("rbk.cover_ceiling_months", 99.0)]);
    assert!(pre.iter().map(|o| o.ext_prepaid).sum::<f64>() > 0.0);
    assert!(pre[11].ext_debt < plain[11].ext_debt, "{} {}", pre[11].ext_debt, plain[11].ext_debt);
    assert!(pre[11].fx_reserves < plain[11].fx_reserves);
    assert!(high.iter().all(|o| o.ext_prepaid == 0.0), "a ceiling above the cover repays nothing");
    assert!(pre.iter().all(|o| o.ledger_max_row_err <= 1e-9));
}

#[test]
fn the_crawl_depreciates_below_the_licence_trigger_once_it_follows_it() {
    let base = [("fx.regime", 1.0), ("fx.priority_waterfall_on", 1.0), ("fx.crawl_ppp_weight", 0.0), ("fx.crawl_cover_k", 0.0), ("fx.licence_trigger_months", 99.0)];
    let off = run(12, &base);
    let mut p = base.to_vec();
    p.extend([("fx.crawl_follow_trigger", 1.0), ("fx.crawl_k_low", 1.0)]);
    let on = run(12, &p);
    assert!((off[11].fx_rate - off[0].fx_rate).abs() < 1e-9, "no cover term and no inflation weight: the rate holds");
    assert!(on[11].fx_rate > off[11].fx_rate * 1.02, "{} {}", on[11].fx_rate, off[11].fx_rate);
}

#[test]
fn the_crawl_ppp_weight_scales_the_pass_through() {
    let base = [("fx.regime", 1.0), ("fx.crawl_cover_k", 0.0)];
    let mut hi = base.to_vec();
    hi.push(("fx.crawl_ppp_weight", 1.0));
    let mut zero = base.to_vec();
    zero.push(("fx.crawl_ppp_weight", 0.0));
    let (a, b) = (run(24, &hi), run(24, &zero));
    assert!((b[23].fx_rate - b[0].fx_rate).abs() < 1e-9);
    assert!(a[23].fx_rate != b[23].fx_rate);
}

#[test]
fn d223_india_export_tariff_cuts_exports_to_india_and_the_infra_multipliers_start_at_one() {
    let a = run(6, &[]);
    let b = run(6, &[("india.export_tariff", 0.0)]);
    assert_eq!(a, b, "off is the old path");
    let t = run(6, &[("india.export_tariff", 0.4)]);
    assert!(t[5].export_value < a[5].export_value, "{} {}", t[5].export_value, a[5].export_value);
    assert!(t.iter().all(|o| o.ledger_max_row_err <= 1e-9));
    assert!(a.iter().all(|o| o.infra_mult_agri == 1.0 && o.infra_mult_mfg == 1.0 && o.infra_mult_serv == 1.0));
}

#[test]
fn d224_the_landed_weight_passes_a_tariff_into_prices_and_zero_is_the_old_rule() {
    let a = run(6, &[]);
    assert_eq!(a, run(6, &[("trade.landed_weight_scale", 0.0)]));
    let off = run(8, &[("import.tariff_default", 0.4)]);
    let on = run(8, &[("import.tariff_default", 0.4), ("trade.landed_weight_scale", 0.5)]);
    assert!(on[7].cpi > off[7].cpi * 1.01, "{} {}", on[7].cpi, off[7].cpi);
}
