//! Milestone 9A.5B: the FX priority waterfall at the hard floor (D-159), India's rupee settlement of the rice leg
//! (`india.rice_settle_share`, D-160) and the retail margin (`households.retail_margin_share`, D-161).
use std::path::PathBuf;

use econ_config::CompiledConfig;
use econ_engine::Engine;
use econ_world as world;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full")
}

fn engine(overlay: Option<&str>) -> Engine {
    Engine::from_config_dir(&dir(), overlay, 1962).unwrap()
}

fn levers(cfg: &CompiledConfig) -> Vec<f64> {
    cfg.levers.iter().map(|l| l.default).collect()
}

/// Border prices at base prices, the rate at 1.
fn quote(cfg: &CompiledConfig) -> world::Quote {
    let (ng, nw) = (cfg.goods.len(), cfg.world.regions.len());
    world::Quote {
        price: cfg.goods.iter().map(|g| g.base_price).collect(),
        factor: vec![1.0; ng],
        fx_rate: 1.0,
        export_share: vec![0.0; ng],
        export_split: vec![vec![0.0; nw]; ng],
        export_duty: vec![0.0; ng],
        slide_rate: vec![0.0; ng],
        stab_subsidy: vec![0.0; ng],
        landed: vec![vec![1.0; nw]; ng],
        landed_composite: vec![1.0; ng],
        export_net: vec![0.0; ng],
        region_fx: vec![1.0; nw],
    }
}

fn region(cfg: &CompiledConfig, id: &str) -> usize {
    cfg.world.regions.iter().position(|r| r.id == id).unwrap()
}

/// Bill of one region's import of `units`, as the floor counts it (border price plus freight).
fn bill(cfg: &CompiledConfig, g: usize, r: usize, units: f64) -> f64 {
    units * (cfg.goods[g].base_price * cfg.world.regions[r].fx_rel_base + cfg.world.regions[r].base_freight)
}

#[test]
fn test_fx_waterfall_tiers_at_floor() {
    let e = engine(None);
    let cfg = e.config().clone();
    assert!(cfg.world.fx.waterfall_on && cfg.world.fx.hard_floor_on);
    let lv = levers(&cfg);
    let q = quote(&cfg);
    let (ng, nw) = (cfg.goods.len(), cfg.world.regions.len());
    let uk = region(&cfg, "uk_europe");
    let id = |s: &str| cfg.good_id(s).unwrap();
    let (rice, fuel, cashew, steel, mach, cons) = (
        id("paddy_rice"),
        id("refined_fuels"),
        id("raw_cashew_nuts"),
        id("basic_steel"),
        id("capital_machinery"),
        id("apparel_garments"),
    );
    assert_eq!(cfg.goods[cons].fx_class, 3);
    // Fuel at twice its survival floor: half is tier 1a, half tier 2.
    let floor = world::tier1_units(&cfg, fuel, f64::INFINITY, 0.0);
    assert!(floor > 0.0 && cfg.goods[fuel].energy);
    let mut im = vec![vec![0.0; nw]; ng];
    for (g, u) in [(rice, 50.0), (fuel, 2.0 * floor), (cashew, 20.0), (steel, 40.0), (mach, 30.0), (cons, 30.0)] {
        im[g][uk] = u;
    }
    let b = |g: usize| bill(&cfg, g, uk, im[g][uk]);
    let tier1 = b(rice) + b(fuel) / 2.0 + b(cashew);
    let tier2 = b(fuel) / 2.0 + b(steel);
    // Reserves cover tier 1 and half of tier 2; no exports this month.
    let reserves = cfg.world.fx.fx_hard_floor + tier1 + 0.5 * tier2;
    let ex = vec![vec![0.0; nw]; ng];
    let zero = vec![0.0; ng];
    let mut ws = world::init(&cfg, 0.0);
    let before = im.clone();
    let cut = world::apply_fx_floor(&cfg, &mut ws, &q, &lv, &ex, &mut im, &zero, &zero, &zero, reserves);
    let kept = |g: usize| im[g][uk] / before[g][uk];
    println!(
        "WATERFALL rice {:.3} fuel {:.3} cashew {:.3} steel {:.3} machinery {:.3} consumer {:.3}",
        kept(rice), kept(fuel), kept(cashew), kept(steel), kept(mach), kept(cons)
    );
    assert!(cut);
    // Tier 1 whole: food, the fuel survival floor, the export feedstock.
    assert!(kept(rice) > 1.0 - 1e-9 && kept(cashew) > 1.0 - 1e-9);
    assert!(im[fuel][uk] >= floor * (1.0 - 1e-9));
    // Tier 2 half funded (fuel above the floor and steel alike); tiers 3 and 4 get nothing.
    assert!((kept(steel) - 0.5).abs() < 1e-6, "steel {}", kept(steel));
    assert!((im[fuel][uk] - floor * 1.5).abs() < 1e-6 * floor);
    assert!(kept(mach) < 1e-9 && kept(cons) < 1e-9);
    // The bill paid is the room: reserves end at the floor.
    let paid: f64 = (0..ng).map(|g| bill(&cfg, g, uk, im[g][uk])).sum();
    assert!((paid - (reserves - cfg.world.fx.fx_hard_floor)).abs() < 1e-6 * paid);
    // Tier bills for the payments made before trade: tier 1, 2, 3, 4.
    assert!((ws.fx_tier_bill[0] - tier1).abs() < 1e-6 * tier1 && (ws.fx_tier_bill[1] - tier2).abs() < 1e-6 * tier2);

    // Consumer goods that feed production rank as intermediates (here wholly: tier 2 funded in part, not cut to 0).
    let mut im2 = before.clone();
    let mut input = vec![0.0; ng];
    input[cons] = 1.0;
    world::apply_fx_floor(&cfg, &mut ws, &q, &lv, &ex, &mut im2, &input, &zero, &zero, reserves);
    assert!(im2[cons][uk] > 0.0 && im2[mach][uk] < 1e-9);

    // Without the waterfall: food first, every other import cut by the same share (the old D-45 rule).
    let mut flat = cfg.clone();
    flat.world.fx.waterfall_on = false;
    let mut im3 = before.clone();
    world::apply_fx_floor(&flat, &mut ws, &q, &lv, &ex, &mut im3, &zero, &zero, &zero, reserves);
    let k3 = |g: usize| im3[g][uk] / before[g][uk];
    assert!(k3(rice) > 1.0 - 1e-9);
    for g in [fuel, cashew, steel, mach, cons] {
        assert!((k3(g) - k3(steel)).abs() < 1e-9 && k3(g) < 1.0);
    }

    // Reserve headroom for payments before trade: repatriation (tier 4) waits for tiers 1-3, debt service and
    // machinery (tier 3) for tiers 1-2.
    let usable = cfg.world.fx.fx_hard_floor + 100.0;
    ws.fx_earned_last = 0.0;
    ws.fx_tier_bill = [60.0, 30.0, 20.0, 50.0];
    assert!((world::tier_headroom(&cfg, &ws, usable, 3) - 10.0).abs() < 1e-9);
    assert!(world::tier_headroom(&cfg, &ws, usable, 4).abs() < 1e-9);
    assert!((world::tier_headroom(&flat, &ws, usable, 4) - 100.0).abs() < 1e-9);
}

#[test]
fn test_india_rice_settle_share() {
    let e = engine(None);
    let cfg = e.config().clone();
    let mut lv = levers(&cfg);
    assert_eq!(lv[cfg.core.rice_settle], 1.0, "kerala_full settles India rice in rupees (V3-50)");
    let q = quote(&cfg);
    let (ng, nw) = (cfg.goods.len(), cfg.world.regions.len());
    let (india, uk) = (region(&cfg, "india"), region(&cfg, "uk_europe"));
    let rice = cfg.world.quota_good;
    let mut im = vec![vec![0.0; nw]; ng];
    im[rice][india] = 40.0;
    im[rice][uk] = 10.0;
    let settled = world::india_settled(&cfg, &q, &lv, &im);
    assert!((settled - bill(&cfg, rice, india, 40.0)).abs() < 1e-9);
    // With no convertible room at all, the settled India leg still lands; the rest-of-world leg does not.
    let (ex, zero) = (vec![vec![0.0; nw]; ng], vec![0.0; ng]);
    let mut ws = world::init(&cfg, 0.0);
    let mut cut = im.clone();
    world::apply_fx_floor(&cfg, &mut ws, &q, &lv, &ex, &mut cut, &zero, &zero, &zero, cfg.world.fx.fx_hard_floor);
    assert!((cut[rice][india] - 40.0).abs() < 1e-9 && cut[rice][uk] < 1e-9);
    lv[cfg.core.rice_settle] = 0.0;
    assert_eq!(world::india_settled(&cfg, &q, &lv, &im), 0.0);

    // In the engine: the settlement keeps reserves higher by the India rice bill, the ledger stays clean.
    let off = "[levers]\n\"india.rice_settle_share\" = { default = 0.0, changes = [] }\n";
    let mut a = engine(None);
    let mut b = engine(Some(off));
    let input = a.opening_input();
    let (mut ra, mut rb) = (0.0, 0.0);
    for _ in 0..3 {
        let oa = a.tick_month(&input).unwrap();
        let ob = b.tick_month(&input).unwrap();
        for o in [&oa, &ob] {
            assert!(o.ledger_max_row_err <= 1e-9 && o.hh_reconciliation_err <= 1e-9);
        }
        ra = oa.fx_reserves;
        rb = ob.fx_reserves;
    }
    println!("SETTLE reserves after 3 months: settled {ra:.0}, not settled {rb:.0}");
    assert!(ra > rb);
}

#[test]
fn test_retail_margin_routes_spending_to_trade() {
    let off = "[levers]\n\"households.retail_margin_share\" = { default = 0.0, changes = [] }\n";
    let mut a = engine(None);
    let mut b = engine(Some(off));
    let cfg = a.config().clone();
    assert!((levers(&cfg)[cfg.core.retail_margin] - 0.12).abs() < 1e-12);
    let retail = cfg.good_id("svc_trade_retail").unwrap();
    let input = a.opening_input();
    let oa = a.tick_month(&input).unwrap();
    let ob = b.tick_month(&input).unwrap();
    println!("RETAIL demand with margin {:.0}, without {:.0}", oa.good_demand[retail], ob.good_demand[retail]);
    assert!(oa.good_demand[retail] > ob.good_demand[retail] * 1.5);
    assert!(oa.ledger_max_row_err <= 1e-9 && oa.hh_reconciliation_err <= 1e-9);
}
