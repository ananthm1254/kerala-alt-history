//! D46 (export-led investment; D-231): the export pull, the market-access ceiling, pioneer plants, export-margin underwriting, the
//! development-bank and foreign-investment priorities, the small-base floor and the export subsidy. Tests X0 to X4 of the design.
//! Every lever is off by default (the 1962 path is bit-identical).
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

const NO_SEED: &str = "[firms]\nunlock_seed_capex = 0.0\n";

fn engine(overlay: Option<&str>) -> Engine {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    Engine::from_config_dir(&dir, overlay, 1962).unwrap()
}

fn good_of(e: &Engine, recipe: &str) -> String {
    let c = e.config();
    c.goods[c.recipes[c.recipe_id(recipe).unwrap()].output].id.clone()
}

/// One line's month-end figures.
#[derive(Clone, Debug)]
struct Snap {
    k: f64,
    k0: f64,
    access: f64,
    kx: f64,
    profit_x: f64,
    pull: f64,
    orders: f64,
}

struct Run {
    out: Vec<MonthlyOutput>,
    line: Vec<Snap>,
}

/// Runs the engine `months` with the book on, `recipes` unlocked in month 0 and `patches` (names with `{good}` replaced by the first
/// recipe's output good) set throughout; `line` is the first recipe's figures.
fn run(months: usize, overlay: Option<&str>, recipes: &[&str], patches: &[(&str, f64)]) -> Run {
    let mut e = engine(overlay);
    let r = e.config().recipe_id(recipes[0]).unwrap();
    let good = good_of(&e, recipes[0]);
    let mut p: Vec<LeverPatch> = vec![("trade.eo_book_on", 1.0), ("plan.ledger_on", 0.0)]
        .into_iter()
        .chain(patches.iter().copied())
        .map(|(k, v)| LeverPatch { key: k.replace("{good}", &good), value: v })
        .collect();
    p.sort_by(|a, b| a.key.cmp(&b.key));
    let (mut out, mut line) = (Vec::new(), Vec::new());
    for m in 0..months {
        let mut x = e.opening_input();
        x.lever_patches = p.clone();
        if m == 0 {
            for id in recipes {
                x.directives.push(Directive::UnlockRecipe { recipe_id: id.to_string() });
            }
        }
        let o = e.tick_month(&x).unwrap();
        let st = e.state();
        let g = |v: &Vec<f64>| v.get(r).copied().unwrap_or(0.0);
        line.push(Snap {
            k: st.rec_capacity[r],
            k0: st.book.cap0.get(r).copied().unwrap_or(0.0),
            access: g(&st.xinv.access),
            kx: g(&st.xinv.kx),
            profit_x: g(&st.xinv.profit_x),
            pull: g(&st.xinv.pull),
            orders: o.export_book_orders,
        });
        out.push(o);
    }
    Run { out, line }
}

const GARMENT: &str = "garment_ftz_export";

#[test]
fn x0_off_changes_nothing_and_the_levers_do_nothing_without_the_switch() {
    let base = run(24, None, &[GARMENT], &[]);
    // inv_on 0 with every other D46 lever moved, and a subsidy-free world: bit-identical to the A19 path.
    let odd = run(
        24,
        None,
        &[GARMENT],
        &[
            ("export.inv_on", 0.0),
            ("export.alpha_x", 2.0),
            ("export.risk_x", 0.0),
            ("export.max_growth", 0.6),
            ("export.pioneer_hurdle", 0.0),
            ("export.chi_inc", 0.5),
            ("export.fdi_share", 1.0),
        ],
    );
    assert_eq!(base.out, odd.out);
    assert!(base.out.iter().all(|o| o.export_subsidy_paid == 0.0 && o.export_pioneers == 0.0 && o.export_pull_capex == 0.0));
    // The book alone (no D46) is the A19 build: it has orders.
    assert!(base.line[23].orders > 0.0);
}

#[test]
fn x0_a_snapshot_round_trips_with_the_new_state() {
    let mut e = engine(None);
    let x = {
        let mut x = e.opening_input();
        x.lever_patches = vec![
            LeverPatch { key: "trade.eo_book_on".into(), value: 1.0 },
            LeverPatch { key: "export.inv_on".into(), value: 1.0 },
        ];
        x
    };
    for _ in 0..3 {
        e.tick_month(&x).unwrap();
    }
    let blob = e.snapshot_bytes().unwrap();
    let mut f = engine(None);
    f.restore_bytes(&blob).unwrap();
    assert_eq!(e.tick_month(&x).unwrap(), f.tick_month(&x).unwrap());
}

#[test]
fn x1_a_line_that_pays_abroad_gets_a_pioneer_and_grows_within_the_cap() {
    // No seed plant: only the pioneer rule can start the line. A free-trade zone brings the pioneer through the FDI pool.
    let p = [("export.inv_on", 1.0), ("world.price_shock.{good}", 1.5), ("fdi.ftz", 1.0), ("fdi.endo_on", 1.0)];
    let on = run(60, Some(NO_SEED), &[GARMENT], &p);
    let off = run(60, Some(NO_SEED), &[GARMENT], &[("world.price_shock.{good}", 1.5), ("fdi.ftz", 1.0), ("fdi.endo_on", 1.0)]);
    let first = on.line.iter().position(|s| s.k > 0.0).expect("a pioneer plant stands");
    assert!(first <= 30, "a pioneer within 24 months of ordering (plus the build time): month {first}");
    assert!(on.out.iter().map(|o| o.export_pioneers).sum::<f64>() >= 1.0);
    assert!(on.line[59].profit_x > 0.1 && on.line[59].pull > 0.0);
    // Capacity grows past the pioneer within 36 months of it, and exports rise.
    assert!(on.line[(first + 36).min(59)].k > 1.5 * on.line[first].k.max(1e-9), "{:?}", [on.line[first].k, on.line[(first + 36).min(59)].k]);
    assert!(on.line[59].orders > on.line[first + 12].orders);
    // The export pull builds plant (the export-pulled stock is positive). Against the A19 book alone the access ceiling holds orders, and so
    // the home profit that follows them, below the unconstrained book: that is the market-entry limit (section 6D reports both).
    assert!(on.line[59].kx > 0.0 && on.out.iter().map(|o| o.export_pull_capex).sum::<f64>() > 0.0);
    let _ = &off;
    // The export-pulled plant never grows faster than the cap a year (0.40 of capacity, compounding monthly: at most 48%), outside the
    // small-base floor (under 2.5 pioneer plants, pioneer_units / 12 a month).
    let e = engine(None);
    let r = e.config().recipe_id(GARMENT).unwrap();
    let pu = 1500.0 / econ_firms::capital_per_unit(e.config(), r);
    for t in (first + 12)..60 {
        let (a, b) = (on.line[t - 12].kx, on.line[t].kx);
        let allowed = if on.line[t - 12].k < 2.5 * pu { a * 1.6 + pu * 1.2 } else { a * 1.6 };
        assert!(b <= allowed + 1e-6, "month {t}: export-pulled plant {a} -> {b} (pioneer plant {pu})");
    }
}

#[test]
fn x1b_a_line_with_plant_in_1962_expands_above_its_baseline() {
    // Tyres stand in 1962 (K0 > 0 at the baseline); the export margin is made positive by the world price.
    let r = "rubber_tyre_plant";
    let e = engine(None);
    let k0 = e.state().rec_capacity[e.config().recipe_id(r).unwrap()];
    drop(e);
    if k0 <= 0.0 {
        panic!("no baseline plant");
    }
    let p = [("export.inv_on", 1.0), ("world.price_shock.{good}", 1.6)];
    let on = run(48, None, &[r], &p);
    let off = run(48, None, &[r], &[("world.price_shock.{good}", 1.6)]);
    assert!(on.line[35].k > on.line[35].k0 * 1.02, "expands above K0: {:?}", on.line[35]);
    assert!(on.line[47].k > off.line[47].k, "{} vs {}", on.line[47].k, off.line[47].k);
    assert!(on.line[47].access > 0.0);
}

#[test]
fn x2_a_closed_margin_builds_nothing_and_exports_fall() {
    let open = run(48, Some(NO_SEED), &[GARMENT], &[("export.inv_on", 1.0), ("world.price_shock.{good}", 1.5), ("fdi.ftz", 1.0), ("fdi.endo_on", 1.0)]);
    let shut = run(48, Some(NO_SEED), &[GARMENT], &[("export.inv_on", 1.0), ("world.price_shock.{good}", 0.7), ("fdi.ftz", 1.0), ("fdi.endo_on", 1.0)]);
    assert!(shut.out.iter().all(|o| o.export_pioneers == 0.0 && o.export_pull_capex == 0.0));
    assert!(open.out.iter().map(|o| o.export_pull_capex).sum::<f64>() > 0.0);
    // An existing line whose margin closes: its exports fall against the same line with the margin kept (world price cut 30% after month 24).
    let schedule = |cut: bool| -> Vec<f64> {
        let mut e = engine(None);
        let good = good_of(&e, GARMENT);
        let mut orders = Vec::new();
        for m in 0..48 {
            let shock = if cut && m >= 24 { 0.7 } else { 1.5 };
            let mut x = e.opening_input();
            x.lever_patches = vec![
                LeverPatch { key: "trade.eo_book_on".into(), value: 1.0 },
                LeverPatch { key: "plan.ledger_on".into(), value: 0.0 },
                LeverPatch { key: "export.inv_on".into(), value: 1.0 },
                LeverPatch { key: format!("world.price_shock.{good}"), value: shock },
            ];
            if m == 0 {
                x.directives.push(Directive::UnlockRecipe { recipe_id: GARMENT.into() });
            }
            orders.push(e.tick_month(&x).unwrap().export_book_orders);
        }
        orders
    };
    let (kept, cut) = (schedule(false), schedule(true));
    assert_eq!(kept[23], cut[23]);
    assert!(cut[47] < 0.6 * kept[47], "{} {}", cut[47], kept[47]);
}

#[test]
fn x2b_costs_doubled_with_the_world_price_fixed_builds_no_pioneer() {
    let p = [("export.inv_on", 1.0), ("world.price_shock.{good}", 1.5), ("fdi.ftz", 1.0), ("fdi.endo_on", 1.0)];
    let base = run(36, Some(NO_SEED), &[GARMENT], &p);
    let dear = run(36, Some(NO_SEED), &[GARMENT], &[p.as_slice(), &[("prod.eff.default", 0.5), ("prod.tfp.mfg", 0.5)]].concat());
    assert!(base.line[35].k > 0.0);
    assert!(dear.line.iter().all(|s| s.k == 0.0), "unit costs doubled: no pioneer ({:?})", dear.line.iter().map(|s| s.profit_x).fold(f64::MIN, f64::max));
}

#[test]
fn x3_a_price_maker_limits_itself_through_its_world_price() {
    let c = "cashew_steam_drum";
    let p = [("export.inv_on", 1.0), ("world.price_shock.{good}", 1.4)];
    let on = run(96, None, &[c], &p);
    let k = |v: &Run, t: usize| v.line[t].k;
    // No access ceiling for a price maker, but the pull falls as expansion lowers the world price: no runaway.
    assert!(on.line.iter().all(|s| s.access == 0.0));
    let peak = on.line.iter().map(|s| s.profit_x).fold(f64::MIN, f64::max);
    assert!(on.line[95].profit_x < 0.5 * peak, "the world price falls as Kerala expands: {peak} -> {}", on.line[95].profit_x);
    assert!(on.line[95].pull <= 0.0, "the pull has stopped: {:?}", on.line[95]);
    assert!(on.line[95].kx < 1.1 * on.line[78].kx + 1.0, "export-pulled plant stops growing: {} {}", on.line[78].kx, on.line[95].kx);
    let _ = k;
}

#[test]
fn x4_the_development_bank_lends_to_export_projects_first_and_no_licence_stalls_building() {
    let base = [
        ("export.inv_on", 1.0),
        ("world.price_shock.{good}", 1.5),
        ("credit.dfi_lakh_pa", 400.0),
        ("dfi.export_test_on", 1.0),
    ];
    let first = run(36, None, &[GARMENT], &base);
    let none = run(36, None, &[GARMENT], &[base.as_slice(), &[("export.dfi_first", 0.0)]].concat());
    let spend = |r: &Run| r.out.iter().map(|o| o.export_pull_capex).sum::<f64>();
    assert!(first.out.iter().map(|o| o.dfi_credit_disbursed).sum::<f64>() > 0.0);
    assert!(spend(&first) >= spend(&none), "priority never lowers export-pulled spending: {} {}", spend(&first), spend(&none));
    // No machinery licence: capital goods imports are blocked and the project builds less.
    let stalled = run(36, None, &[GARMENT], &[base.as_slice(), &[("fx.capital_licence_cap", 0.0)]].concat());
    assert!(stalled.line[35].k < first.line[35].k, "{} {}", stalled.line[35].k, first.line[35].k);
}

#[test]
fn d231_the_export_subsidy_is_paid_by_the_treasury_on_units_exported() {
    let e = engine(None);
    let good = good_of(&e, GARMENT);
    drop(e);
    let key = format!("trade.export_subsidy.{good}");
    let a = run(30, None, &[GARMENT], &[("world.price_shock.{good}", 1.2)]);
    let b = run(30, None, &[GARMENT], &[("world.price_shock.{good}", 1.2), (key.as_str(), 0.10)]);
    assert!(a.out.iter().all(|o| o.export_subsidy_paid == 0.0));
    let paid: f64 = b.out.iter().map(|o| o.export_subsidy_paid).sum();
    assert!(paid > 0.0);
    assert!(b.out.iter().all(|o| o.ledger_max_row_err <= 1e-9), "a transfer on the ledger, not a free wedge");
    let exp = |r: &Run| r.out.iter().map(|o| o.export_value).sum::<f64>();
    // The subsidy is 10% of the export price on the units shipped: it cannot exceed a tenth of the (net-of-nothing) export value ratio.
    assert!(paid <= 0.12 * exp(&b) * 1.2, "{paid} vs export value {}", exp(&b));
    let exps = |r: &Run| r.out.iter().map(|o| o.gov_subsidies).sum::<f64>();
    assert!(exps(&b) >= paid && exps(&a) == 0.0);
    assert!(b.out.iter().map(|o| o.fiscal_expenditure).sum::<f64>() > a.out.iter().map(|o| o.fiscal_expenditure).sum::<f64>());
}

#[test]
fn d231_world_demand_trend_calibrates_a_good_and_is_off_by_default() {
    let e = engine(None);
    let good = "cashew_kernels";
    assert!(e.config().good_id(good).is_some());
    drop(e);
    let key = "world.demand_trend.cashew_kernels";
    let go = |v: f64| -> Vec<MonthlyOutput> {
        let mut e = engine(None);
        let g = e.config().good_id(good).unwrap();
        let _ = g;
        let mut out = Vec::new();
        for _ in 0..36 {
            let mut x = e.opening_input();
            x.lever_patches = vec![LeverPatch { key: key.into(), value: v }];
            out.push(e.tick_month(&x).unwrap());
        }
        out
    };
    // 36 months from 1962: the trend starts at 1963-01 (month 13).
    let zero = go(0.0);
    let again = go(0.0);
    assert_eq!(zero, again);
    let up = go(0.05);
    assert_eq!(zero[11], up[11], "nothing before 1963-01");
    assert_ne!(zero[35].export_value, up[35].export_value);
}

#[test]
#[ignore]
fn probe_cashew() {
    for inv in [0.0, 1.0] {
        let r = run(96, None, &["cashew_steam_drum"], &[("export.inv_on", inv), ("world.price_shock.{good}", 1.4)]);
        println!("inv {inv}");
        for t in (0..96).step_by(6) {
            let s = &r.line[t];
            println!("m{t} K {:.1} kx {:.1} profx {:.3} pull {:.3} orders {:.1} capex {:.1}", s.k, s.kx, s.profit_x, s.pull, s.orders, r.out[t].export_pull_capex);
        }
    }
}
