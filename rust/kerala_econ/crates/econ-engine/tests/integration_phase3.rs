mod common;
use common::*;
use econ_config::{ConfigCompiler, ConfigSources};
use econ_engine::Engine;
use econ_types::*;

fn gid(e: &Engine, name: &str) -> usize {
    e.config().good_id(name).unwrap()
}
fn rid(e: &Engine, name: &str) -> usize {
    e.config().recipe_id(name).unwrap()
}
fn sum(outs: &[MonthlyOutput], f: impl Fn(&MonthlyOutput) -> f64) -> f64 {
    outs.iter().map(f).sum()
}
fn clean(outs: &[MonthlyOutput]) {
    assert!(outs.iter().all(|o| o.ledger_max_row_err <= 1e-9 && o.hh_reconciliation_err <= 1e-9));
}
/// A warmed-up engine and a patched copy of the baseline input.
fn warmed(overlay: Option<&str>, months: usize) -> (Engine, MonthlyInput) {
    let mut e = engine(overlay);
    let input = baseline(&e);
    run(&mut e, months, &input);
    (e, input)
}
fn with(input: &MonthlyInput, patches: &[(&str, f64)]) -> MonthlyInput {
    let mut x = input.clone();
    for (k, v) in patches {
        patch(&mut x, k, *v);
    }
    x
}

#[test]
fn test_export_diversion_squeezes_local_industry() {
    let (e, input) = warmed(None, 24);
    let (rubber, mfg) = (gid(&e, "raw_rubber"), rid(&e, "rubber_manufacturing"));
    let go = |patches: &[(&str, f64)]| {
        let mut x = e.clone();
        let o = run(&mut x, 12, &with(&input, patches));
        clean(&o);
        (
            sum(&o, |m| m.good_exports[rubber]),
            sum(&o, |m| m.recipe_output[mfg]),
            sum(&o, |m| m.good_prices[rubber]),
        )
    };
    let boom = ("world.price_shock.raw_rubber", 2.0);
    let base = go(&[]);
    let shock = go(&[boom]);
    assert!(shock.0 >= 1.5 * base.0, "exports {} -> {}", base.0, shock.0);
    assert!(shock.1 < 0.97 * base.1, "rubber goods {} -> {}", base.1, shock.1);
    assert!(shock.2 > base.2, "domestic price {} -> {}", base.2, shock.2);
    for control in [("trade.dom_reserve_min.raw_rubber", 0.70), ("trade.export_duty.raw_rubber", 0.40)] {
        let held = go(&[boom, control]);
        assert!(held.0 < shock.0, "{}: exports {} -> {}", control.0, shock.0, held.0);
        assert!(held.1 > shock.1, "{}: rubber goods {} -> {}", control.0, shock.1, held.1);
    }
}

const PRICE_MAKER: &str = r#"
[[commodity_world]]
id = "raw_rubber"
kerala_share0 = 0.70
rival_lag_months = 12
rival_lam_annual = 0.60
slide_enabled = false

[[good]]
id = "raw_rubber"
cet_share0 = 0.80
"#;

#[test]
fn test_kerala_price_maker_and_rival_lag() {
    let (mut e, input) = warmed(Some(PRICE_MAKER), 3);
    let g = gid(&e, "raw_rubber");
    let mut base = e.clone();
    let cut = run(&mut e, 60, &with(&input, &[("trade.export_quota.raw_rubber", 0.40)]));
    let free = run(&mut base, 60, &input);
    clean(&cut);
    // Relative to the same months without the quota.
    let rel: Vec<f64> = cut.iter().zip(&free).map(|(a, b)| a.world_price[g] / b.world_price[g]).collect();
    let peak = rel[..12].iter().cloned().fold(0.0, f64::max);
    assert!(rel[1] > 1.05, "no immediate spike: {:?}", &rel[..4]);
    let late = rel[48..].iter().sum::<f64>() / 12.0;
    assert!(late < 1.0 + 0.8 * (peak - 1.0), "rivals never softened the price: peak {peak}, late {late}");
}

#[test]
fn test_sliding_duty_and_stabilisation_fund() {
    let (mut e, input) = warmed(None, 3);
    let g = gid(&e, "raw_rubber");
    let reserve_share = 0.30;
    let boom = run(&mut e, 6, &with(&input, &[("world.price_shock.raw_rubber", 1.5)]));
    let built = boom.last().unwrap().stab_fund[g];
    assert!(built > 0.0);
    assert!(boom[0].slide_rate[g] > 0.0);
    let slump = run(&mut e, 6, &with(&input, &[("world.price_shock.raw_rubber", 0.7)]));
    assert_eq!(slump[0].stab_subsidy_paid, 0.0);
    assert_eq!(slump[1].stab_subsidy_paid, 0.0);
    let paid = sum(&slump, |m| m.stab_subsidy_paid);
    assert!(paid > 0.0, "no grower subsidy");
    // Every rupee: the fund is exactly its share of sliding duty less what it paid out.
    let all: Vec<MonthlyOutput> = boom.into_iter().chain(slump).collect();
    clean(&all);
    let into = reserve_share * sum(&all, |m| m.slide_duty_revenue);
    let out = sum(&all, |m| m.stab_subsidy_paid);
    let left = all.last().unwrap().stab_fund[g];
    assert!((into - out - left).abs() < 1e-9 && left >= -1e-12, "in {into}, out {out}, left {left}");
}

const RICE_DEFICIT: &str = r#"
[[recipe]]
id = "paddy_farming"
init_capacity = 600.0

[[good]]
id = "rice"
# A short stock target, so that a deficit does not hold the price at its monthly limit with or without the quota.
inv_target_months = 0.3
"#;

#[test]
fn test_india_food_zone_quota_and_port_congestion() {
    let (mut e, input) = warmed(Some(RICE_DEFICIT), 18);
    let rice = gid(&e, "rice");
    let mut cut = e.clone();
    let normal = run(&mut e, 12, &input);
    let from_india = {
        // India's normal sales of rice: its supply weight in the rice imports of the last month.
        let c = &e.config().world.commodities[e.config().world.of_good[rice].unwrap()];
        c.supply_w[0] * normal.last().unwrap().good_imports[rice]
    };
    assert!(from_india > 0.0, "the deficit configuration imports no rice");
    let zone = run(&mut cut, 12, &with(&input, &[("trade.india_rice_quota", 0.2 * from_india)]));
    clean(&zone);
    let mean = |o: &[MonthlyOutput], f: &dyn Fn(&MonthlyOutput) -> f64| o.iter().map(f).sum::<f64>() / o.len() as f64;
    for (what, f) in [
        ("rice price", &(|m: &MonthlyOutput| m.good_prices[rice]) as &dyn Fn(&MonthlyOutput) -> f64),
        ("poverty", &|m: &MonthlyOutput| m.poverty_headcount),
    ] {
        let (a, b) = (mean(&normal, f), mean(&zone, f));
        assert!(b > a, "{what}: {a} -> {b}");
    }

    // Port: trade uses it, and a smaller port throttles the sea lanes more than the land corridor.
    let (mut full, input) = warmed(None, 12);
    let ops = rid(&full, "cochin_port_ops");
    let o = full.tick_month(&input).unwrap();
    let util = o.recipe_output[ops] / full.state().rec_capacity[ops];
    assert!(o.port_trade_demand > 0.0 && util > 0.25, "port utilisation {util}");
    let small = "[[recipe]]\nid = \"cochin_port_ops\"\ninit_capacity = 36.0\n";
    let (mut tight, _) = warmed(Some(small), 12);
    let t = tight.tick_month(&input).unwrap();
    assert!(t.port_ratio < 1.0, "no congestion: ratio {}", t.port_ratio);
    let sea = |m: &MonthlyOutput| m.region_exports[1..].iter().sum::<f64>() + m.region_imports[1..].iter().sum::<f64>();
    let land = |m: &MonthlyOutput| m.region_exports[0] + m.region_imports[0];
    let (sea_kept, land_kept) = (sea(&t) / sea(&o), land(&t) / land(&o));
    assert!(sea_kept < 0.9 && land_kept > sea_kept + 0.05, "sea kept {sea_kept}, land kept {land_kept}");
}

#[test]
fn test_fx_cover_rule_and_devaluation_pass_through() {
    let (e, input) = warmed(Some("[opening]\nfx_reserves = 4500.0\n"), 3);
    let drain: Vec<(String, f64)> = e
        .config()
        .goods
        .iter()
        .filter(|g| g.exportable)
        .map(|g| (format!("trade.export_quota.{}", g.id), 0.0))
        .chain([("world.price_shock.rice".into(), 4.0)])
        .collect();
    let mut x = input.clone();
    x.cell_remittances = Vec::new(); // remittances are the other source of foreign exchange
    x.sector_lost_days[0] = 0.6; // and the paddy crop fails
    for (k, v) in &drain {
        patch(&mut x, k, *v);
    }
    let mut d = e.clone();
    let mut seen = None;
    for _ in 0..36 {
        let o = d.tick_month(&x).unwrap();
        let l = o.fx_licence;
        // Luxury is cut first, then consumer, capital and intermediate goods; food holds.
        assert!(l[4] <= l[3] + 1e-12 && l[3] <= l[2] + 1e-12 && l[2] <= l[1] + 1e-12, "{l:?}");
        if o.reserve_cover_months < 2.5 {
            seen = Some(o);
            break;
        }
    }
    let o = seen.expect("reserve cover never fell below 2.5 months");
    assert!(o.halt_flags.fx_cover_crisis);
    assert!(o.fx_licence[0] == 1.0 && o.fx_licence[4] < 1.0 && o.fx_licence[3] < 1.0);

    // A 35% devaluation, against the same months at the old peg.
    let (e, input) = warmed(None, 6);
    let mut dev = e.clone();
    let mut peg = e.clone();
    let a = run(&mut peg, 12, &input);
    let b = run(&mut dev, 12, &with(&input, &[("fx.peg_rate", 1.35)]));
    clean(&b);
    let unit_cost = |o: &[MonthlyOutput]| sum(o, |m| m.import_value) / sum(o, |m| m.good_imports.iter().sum());
    assert!(unit_cost(&b) > 1.2 * unit_cost(&a), "landed price {} -> {}", unit_cost(&a), unit_cost(&b));
    let balance = |o: &[MonthlyOutput]| sum(o, |m| m.export_value - m.import_value);
    assert!(balance(&b) > balance(&a), "trade balance {} -> {}", balance(&a), balance(&b));
    let volume = |o: &[MonthlyOutput]| sum(o, |m| m.good_exports.iter().sum());
    assert!(volume(&b) > volume(&a), "export volume {} -> {}", volume(&a), volume(&b));
}

#[test]
fn test_phase3_60_month_sfc_and_spoilage() {
    let mut e = engine(None);
    let input = baseline(&e);
    let rice = gid(&e, "rice");
    let mut stock = Vec::new();
    for _ in 0..60 {
        let o = e.tick_month(&input).unwrap();
        assert!(o.ledger_max_row_err <= 1e-9 && o.hh_reconciliation_err <= 1e-9);
        let finite = [o.nominal_gdp, o.real_gdp, o.cpi, o.mean_sol, o.fx_rate, o.import_value, o.export_value]
            .into_iter()
            .chain(o.good_prices.iter().copied())
            .chain(o.world_price.iter().copied())
            .all(f64::is_finite);
        assert!(finite, "non-finite value in month {}", o.month_idx);
        stock.push(e.state().good_inventory[rice]);
    }
    let peak = stock.iter().cloned().fold(0.0, f64::max);
    assert!(peak < 6000.0, "rice stock peaked at {peak}");
    assert!(stock[59] <= 1.15 * stock[47], "rice still piling up: {} -> {}", stock[47], stock[59]);
}

#[test]
fn price_history_file_drives_the_reference_price() {
    let src = ConfigSources::read(&config_dir()).unwrap();
    let mut cfg = ConfigCompiler::compile(&src, None).unwrap();
    // Test fixture, not a real series.
    cfg.world.attach_history("year,textiles\n1961,1.0\n1963,2.0\n").unwrap();
    assert!((cfg.world.history_at("textiles", 1962, 1).unwrap() - 1.5).abs() < 1e-12);
    assert!(cfg.world.attach_history("year,textiles\n1961,-1\n").is_err());
    cfg.world.attach_history("year,textiles\n1961,1.0\n1963,2.0\n").unwrap();
    let mut with_file = Engine::new(cfg, 1962).unwrap();
    let mut without = engine(None);
    let input = baseline(&without);
    let g = gid(&without, "textiles");
    let a = with_file.tick_month(&input).unwrap().world_price[g];
    let b = without.tick_month(&input).unwrap().world_price[g];
    assert!(a > 1.4 * b, "{a} {b}");
}

#[test]
fn keyed_shocks_are_off_by_default_and_deterministic_when_on() {
    let on = "[engine]\nshocks_on = true\n";
    let prices = |overlay: Option<&str>| {
        let mut e = engine(overlay);
        let input = baseline(&e);
        run(&mut e, 12, &input).pop().unwrap().world_price
    };
    assert_eq!(prices(Some(on)), prices(Some(on)));
    assert_ne!(prices(Some(on)), prices(None));
    let mut e = engine(None);
    let input = baseline(&e);
    run(&mut e, 3, &input);
    assert!(e.state().world.shock.iter().all(|&z| z == 0.0));
}
