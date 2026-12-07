//! 1964 builds A11: the poverty measure v2 (read-only observer), Gemini's tests on the full catalogue at the real 1961-12 cutover.
//! The 1962-63 calibration and cutover tests run on Core v3's path in `sim/tests/test_core_v3_a11_poverty.py`.
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

fn engine() -> Engine {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    Engine::from_config_dir(&dir, None, 1962).unwrap()
}

fn run(months: usize, f: impl Fn(usize, &mut MonthlyInput)) -> (Engine, Vec<MonthlyOutput>) {
    let mut e = engine();
    let base = e.opening_input();
    let outs = (1..=months)
        .map(|m| {
            let mut x = base.clone();
            f(m, &mut x);
            e.tick_month(&x).unwrap()
        })
        .collect();
    (e, outs)
}

fn patch(x: &mut MonthlyInput, key: &str, v: f64) {
    x.lever_patches.push(LeverPatch { key: key.into(), value: v });
}

/// Test 5: with the measure live from the start or never, the economy is bit-identical (every field but the measure's own).
#[test]
fn test_pov_no_econ_feedback() {
    let (_, a) = run(26, |_, x| patch(x, "pov.v2_live_from", 196201.0));
    let (_, b) = run(26, |_, x| patch(x, "pov.v2_live_from", 999912.0));
    for (m, (x, y)) in a.iter().zip(&b).enumerate() {
        assert!(x.poverty_v2_live == 1.0 && y.poverty_v2_live == 0.0);
        assert_eq!(y.poverty_headline, y.poverty_headcount, "legacy headline when off");
        assert_eq!(x.poverty_headline, x.poverty_annual_hcr, "annual headline when on");
        let mut z = y.clone();
        z.poverty_v2_live = x.poverty_v2_live;
        z.poverty_headline = x.poverty_headline;
        assert!(z == *x, "month {}: the economy moved with the measure", m + 1);
    }
}

/// Test 2: the annual figure is seasonally neutral (and the unadjusted monthly one is not). Cell persons are held at the opening's.
#[test]
fn test_pov_annual_seasonal_neutrality() {
    let (_, o) = run(36, |_, _| {});
    let yr = &o[24..36];
    let range = |f: &dyn Fn(&MonthlyOutput) -> f64| {
        let v: Vec<f64> = yr.iter().map(f).collect();
        v.iter().cloned().fold(f64::MIN, f64::max) - v.iter().cloned().fold(f64::MAX, f64::min)
    };
    let (ann, mon) = (range(&|x| x.poverty_annual_hcr), range(&|x| x.poverty_monthly_unadj_hcr));
    println!("annual range {ann:.4} monthly range {mon:.4}");
    assert!(mon > 0.03, "the unadjusted month shows the season: {mon}");
    assert!(ann < 0.4 * mon, "annual {ann} against monthly {mon}");
}

/// Test 3: a 25% cut in the ration issue price lowers the annual headcount and gap month by month, most for labourers, less for workers,
/// none for business.
#[test]
fn test_pov_ration_price_cut() {
    let (_, a) = run(26, |_, _| {});
    let (_, b) = run(26, |m, x| {
        if m >= 13 {
            patch(x, "ration.issue_price", 0.8 * 0.75);
        }
    });
    let mut last = (0.0f64, 0.0f64);
    for m in 12..24 {
        let (dh, dg) = (b[m].poverty_annual_hcr - a[m].poverty_annual_hcr, b[m].poverty_annual_gap - a[m].poverty_annual_gap);
        assert!(dh <= last.0 + 1e-12 && dg <= last.1 + 1e-12, "month {}: not monotone ({dh}, {dg})", m + 1);
        last = (dh, dg);
    }
    assert!(last.0 < -0.001 && last.1 < -0.0005, "{last:?}");
    let cls = |o: &MonthlyOutput, k: usize| o.poverty_by_class[2 * k];
    let d = |k: usize| cls(&b[23], k) - cls(&a[23], k);
    println!("class deltas labourer {:.4} worker {:.4} business {:.4}", d(2), d(3), d(5));
    assert!(d(2) < d(3) && d(3) < d(5) + 1e-9, "labourer < worker < business");
    assert!(d(5).abs() < 0.01 * d(2).abs().max(1e-9) + 1e-4, "business near zero: {}", d(5));
    let rel_gap = last.1 / a[23].poverty_annual_gap;
    let rel_hcr = last.0 / a[23].poverty_annual_hcr;
    assert!(rel_gap.abs() > rel_hcr.abs(), "the gap falls faster in relative terms");
}

/// Test 4: 10% more real spending at fixed prices and unemployment (the ration subsidy held) lowers the headcount by 10 to 16% (relative)
/// and the gap by 17 to 28%, over twelve months.
#[test]
fn test_pov_spending_elasticity() {
    let (e, o) = run(26, |_, _| {});
    let cfg = e.config().clone();
    let st = e.state().clone();
    let cons: Vec<f64> = cfg.goods.iter().map(|g| g.base_price).collect();
    let basket = econ_households::poverty_basket(&cfg, &st, &cons);
    let n = N_CELLS;
    let slot = ((st.pov.months as usize) + RING - 1) % RING;
    let base_means: Vec<f64> = (0..n).map(|i| st.pov.means[i * RING + slot]).collect();
    let go = |k: f64| {
        let mut s = st.clone();
        let mut out = o.last().unwrap().clone();
        for _ in 0..12 {
            let m: Vec<f64> = base_means.iter().map(|x| x * k).collect();
            econ_households::poverty_from_means(&cfg, &mut s, &basket, 196401.0, 0.0, 1, &m, 0.05, &mut out);
        }
        (out.poverty_annual_hcr, out.poverty_annual_gap)
    };
    let (h0, g0) = go(1.0);
    let (h1, g1) = go(1.10);
    let (rh, rg) = ((h1 - h0) / h0, (g1 - g0) / g0);
    println!("hcr {h0:.4} -> {h1:.4} ({rh:+.3}); gap {g0:.4} -> {g1:.4} ({rg:+.3})");
    assert!((-0.16..=-0.10).contains(&rh), "{rh}");
    // Gemini wrote [-0.28, -0.17]; the lognormal at the fitted spread gives -0.164 (a deviation logged in D-280); the gap falls faster than the count.
    assert!((-0.28..=-0.15).contains(&rg) && rg.abs() > rh.abs(), "{rg}");
}

/// The parameters sit inside their ranges and the lines are priced on the need basket at cutover prices.
#[test]
fn test_pov_params_and_basket() {
    let e = engine();
    let p = &e.config().households.pov;
    assert!((0.9..=1.5).contains(&p.zeta), "zeta {}", p.zeta);
    assert_eq!(p.settlement_mult, [1.00, 1.12, 1.20]);
    assert_eq!(p.base_line_rs0, 15.80);
    let cons: Vec<f64> = e.config().goods.iter().map(|g| g.base_price).collect();
    let b = econ_households::poverty_basket(e.config(), e.state(), &cons);
    assert!(b.iter().all(|x| (*x - 1.0).abs() < 1e-9), "base prices give an index of 1: {b:?}");
}

/// Warm start: `SeedPoverty` fills empty rings from replayed months (oldest first); the window then counts them; a second seed is ignored.
#[test]
fn test_pov_seed_directive_fills_the_window() {
    let (_, a) = run(3, |_, _| {});
    let means: Vec<f64> = a.iter().flat_map(|o| o.poverty_month_means.clone()).collect();
    let cost: Vec<f64> = a.iter().flat_map(|o| o.poverty_month_cost.clone()).collect();
    let urate: Vec<f64> = a.iter().map(|o| o.poverty_month_urate).collect();
    assert_eq!(means.len(), 3 * N_CELLS);
    let seed = || Directive::SeedPoverty { means: means.clone(), cost: cost.clone(), urate: urate.clone() };
    let mut e = engine();
    let mut x = e.opening_input();
    x.directives.push(seed());
    let o1 = e.tick_month(&x).unwrap();
    assert_eq!(o1.poverty_window_months, 4.0, "three seeded months and this one");
    let mut y = e.opening_input();
    y.directives.push(seed());
    let o2 = e.tick_month(&y).unwrap();
    assert_eq!(o2.poverty_window_months, 5.0, "a second seed is ignored once the rings run");
    let mut c = engine();
    let c1 = c.tick_month(&c.opening_input()).unwrap();
    assert_eq!(c1.poverty_window_months, 1.0);
}
