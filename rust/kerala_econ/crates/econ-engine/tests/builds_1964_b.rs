//! The 1964 builds, the economic items after A11: A8 (D-290) the household saving channel, deposit insurance, the Provident Fund's
//! on-lending; and the items that follow in this file (A10, A14, A2, A6).
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

fn engine() -> Engine {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    Engine::from_config_dir(&dir, None, 1962).unwrap()
}

/// `months` ticks with the levers `p` set from the first month; `from`: levers set only from that month (1-based).
fn run(months: usize, p: &[(&str, f64)]) -> Vec<MonthlyOutput> {
    run_from(months, p, &[], 1)
}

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

const PF: [(&str, f64); 3] = [("plan.ledger_on", 1.0), ("finance.pf_rate", 0.12), ("finance.pf_is_debt", 1.0)];

fn mean<F: Fn(&MonthlyOutput) -> f64>(o: &[MonthlyOutput], r: std::ops::Range<usize>, f: F) -> f64 {
    r.clone().map(|i| f(&o[i])).sum::<f64>() / r.len() as f64
}

#[test]
fn a8_off_is_the_old_engine() {
    let a = run(12, &[]);
    let b = run(12, &[("hh.save_ext_on", 0.0), ("bank.di_coverage", 0.0), ("credit.dfi.pf_share", 0.0), ("credit.dfi.slr_slice", 0.0)]);
    assert_eq!(a.iter().map(|x| x.real_gdp).collect::<Vec<_>>(), b.iter().map(|x| x.real_gdp).collect::<Vec<_>>());
    assert_eq!(a.iter().map(|x| x.saving_rate).collect::<Vec<_>>(), b.iter().map(|x| x.saving_rate).collect::<Vec<_>>());
}

#[test]
fn a8_the_channel_has_no_jump_at_switch_on_and_lifts_saving_over_two_years() {
    let off = run(48, &PF);
    let mut p = PF.to_vec();
    p.push(("hh.save_ext_on", 1.0));
    let on = run(48, &p);
    // First month on: the habit starts at that month's consumption, the target is unchanged: the same month's output to a hair.
    let d0 = (on[0].real_gdp / off[0].real_gdp - 1.0).abs();
    assert!(d0 < 2e-3, "first-month jump {d0}");
    let s_off = mean(&off, 36..48, |x| x.saving_rate);
    let s_on = mean(&on, 36..48, |x| x.saving_rate);
    println!("saving rate months 37-48: off {s_off:.4} on {s_on:.4}");
    assert!(s_on > s_off + 0.01 && s_on < s_off + 0.12, "saving rate off {s_off} on {s_on}");
}

#[test]
fn a8_a_higher_real_deposit_rate_raises_saving_further() {
    let mut p = PF.to_vec();
    p.push(("hh.save_ext_on", 1.0));
    let base = run(36, &p);
    // A seven-point rise in the Bank Rate (and with it the deposit rate) from month 13, after the channel's zero point is set.
    let up = run_from(36, &p, &[("rbk.bank_rate", 0.125)], 13);
    let (a, b) = (mean(&base, 24..36, |x| x.saving_rate), mean(&up, 24..36, |x| x.saving_rate));
    println!("saving rate months 25-36: base {a:.4}, bank rate 12.5% {b:.4}");
    assert!(b > a + 0.005, "{a} {b}");
}

#[test]
fn a8_deposit_insurance_moves_wealth_into_deposits() {
    // After a failure (distrust 0.5, Neon's Palai), insurance at 0.85 restores most of the trust.
    let off = run(24, &[("bank.distrust", 0.5)]);
    let on = run(24, &[("bank.distrust", 0.5), ("bank.di_coverage", 0.85)]);
    let dep = |o: &[MonthlyOutput]| o[23].portfolio[1] / o[23].portfolio.iter().sum::<f64>();
    println!("deposit share of household money, month 24: off {:.4} on {:.4}", dep(&off), dep(&on));
    assert!(dep(&on) > dep(&off) + 0.003);
}

#[test]
fn a8_pf_share_raises_development_bank_lending() {
    let off = run(24, &[("plan.ledger_on", 1.0), ("finance.pf_rate", 0.12), ("finance.pf_is_debt", 1.0), ("dfi.export_test_on", 0.0)]);
    let on = run(24, &[("plan.ledger_on", 1.0), ("finance.pf_rate", 0.12), ("finance.pf_is_debt", 1.0), ("credit.dfi.pf_share", 0.35)]);
    let s = |o: &[MonthlyOutput]| o.iter().map(|x| x.dfi_credit_disbursed).sum::<f64>();
    println!("development-bank refinance disbursed, 24 months: off {:.0} on {:.0}", s(&off), s(&on));
    assert!(s(&on) > s(&off) + 100.0);
}

fn run_e(months: usize, p: &[(&str, f64)]) -> (Vec<MonthlyOutput>, Engine) {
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
fn a10_paying_part_of_the_bank_service_from_the_margin_keeps_bank_capital() {
    let (_, full) = run_e(36, &[("bank.fisim_on", 1.0)]);
    let (_, part) = run_e(36, &[("bank.fisim_on", 1.0), ("bank.fisim_cost_share", 0.5)]);
    let (_, none) = run_e(36, &[]);
    let eq = |e: &Engine| e.state().finance.banks.iter().map(|b| b.equity).sum::<f64>();
    println!("bank equity after 36 months: no service {:.0}, service all paid {:.0}, half paid {:.0}", eq(&none), eq(&full), eq(&part));
    assert!(eq(&part) > eq(&full) + 1.0, "paying less leaves the banks more capital");
    assert!(eq(&full) < eq(&none), "the old charge takes capital");
}

#[test]
fn a10_the_measured_service_is_the_same_whatever_is_paid() {
    let (a, _) = run_e(24, &[("bank.fisim_on", 1.0)]);
    let (b, _) = run_e(24, &[("bank.fisim_on", 1.0), ("bank.fisim_cost_share", 0.5)]);
    // Measured output (units x price) is unchanged at month 1, before the paid part has had time to move anything else.
    assert!((a[0].real_gdp / b[0].real_gdp - 1.0).abs() < 1e-9);
}

#[test]
fn a6_off_and_on_but_quiet_leave_the_bank_rate_alone() {
    let a = run(12, &[]);
    let b = run(12, &[("rbk.overheat_rule_on", 1.0), ("rbk.pi_star", 1.0), ("rbk.u_star", 0.0)]);
    // Targets that inflation and unemployment cannot cross: the rule holds the rate where it began.
    assert!(a.iter().zip(&b).all(|(x, y)| (x.bank_rate - y.bank_rate).abs() < 1e-9), "{:?} {:?}", a[11].bank_rate, b[11].bank_rate);
}

#[test]
fn a6_the_rate_rule_raises_the_bank_rate_when_inflation_is_above_target() {
    let a = run(24, &[]);
    let b = run(24, &[("rbk.overheat_rule_on", 1.0), ("rbk.pi_star", -0.05)]);
    println!("bank rate month 24: off {:.4} rule with pi* -5% {:.4}", a[23].bank_rate, b[23].bank_rate);
    assert!(b[23].bank_rate > a[23].bank_rate + 0.02 && b[23].bank_rate <= 0.18 + 1e-9);
}

#[test]
fn a6_the_credit_ceiling_slows_bank_lending() {
    let loans = |o: &Vec<MonthlyOutput>| o[35].banks.iter().map(|b| b.loans).sum::<f64>();
    let a = run(36, &[]);
    let b = run(36, &[("rbk.overheat_rule_on", 1.0), ("credit.cap_pi_pivot", -0.5), ("credit.cap_pi_slope", 0.5)]);
    println!("bank loans month 36: off {:.0} ceiling rule {:.0}", loans(&a), loans(&b));
    assert!(loans(&b) < 0.99 * loans(&a), "a ceiling of 10% a year bites on a book that grows about 15%");
}

#[test]
fn a2_reserve_absorption_spends_cover_above_the_trigger() {
    let a = run(36, &[("fx.crawl_cover_k", 0.0)]);
    let b = run(36, &[("fx.absorb_on", 1.0), ("fx.absorb_cover", 1.0), ("import.tariff_default", 0.3)]);
    let c = run(36, &[("import.tariff_default", 0.3)]);
    println!("cover month 36: base {:.2}; tariff 30% {:.2}; with absorption (trigger 1 month) {:.2}", a[35].reserve_cover_months, c[35].reserve_cover_months, b[35].reserve_cover_months);
    let imp = |o: &Vec<MonthlyOutput>| o[24..].iter().map(|x| x.import_value).sum::<f64>();
    assert!(imp(&b) > 1.02 * imp(&c), "imports with absorption {} without {}", imp(&b), imp(&c));
}
