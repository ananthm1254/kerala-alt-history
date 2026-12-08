//! The 1965 builds, wave 4b: A11 (D-305) the five-slab income tax on the engine's own wages, posts and surplus; A10 (D-306) the
//! unaided schools' sector; A9 (D-307) local-body finance, the rest. Every lever is off at its default. The tick asserts the ledger's
//! stock-flow closure every month (an error otherwise), so every `unwrap` below is also a closure check.
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

fn engine() -> Engine {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    Engine::from_config_dir(&dir, None, 1962).unwrap()
}

/// `months` ticks with the levers `p` from the first month and `late` from month `from` (1-based).
fn run_from(months: usize, p: &[(&str, f64)], late: &[(&str, f64)], from: usize) -> Vec<MonthlyOutput> {
    let mut e = engine();
    let mut out = Vec::new();
    for t in 1..=months {
        let mut patches: Vec<LeverPatch> = p.iter().map(|(k, v)| LeverPatch { key: k.to_string(), value: *v }).collect();
        if t >= from {
            patches.extend(late.iter().map(|(k, v)| LeverPatch { key: k.to_string(), value: *v }));
        }
        patches.sort_by(|a, b| a.key.cmp(&b.key));
        let mut x = e.opening_input();
        x.lever_patches = patches;
        out.push(e.tick_month(&x).unwrap());
    }
    out
}

fn run(months: usize, p: &[(&str, f64)]) -> Vec<MonthlyOutput> {
    run_from(months, p, &[], 1)
}

fn gdp(o: &[MonthlyOutput]) -> Vec<f64> {
    o.iter().map(|x| x.real_gdp).collect()
}

// ------------------------------------------------------------------------------------------------------------------------------------
// A11
// ------------------------------------------------------------------------------------------------------------------------------------

#[test]
fn a11_off_is_the_old_engine() {
    let a = run(6, &[]);
    let b = run(6, &[("tax.pit.slab_on", 0.0), ("tax.pit.merge_ait", 1.0)]);
    assert_eq!(gdp(&a), gdp(&b));
    // Before the calibration month the shadow does not even run.
    assert!(a.iter().all(|x| x.pit_slab_units.is_empty() && x.pit_eta == 0.0));
}

#[test]
fn a11_switch_on_reproduces_the_legacy_yield_at_calibration() {
    // Calibrated in month 1 (1962-01); on from month 1: the first month's yield equals the legacy flat yield exactly.
    let o = run(12, &[("tax.pit.calib_ym", 196201.0), ("tax.pit.slab_on", 1.0)]);
    let m1 = &o[0];
    println!(
        "A11 1962-01: eta {:.3}, legacy {:.1}, slab {:.2}, ait {:.1}, other direct {:.1}; taxpayers {:.0} (earners {:.0}, posts {:.0}, households {:.0}); by slab {:?}; tax by slab {:?}; eff. rate by class {:?}",
        m1.pit_eta, m1.pit_legacy_yield, m1.pit_yield, m1.pit_ait, m1.pit_other_direct, m1.pit_taxpayers, m1.pit_taxpayers_by_group[0],
        m1.pit_taxpayers_by_group[1], m1.pit_taxpayers_by_group[2], m1.pit_slab_units.iter().map(|x| x.round()).collect::<Vec<_>>(),
        m1.pit_slab_tax.iter().map(|x| (x * 10.0).round() / 10.0).collect::<Vec<_>>(),
        m1.pit_eff_rate_by_class.iter().map(|x| (x * 1e4).round() / 1e4).collect::<Vec<_>>()
    );
    assert_eq!(m1.pit_on, 1.0);
    assert!((m1.rev_hh_tax - m1.pit_legacy_yield).abs() < 1e-9 * (1.0 + m1.pit_legacy_yield), "{} vs {}", m1.rev_hh_tax, m1.pit_legacy_yield);
    // Every month: the schedule's parts make the households' tax; compliance never above 1.
    for x in &o {
        assert!((x.pit_hh_tax - x.rev_hh_tax).abs() < 1e-9 * (1.0 + x.rev_hh_tax));
        assert!((x.pit_yield + x.pit_ait + x.pit_other_direct - x.pit_hh_tax).abs() < 1e-6 * (1.0 + x.pit_hh_tax));
        assert!(x.pit_eta <= 1.0 + 1e-12);
    }
}

#[test]
fn a11_taxpayers_come_from_the_engines_wages_and_jobs() {
    // Shadow only (off): the taxpayer count is the engine's earners above Rs 4,000. Raising the threshold cuts it; a pay rise for the
    // public payroll (the pay index through `pay.da_rate`-free route: a higher public premium is config, so use the threshold) does too.
    let base = run(3, &[("tax.pit.calib_ym", 196201.0)]);
    let high = run(3, &[("tax.pit.calib_ym", 196201.0), ("tax.pit.t1", 8000.0)]);
    let (b, h) = (&base[2], &high[2]);
    assert!(b.pit_taxpayers > 0.0, "some earners above Rs 4,000");
    assert!(h.pit_taxpayers < b.pit_taxpayers, "{} vs {}", h.pit_taxpayers, b.pit_taxpayers);
    // Off: the households' tax is the legacy flat yield.
    assert!((b.rev_hh_tax - b.pit_legacy_yield).abs() < 1e-9 * (1.0 + b.rev_hh_tax));
    // The slab units sum to the taxpayers.
    let s: f64 = b.pit_slab_units.iter().sum();
    assert!((s - b.pit_taxpayers).abs() < 1e-6 * (1.0 + s));
}

#[test]
fn a11_option_a_raises_more_than_option_b() {
    let b = run(6, &[("tax.pit.calib_ym", 196201.0), ("tax.pit.slab_on", 1.0)]);
    let a_rates = [("tax.pit.r1", 0.08), ("tax.pit.r2", 0.18), ("tax.pit.r3", 0.30), ("tax.pit.r4", 0.40), ("tax.pit.r5", 0.50)];
    // Calibrated under Option B in month 1, Option A from month 2.
    let a = run_from(6, &[("tax.pit.calib_ym", 196201.0), ("tax.pit.slab_on", 1.0)], &a_rates, 2);
    assert!(a[5].pit_yield > b[5].pit_yield * 1.1, "{} vs {}", a[5].pit_yield, b[5].pit_yield);
    assert!(a[5].rev_hh_tax > b[5].rev_hh_tax);
}

#[test]
fn a11_merging_the_agricultural_tax_moves_it_into_the_slabs() {
    let o = run(2, &[("tax.pit.calib_ym", 196201.0), ("tax.pit.merge_ait", 1.0)]);
    assert_eq!(o[1].pit_ait, 0.0);
    let k = run(2, &[("tax.pit.calib_ym", 196201.0)]);
    assert!(k[1].pit_ait > 0.0);
}

#[test]
fn a11_sensitivity_print() {
    for (sm, share) in [(1.0, 1.0), (1.5, 1.0), (2.0, 1.0)] {
        let o = run(1, &[("tax.pit.calib_ym", 196201.0), ("tax.pit.sigma_mult", sm), ("tax.pit.legacy_share", share)]);
        let x = &o[0];
        println!("A11 sigma_mult {sm}: taxpayers {:.0}, slab raw yield {:.2} lakh a month, eta {:.3}, residue {:.1}", x.pit_taxpayers, x.pit_yield, x.pit_eta, x.pit_other_direct);
    }
}

// ------------------------------------------------------------------------------------------------------------------------------------
// A10
// ------------------------------------------------------------------------------------------------------------------------------------

fn run_engine(months: usize, p: &[(&str, f64)]) -> (Vec<MonthlyOutput>, Engine) {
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
fn a10_fee_relief_moves_the_private_schools_line() {
    let (a, ea) = run_engine(6, &[]);
    let (b, eb) = run_engine(6, &[("edu.fee_relief", 0.0)]);
    assert_eq!(gdp(&a), gdp(&b));
    let (_, ec) = run_engine(6, &[("edu.fee_relief", 0.3)]);
    let r = ea.config().recipe_id("private_schools_colleges").unwrap();
    let (base, cut) = (ea.state().rec_output[r], ec.state().rec_output[r]);
    println!("A10 private schools output month 6: base {base:.2}, fee relief 0.3 {cut:.2}");
    assert!(cut < 0.9 * base, "{cut} vs {base}");
    let _ = eb;
}

// ------------------------------------------------------------------------------------------------------------------------------------
// A9
// ------------------------------------------------------------------------------------------------------------------------------------

const LB2: [(&str, f64); 2] = [("lb.on", 1.0), ("lb.v2_on", 1.0)];

fn with(extra: &[(&str, f64)]) -> Vec<(&'static str, f64)> {
    let mut v: Vec<(&'static str, f64)> = LB2.to_vec();
    for (k, x) in extra {
        let k: &'static str = Box::leak(k.to_string().into_boxed_str());
        v.push((k, *x));
    }
    v
}

#[test]
fn a9_v2_off_is_the_old_engine() {
    let a = run(6, &[("lb.on", 1.0)]);
    let b = run(6, &[("lb.on", 1.0), ("lb.v2_on", 0.0), ("lb.bank_borrow_on", 1.0)]);
    assert_eq!(gdp(&a), gdp(&b));
    let c = run(6, &[]);
    let d = run(6, &[("lb.v2_on", 1.0)]);
    assert_eq!(gdp(&c), gdp(&d));
    assert!(b.iter().all(|x| x.local_bodies_v2.is_empty()));
}

#[test]
fn a9_v2_heads_balance_and_the_sub_treasury_identity_holds() {
    let all = run(24, &with(&[("lb.loan_lakh_pa", 240.0)]));
    // Month 1 has no GDP yet: the local bodies open in month 2.
    let o: Vec<MonthlyOutput> = all.into_iter().filter(|x| !x.local_bodies.is_empty()).collect();
    assert!(o.len() >= 22);
    for w in o.windows(2) {
        let (a, b) = (&w[0].local_bodies, &w[1].local_bodies);
        let dcash = b[6] - a[6];
        let flow = b[0] + b[1] + b[2] - b[3] - b[4];
        assert!((dcash - flow).abs() < 1e-6 * (1.0 + b[0]), "cash identity {dcash} vs {flow}");
    }
    let x = &o[0].local_bodies_v2;
    assert_eq!(x.len(), 14);
    // Five heads positive, their sum the own revenue; the scale calibrated.
    assert!(x[..5].iter().all(|h| *h > 0.0), "{x:?}");
    let heads: f64 = x[..5].iter().sum();
    assert!((heads - o[0].local_bodies[0]).abs() < 1e-9 * (1.0 + heads));
    assert!(x[13] > 0.0 && x[11] > 0.0, "kappa and payroll");
    // The households' tax credit equals the heads they paid.
    assert!((x[12] - heads).abs() < 1e-9 * (1.0 + heads));
    let l = o.last().unwrap();
    println!(
        "A9 v2 month 24: own {:.1} (house {:.1} prof {:.1} land {:.1} ent {:.1} veh {:.1}), mvtc {:.1}, grants {:.1}, loans {:.1}, ds {:.1}, spend {:.1}, payroll {:.1}, carve {:.1}, cash {:.1}, debt {:.1}",
        l.local_bodies[0], l.local_bodies_v2[0], l.local_bodies_v2[1], l.local_bodies_v2[2], l.local_bodies_v2[3], l.local_bodies_v2[4],
        l.local_bodies_v2[5], l.local_bodies[1], l.local_bodies[2], l.local_bodies[3], l.local_bodies[4], l.local_bodies_v2[11],
        l.local_bodies[5], l.local_bodies[6], l.local_bodies[7]
    );
}

#[test]
fn a9_v2_carve_out_leaves_the_households_burden_unchanged_at_switch_on() {
    let off = run(2, &[]);
    let on = run(2, &with(&[]));
    let (off, on) = (&off[1..], &on[1..]);
    // Month 2 (the first with GDP): the households pay the local heads plus the Treasury tax less the credit: the same burden as before (within the month's
    // small income shift from the changed purchase mix).
    let burden = on[0].rev_hh_tax + on[0].local_bodies[0];
    assert!((burden / off[0].rev_hh_tax - 1.0).abs() < 0.01, "{burden} vs {}", off[0].rev_hh_tax);
}

#[test]
fn a9_attachment_and_the_borrowing_cap() {
    // A heavy Treasury loan and then own revenue cut to almost nothing: arrears build, grants are attached, new borrowing stops.
    let o = run_from(30, &with(&[("lb.loan_lakh_pa", 3000.0), ("lb.loan_term_months", 24.0)]), &[("lb.tax_mult", 0.02), ("lb.grant_gdp", 0.0002)], 13);
    let att: f64 = o[12..].iter().map(|x| x.local_bodies_v2[6]).sum();
    let blocked: f64 = o[12..].iter().map(|x| x.local_bodies_v2[8]).sum();
    println!("A9 attachment: attached {att:.1}, bucket-months blocked {blocked}");
    assert!(blocked > 0.0, "the caps block new loans");
    assert!(att > 0.0, "overdue debt service attached from grants");
}

#[test]
fn a9_corporation_upgrade_raises_the_house_tax() {
    let base = run(3, &with(&[]));
    let up = run(3, &with(&[("lb.corp.kozhikode_from", 196201.0), ("lb.corp.cochin_from", 196201.0)]));
    // The scale is calibrated on the upgraded first month in both runs, so compare the house tax's share of own revenue.
    let share = |o: &Vec<MonthlyOutput>| o[2].local_bodies_v2[0] / o[2].local_bodies[0];
    assert!(share(&up) > share(&base), "{} vs {}", share(&up), share(&base));
}

#[test]
fn a9_municipal_bank_borrowing_stays_in_the_ledger() {
    let o = run(12, &with(&[("lb.bank_borrow_on", 1.0)]));
    let debt = o.last().unwrap().local_bodies_v2[10];
    println!("A9 municipal bank debt after 12 months: {debt:.1}");
    assert!(debt > 0.0);
}
