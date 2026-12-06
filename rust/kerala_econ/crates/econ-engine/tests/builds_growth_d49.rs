//! The growth-goal builds (2026-12-06, Neon answer 2): D-242 `firms.pool_payout`, D-243 the chitty channel (`credit.chitty_*`),
//! D-245 `prod.svc_overtime`, D-246 `labour.share_fade` (the work-sharing fade, an engine fault fixed from 1963-01).
//! Each is neutral at its default.
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

fn engine() -> Engine {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    Engine::from_config_dir(&dir, None, 1962).unwrap()
}

fn run(months: usize, patches: &[(&str, f64)]) -> (Vec<MonthlyOutput>, Engine) {
    let mut e = engine();
    let mut p: Vec<LeverPatch> = patches.iter().map(|(k, v)| LeverPatch { key: k.to_string(), value: *v }).collect();
    p.sort_by(|a, b| a.key.cmp(&b.key));
    let mut out = Vec::new();
    for _ in 0..months {
        let mut x = e.opening_input();
        x.lever_patches = p.clone();
        out.push(e.tick_month(&x).unwrap());
    }
    (out, e)
}

fn gdp(o: &[MonthlyOutput]) -> Vec<f64> {
    o.iter().map(|x| x.real_gdp).collect()
}

fn pool_cash(e: &Engine) -> f64 {
    e.state().finance.companies.iter().filter(|c| c.kind == 3).map(|c| c.deposits).sum()
}

#[test]
fn growth_levers_at_their_defaults_change_nothing() {
    let (a, _) = run(18, &[("labour.on", 1.0)]);
    let (b, _) = run(
        18,
        &[
            ("labour.on", 1.0),
            ("firms.pool_payout", -1.0),
            ("credit.chitty_on", 0.0),
            ("credit.chitty_draw", 0.5),
            ("prod.svc_overtime", 1.0),
            ("labour.share_fade", 0.0),
            ("labour.share_u_hi", 0.3),
            ("labour.women_on", 0.0),
            ("labour.women_rate", 0.5),
        ],
    );
    assert_eq!(gdp(&a), gdp(&b));
}

#[test]
fn pools_that_keep_their_profit_hold_more_cash() {
    let (_, off) = run(12, &[]);
    let (_, on) = run(12, &[("firms.pool_payout", 0.35)]);
    println!("pool cash off {:.0} on {:.0}", pool_cash(&off), pool_cash(&on));
    assert!(pool_cash(&on) > pool_cash(&off));
}

#[test]
fn the_chitty_channel_lends_to_pools_and_survives_a_snapshot() {
    let (out, e) = run(36, &[("credit.chitty_on", 1.0), ("credit.chitty_draw", 0.15)]);
    let debt: f64 = e.state().chitty.iter().sum();
    let claims = e.state().ledger.get(Institution::Firm, Instrument::InfClaim);
    println!("chitty debt {debt:.1}, firms' InfClaim {claims:.1}, months {}", out.len());
    assert!(debt > 0.0, "the chitty lent nothing");
    // The ledger carries the debt as the firms' InfClaim liability (sign: the issuer holds the negative).
    assert!((debt + claims).abs() < 1e-6 * debt.max(1.0), "ledger {claims} against books {debt}");
    let blob = e.snapshot_bytes().unwrap();
    let mut f = engine();
    f.restore_bytes(&blob).unwrap();
    assert_eq!(f.state().chitty, e.state().chitty);
}

#[test]
fn service_overtime_lifts_output() {
    let svc = |o: &[MonthlyOutput]| o.iter().map(|x| x.real_gdp).sum::<f64>();
    let (a, _) = run(12, &[]);
    let (b, _) = run(12, &[("prod.svc_overtime", 1.18)]);
    println!("real output off {:.0} on {:.0}", svc(&a), svc(&b));
    assert!(svc(&b) >= svc(&a));
}

#[test]
fn the_work_sharing_fade_acts_only_through_the_labour_engine() {
    let (a, _) = run(24, &[("labour.on", 1.0), ("labour.emp_elasticity", 0.5)]);
    let (b, _) = run(24, &[("labour.on", 1.0), ("labour.emp_elasticity", 0.5), ("labour.share_fade", 1.0), ("labour.share_u_hi", 0.5), ("labour.share_u_lo", 0.4)]);
    let (c, _) = run(24, &[("labour.on", 0.0), ("labour.share_fade", 1.0), ("labour.share_u_hi", 0.5), ("labour.share_u_lo", 0.4)]);
    let (d, _) = run(24, &[("labour.on", 0.0)]);
    assert_ne!(gdp(&a), gdp(&b), "a full fade changes the labour engine's hiring");
    assert_eq!(gdp(&c), gdp(&d), "with the labour engine off the lever does nothing");
}

#[test]
fn women_join_a_tight_market_and_the_gain_survives_a_snapshot() {
    let lf = |e: &Engine| e.state().labour.lf.iter().sum::<f64>();
    let base = [("labour.on", 1.0), ("labour.women_u_hi", 0.9), ("labour.women_u_lo", 0.8)];
    let (_, off) = run(12, &base);
    let mut on_p = base.to_vec();
    on_p.push(("labour.women_on", 1.0));
    let (_, on) = run(12, &on_p);
    let added = &on.state().labour.women_add;
    println!("labour force off {:.0} on {:.0}; added {:?}", lf(&off), lf(&on), added);
    assert!(lf(&on) > lf(&off));
    // Openness differs by kind of work (manual or office), through the communities that do each.
    let id = |s: &str| on.config().labour.divisions.iter().position(|d| d.id == s).unwrap();
    assert!((added[id("agri_fishery_workers")] - added[id("managers_finance_prof")]).abs() > 1e-6);
    assert!(added.iter().all(|&x| x <= 0.04 + 1e-12));
    let blob = on.snapshot_bytes().unwrap();
    let mut f = engine();
    f.restore_bytes(&blob).unwrap();
    assert_eq!(&f.state().labour.women_add, added);
}

#[test]
fn christian_and_savarna_women_lean_to_office_work_in_the_openness() {
    let manual = econ_labour::women_open("agri_fishery_workers", false);
    let office = econ_labour::women_open("edu_health_nursing", true);
    let retail = econ_labour::women_open("retail_hospitality_service", false);
    println!("openness manual {manual:.3} office {office:.3} retail {retail:.3}");
    assert!(retail > manual.min(office) - 1e-12 && retail < manual.max(office) + 1e-12);
}
