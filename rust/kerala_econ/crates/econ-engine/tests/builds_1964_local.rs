//! The 1964 builds, A1 (D-273): local-body finance as a sub-treasury inside the Government's deposits.
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

fn engine() -> Engine {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    Engine::from_config_dir(&dir, None, 1962).unwrap()
}

fn run(months: usize, p: &[(&str, f64)]) -> (Vec<MonthlyOutput>, Engine) {
    let mut e = engine();
    let mut patches: Vec<LeverPatch> = p.iter().map(|(k, v)| LeverPatch { key: k.to_string(), value: *v }).collect();
    patches.sort_by(|a, b| a.key.cmp(&b.key));
    let mut out = Vec::new();
    for _ in 0..months {
        let mut x = e.opening_input();
        x.lever_patches = patches.clone();
        out.push(e.tick_month(&x).unwrap());
    }
    (out, e)
}

#[test]
fn a1_off_is_the_old_engine() {
    let (a, _) = run(6, &[]);
    let (b, _) = run(6, &[("lb.on", 0.0)]);
    assert_eq!(a.iter().map(|x| x.real_gdp).collect::<Vec<_>>(), b.iter().map(|x| x.real_gdp).collect::<Vec<_>>());
    assert!(a.iter().all(|x| x.local_bodies.is_empty()));
}

#[test]
fn a1_accounts_balance_inside_the_ledger_and_cash_never_goes_negative() {
    let (o, e) = run(24, &[("lb.on", 1.0), ("lb.loan_lakh_pa", 240.0)]);
    let l = &e.state().cluster.local;
    assert_eq!(l.buckets.len(), 2 * N_DIV);
    assert!(l.buckets.iter().all(|b| b.cash >= -1e-12 && b.debt >= 0.0));
    // The sub-treasury identity: cash changes by own revenue + grants + loans - debt service - spending, month by month.
    let live: Vec<&MonthlyOutput> = o.iter().filter(|x| !x.local_bodies.is_empty()).collect();
    assert!(live.len() >= 20);
    for w in live.windows(2) {
        let (a, b) = (&w[0].local_bodies, &w[1].local_bodies);
        let (own, grants, loans, ds, spend) = (b[0], b[1], b[2], b[3], b[4]);
        let dcash = b[6] - a[6];
        assert!((dcash - (own + grants + loans - ds - spend)).abs() < 1e-6 * (1.0 + own), "cash identity {dcash} vs {}", own + grants + loans - ds - spend);
    }
    let last = o.last().unwrap();
    println!("local bodies month 24: own {:.1} grants {:.1} loans {:.1} ds {:.1} spend {:.1} carved {:.1} cash {:.1} debt {:.1}", last.local_bodies[0], last.local_bodies[1], last.local_bodies[2], last.local_bodies[3], last.local_bodies[4], last.local_bodies[5], last.local_bodies[6], last.local_bodies[7]);
    assert!(last.local_bodies[4] > 0.0 && last.local_bodies[7] > 0.0, "spending and the Treasury loan stock");
}

#[test]
fn a1_a_grant_cut_reaches_local_spending() {
    let (base, _) = run(24, &[("lb.on", 1.0)]);
    let (cut, _) = run(24, &[("lb.on", 1.0), ("lb.purp_mult", 0.25)]);
    let s = |o: &Vec<MonthlyOutput>| o[18..].iter().map(|x| x.local_bodies[4]).sum::<f64>();
    println!("local spending months 19-24: base {:.0}, grants cut {:.0}", s(&base), s(&cut));
    assert!(s(&cut) < 0.9 * s(&base));
}
