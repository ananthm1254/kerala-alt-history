//! Milestone 9B: the domain feeds Core v3 passes in `mode = 2` (D-165 to D-168), on the full catalogue at the real
//! 1961-12 cutover. Each feed is optional: empty or None leaves the engine as it was.
use std::path::PathBuf;

use econ_config::CompiledConfig;
use econ_engine::Engine;
use econ_types::*;

fn engine() -> Engine {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    Engine::from_config_dir(&dir, None, 1962).unwrap()
}

fn clean(o: &MonthlyOutput) {
    assert!(o.ledger_max_row_err <= 1e-9 && o.hh_reconciliation_err <= 1e-9, "{} {}", o.ledger_max_row_err, o.hh_reconciliation_err);
    assert!(o.cum_hh_rounding_adj.abs() <= 1e-6, "{}", o.cum_hh_rounding_adj);
    assert!(o.real_gdp.is_finite() && o.cpi.is_finite() && o.real_gdp > 0.0);
}

/// Ticks `months` months of the opening input, with `f` changing the input of month `at` (1-based) onwards.
fn run(months: usize, at: usize, f: impl Fn(&mut MonthlyInput)) -> Vec<MonthlyOutput> {
    let mut e = engine();
    let base = e.opening_input();
    (1..=months)
        .map(|m| {
            let mut x = base.clone();
            if m >= at {
                f(&mut x);
            }
            let o = e.tick_month(&x).unwrap();
            clean(&o);
            o
        })
        .collect()
}

#[test]
fn empty_feeds_change_nothing() {
    let a = run(3, 1, |_| {});
    let b = run(3, 1, |x| {
        x.ext_tfp_mult = vec![1.0; N_LEGACY_SECTORS];
        x.recipe_cap_mult = vec![("paddy_trad_1961".into(), 1.0)];
        x.abkari_excise_lakh = Some(0.0);
        x.cell_wealth_follows_persons = true;
    });
    assert_eq!(a, b);
}

#[test]
fn ext_tfp_mult_scales_supply_without_compounding() {
    let a = run(4, 2, |_| {});
    let b = run(4, 2, |x| x.ext_tfp_mult = vec![0.8; N_LEGACY_SECTORS]);
    assert_eq!(a[0], b[0]);
    for m in 1..4 {
        assert!(b[m].real_gdp < 0.97 * a[m].real_gdp, "month {}: {} vs {}", m + 1, b[m].real_gdp, a[m].real_gdp);
    }
    // Not stored: one month at 0.8, then back to none, ends near the free run.
    let c = run(8, 2, |_| {});
    let mut e = engine();
    let base = e.opening_input();
    let mut last = None;
    for m in 1..=8 {
        let mut x = base.clone();
        if m == 2 {
            x.ext_tfp_mult = vec![0.8; N_LEGACY_SECTORS];
        }
        last = Some(e.tick_month(&x).unwrap());
    }
    let last = last.unwrap();
    assert!((last.real_gdp / c[7].real_gdp - 1.0).abs() < 0.03, "{} vs {}", last.real_gdp, c[7].real_gdp);
    // By registry sector: the length is checked.
    let mut e = engine();
    let mut x = e.opening_input();
    x.ext_tfp_mult = vec![1.0; 5];
    assert!(e.tick_month(&x).is_err());
}

#[test]
fn recipe_cap_mult_cuts_that_recipe() {
    let e = engine();
    let r = e.config().recipes.iter().position(|r| r.id == "paddy_trad_1961").unwrap();
    let a = run(3, 1, |_| {});
    let b = run(3, 1, |x| x.recipe_cap_mult = vec![("paddy_trad_1961".into(), 0.7), ("paddy_trad_1961".into(), 0.8)]);
    for m in 0..3 {
        assert!(b[m].recipe_output[r] < 0.6 * a[m].recipe_output[r], "{} vs {}", b[m].recipe_output[r], a[m].recipe_output[r]);
    }
    let mut e = engine();
    let mut x = e.opening_input();
    x.recipe_cap_mult = vec![("no_such_recipe".into(), 0.5)];
    assert!(e.tick_month(&x).is_err());
}

#[test]
fn abkari_excise_and_transfers_reach_the_treasury() {
    let a = run(2, 1, |_| {});
    let b = run(2, 1, |x| x.abkari_excise_lakh = Some(40.0));
    let c = run(2, 1, |x| x.gov_transfers = 25.0);
    let d = run(2, 1, |x| x.gov_extra_spend = vec![("svc_public_admin".into(), 30.0)]);
    // Excise is revenue; households spend less, so sales tax moves a little too.
    let dr = b[0].fiscal_revenue - a[0].fiscal_revenue;
    assert!(dr > 38.0 && dr < 41.0, "{dr}");
    assert!(b[0].cell_consumption.iter().sum::<f64>() < a[0].cell_consumption.iter().sum::<f64>());
    let dx = c[0].fiscal_expenditure - a[0].fiscal_expenditure;
    assert!(dx > 24.0 && dx < 26.0, "{dx}");
    assert!(c[0].cell_consumption.iter().sum::<f64>() > a[0].cell_consumption.iter().sum::<f64>());
    // Extra purchases come on top of the Plan, which still runs.
    assert!(d[0].plan_purchases > 0.0 && (d[0].plan_purchases - a[0].plan_purchases).abs() < 1e-6 * a[0].plan_purchases);
    // Filled at the market's ratio, like every government purchase.
    let dg = d[0].fiscal_expenditure - a[0].fiscal_expenditure;
    assert!(dg > 15.0 && dg < 30.5, "{dg}");
}

#[test]
fn public_posts_by_skill_fill_posts_first() {
    let e = engine();
    let ng = e.config().labour.divisions.len();
    assert_eq!(ng, 12);
    let clerical = e.config().labour.divisions.iter().position(|d| d.id == "clerical_admin_support").unwrap();
    let a = run(2, 1, |x| x.labour = Some(LabourInput { public_posts_by_div: vec![0.0; 12], ..Default::default() }));
    let b = run(2, 1, |x| {
        let mut posts = vec![0.0; 12];
        posts[clerical] = 50_000.0;
        x.labour = Some(LabourInput { public_posts_by_div: posts, ..Default::default() });
    });
    assert!(b[0].unemp_ed < a[0].unemp_ed || b[0].unemp_total < a[0].unemp_total, "{} {}", b[0].unemp_total, a[0].unemp_total);
}

/// January class mobility: 3% of each group's labourers become workers. With `cell_wealth_follows_persons` they take
/// their wealth per person; either way HH-3 holds.
#[test]
fn january_headcount_shift_keeps_hh3() {
    let mut e = engine();
    let base = e.opening_input();
    for _ in 0..12 {
        clean(&e.tick_month(&base).unwrap());
    }
    let persons = e.state().hh_persons.clone();
    let wealth0: f64 = e.state().hh_wealth.iter().sum();
    let mut shifted = persons.clone();
    for g in 0..N_CELLS / N_CLS {
        let moved = 0.03 * persons[g * N_CLS];
        shifted[g * N_CLS] -= moved;
        shifted[g * N_CLS + 1] += moved;
    }
    let mut with = engine();
    with.restore_bytes(&e.snapshot_bytes().unwrap()).unwrap();
    let mut x = base.clone();
    x.cell_persons = shifted.clone();
    let o_without = e.tick_month(&x).unwrap();
    clean(&o_without);
    x.cell_wealth_follows_persons = true;
    let o_with = with.tick_month(&x).unwrap();
    clean(&o_with);
    let class = |e: &Engine, k: usize| -> f64 { (0..N_CELLS).filter(|i| i % N_CLS == k).map(|i| e.state().hh_wealth[i]).sum() };
    assert!(class(&with, 1) > class(&e, 1) && class(&with, 0) < class(&e, 0));
    // The move itself conserves wealth (HH-3 above would fail by the amount otherwise); after the month the total
    // differs only through the classes' different spending.
    let total = |e: &Engine| e.state().hh_wealth.iter().sum::<f64>();
    assert!((total(&with) - total(&e)).abs() < 5e-3 * wealth0, "{} {}", total(&with), total(&e));
    assert_eq!((o_with.year, o_with.month), (1963, 1));
}

/// The calibrated config survives the disk cache's bincode round trip exactly.
#[test]
fn calibrated_config_round_trips() {
    let e = engine();
    let c = e.config().clone();
    let b = bincode::serialize(&(&c, c.fiscal.gdp_anchor)).unwrap();
    let (mut d, a): (CompiledConfig, f64) = bincode::deserialize(&b).unwrap();
    d.fiscal.gdp_anchor = a;
    assert_eq!(format!("{c:?}"), format!("{d:?}"));
}
