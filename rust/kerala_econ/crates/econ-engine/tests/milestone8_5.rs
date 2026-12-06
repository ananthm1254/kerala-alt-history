//! Milestone 8.5 on the full catalogue at Core v3's real 1961-12 cutover: the cutover anchors (D-132, D-133), head-office
//! demand (D-135), the working-capital cap (D-136), the explicit export-order flag (D-119 follow-up), the HH-3 rounding
//! audit (D-52) and the strike reputation's hysteresis (D-138). Thresholds are the brief's
//! (`docs/new_engine/phase8_5_REPORT.md`) or the builder's.
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full")
}

fn engine(overlay: Option<&str>) -> Engine {
    Engine::from_config_dir(&dir(), overlay, 1962).unwrap()
}

fn clean(o: &MonthlyOutput) {
    assert!(o.ledger_max_row_err <= 1e-9 && o.hh_reconciliation_err <= 1e-9, "{} {}", o.ledger_max_row_err, o.hh_reconciliation_err);
    assert!(o.real_gdp.is_finite() && o.cpi.is_finite() && o.real_gdp > 0.0);
}

fn company(e: &Engine, id: &str) -> usize {
    e.state().finance.companies.iter().position(|c| c.id == id).unwrap()
}

/// A head office in Kochi (Milestone 8's test company), with `deposits` of its own.
fn hq_company(deposits: f64) -> String {
    format!(
        "[[company]]\nid = \"malabar_trading_hq\"\nkind = \"private_dom\"\nbank = \"federal_bank\"\nownership = {{ dom_priv = 1.0 }}\n\
         init_deposits = {deposits}\ninit_wc_loan = 0.0\ninit_term_loan = 0.0\ndividend_payout = 0.5\nmax_leverage = 2.0\n\
         can_expand_recipes = [\"hq_corporate_office\"]\nfacilities = [{{ recipe = \"hq_corporate_office\", capacity = 60.0, taluk = \"kochi\" }}]\n"
    )
}

#[test]
fn test_cutover_anchors_hold_the_first_year() {
    // D-132 and D-133: on the anchored opening the households are paid what the calibration assumed, so their
    // spending and SoL do not slide in the first year, and the plan buys public services from month 1.
    let mut e = engine(None);
    let input = e.opening_input();
    let pa = e.config().good_id("svc_public_admin").unwrap();
    let mut rows = Vec::new();
    for _ in 0..36 {
        let o = e.tick_month(&input).unwrap();
        clean(&o);
        rows.push(o);
    }
    let cons = |o: &MonthlyOutput| o.cell_consumption.iter().sum::<f64>();
    let people: Vec<f64> = e.state().hh_persons.clone();
    let mean_dsol = |o: &MonthlyOutput| {
        o.cell_dsol.iter().zip(&people).map(|(d, p)| d * p).sum::<f64>() / people.iter().sum::<f64>()
    };
    println!(
        "ANCHOR cons m1 {:.0} m12 {:.0}; dsol m1 {:.4}; plan m1 {:.1} m2 {:.1}; public services m1 {:.1} m36 {:.1}",
        cons(&rows[0]), cons(&rows[11]), mean_dsol(&rows[0]), rows[0].plan_purchases, rows[1].plan_purchases,
        rows[0].good_supply[pa], rows[35].good_supply[pa]
    );
    // Before the anchors: consumption fell 10% and the SoL 18% in the first year, month 1 bought no plan, and
    // public services fell 34% over three years.
    assert!(cons(&rows[11]) / cons(&rows[0]) > 0.97, "consumption slid in year 1");
    assert!(mean_dsol(&rows[0]).abs() < 0.05, "month-1 SoL step {}", mean_dsol(&rows[0]));
    assert!(rows[0].plan_purchases > 0.9 * rows[1].plan_purchases, "month 1 buys no plan");
    assert!(rows[35].good_supply[pa] > 0.85 * rows[0].good_supply[pa], "public services contracted");
}

#[test]
fn test_hq_office_has_buyers_and_stays_solvent() {
    // D-135: with the larger companies buying head-office services, a Kochi office covers its costs; without them it
    // sells only abroad and runs down its cash.
    let run = |ov: Option<&str>| {
        let mut e = engine(ov);
        let mut out = (0.0, 0.0, f64::INFINITY, 0.0);
        for m in 0..48 {
            let mut i = e.opening_input();
            if m == 0 {
                i.directives.push(Directive::SpawnCompany { toml: hq_company(150.0) });
            }
            let o = e.tick_month(&i).unwrap();
            clean(&o);
            let c = &e.state().finance.companies[company(&e, "malabar_trading_hq")];
            out.0 += o.hq_overhead;
            out.2 = out.2.min(c.deposits - c.wc_loan);
            out.1 = c.ebitda_ema;
            out.3 = c.wc_loan;
        }
        out
    };
    let on = run(None);
    let off = run(Some("[firms]\nhq_overhead_share = 0.0\n"));
    println!("HQ bought {:.1} (off {:.1}); ebitda {:.2} vs {:.2}; lowest net cash {:.1} vs {:.1}; wc {:.1} vs {:.1}", on.0, off.0, on.1, off.1, on.2, off.2, on.3, off.3);
    assert!(on.0 > 0.0 && off.0 == 0.0);
    assert!(on.1 > 0.0, "the office still loses money: {}", on.1);
    assert!(off.1 < 0.0, "without buyers the office should lose money: {}", off.1);
    assert!(on.2 > 0.0 && on.2 > off.2, "the office ran out of cash: {} vs {}", on.2, off.2);
}

#[test]
fn test_wc_cap_forces_insolvency_of_a_loss_maker() {
    // D-136: a head office with no buyers loses about Rs 12 lakh a month. Uncapped, the overdraft carries it without
    // end; capped at four months of running cost, its arrears run up and it is resolved.
    let run = |cap: f64| {
        // Milestone 9.5 (D-209): the office's bank (federal_bank) opens at its capital ceiling and lends only what its
        // profit adds to capital; the 1961 bond coupon (spread_bond -0.0075) cuts that by about a fifth and the uncapped
        // overdraft stops in month 4. The test isolates the cap from bank capital, so it keeps the bond at the Bank Rate.
        let ov = format!("[firms]\nhq_overhead_share = 0.0\n[underwriting]\nmax_wc_months = {cap}\n[finance]\nspread_bond = 0.0\n");
        let mut e = engine(Some(&ov));
        let (mut max_wc, mut max_rc, mut resolved) = (0.0_f64, 0.0_f64, None);
        for m in 0..60 {
            let mut i = e.opening_input();
            if m == 0 {
                i.directives.push(Directive::SpawnCompany { toml: hq_company(20.0) });
            }
            let o = e.tick_month(&i).unwrap();
            clean(&o);
            let k = company(&e, "malabar_trading_hq");
            let c = &e.state().finance.companies[k];
            max_wc = max_wc.max(c.wc_loan);
            max_rc = max_rc.max(c.running_cost);
            let out = &o.companies[k];
            if resolved.is_none() && (out.default_amount > 0.0 || c.facilities.iter().any(|f| f.mothballed)) {
                resolved = Some(m + 1);
            }
        }
        (max_wc, max_rc, resolved)
    };
    let free = run(0.0);
    let capped = run(4.0);
    println!("WC uncapped max {:.1} resolved {:?}; capped max {:.1} (running cost up to {:.1}) resolved {:?}", free.0, free.2, capped.0, capped.1, capped.2);
    assert!(free.2.is_none(), "the uncapped office was resolved");
    assert!(capped.0 <= 4.0 * capped.1 + 1e-6, "working capital {} over four months of {}", capped.0, capped.1);
    assert!(capped.2.is_some(), "the capped office was never resolved");
    assert!(free.0 > capped.0);
}

#[test]
fn test_export_oriented_flag() {
    // D-119 follow-up: the flag decides. The 1961 cashew, coir and copra lines never take export orders; a flagged
    // line does however it is opened; an unflagged line falls back to the old rule (on a path once unlocked, or its
    // good's opening export share).
    let mut e = engine(None);
    let id = |e: &Engine, r: &str| e.config().recipe_id(r).unwrap();
    for r in ["cashew_manual_kollam", "coir_retting_handloom", "copra_mill_pressing"] {
        assert!(!econ_world::export_oriented(e.config(), e.state(), id(&e, r)), "{r} takes export orders");
    }
    let flagged = id(&e, "keltron_consumer_elec");
    let off_path = id(&e, "travancore_tio2_plant"); // A19: cashew_steam_drum is on the 1960s path since D-220
    let on_path = id(&e, "cochin_shipyard_hull");
    assert!(!econ_world::export_oriented(e.config(), e.state(), on_path), "a locked path line");
    let mut i = e.opening_input();
    for r in ["keltron_consumer_elec", "travancore_tio2_plant", "cochin_shipyard_hull"] {
        i.directives.push(Directive::UnlockRecipe { recipe_id: r.into() });
    }
    clean(&e.tick_month(&i).unwrap());
    assert!(econ_world::export_oriented(e.config(), e.state(), flagged), "a flagged line opened by UnlockRecipe");
    assert!(econ_world::export_oriented(e.config(), e.state(), on_path), "an unflagged path line once unlocked");
    assert!(!econ_world::export_oriented(e.config(), e.state(), off_path), "an unflagged line off every path");
}

#[test]
fn test_hh_rounding_audit_stays_tiny() {
    // D-52 audit: the HH-3 rounding put back into cell wealth sums to almost nothing over fifteen years.
    let mut e = engine(None);
    let input = e.opening_input();
    let mut worst = 0.0_f64;
    for _ in 0..180 {
        let o = e.tick_month(&input).unwrap();
        clean(&o);
        worst = worst.max(o.cum_hh_rounding_adj.abs());
        assert_eq!(o.cum_hh_rounding_adj, e.state().cum_hh_rounding_adj);
    }
    println!("HH-3 cumulative rounding: largest {worst:e}");
    assert!(worst <= 1e-6, "cumulative HH-3 rounding {worst}");
}

#[test]
fn test_strike_reputation_hysteresis() {
    // D-138: a stationary stream of strikes at the normal level, or wobbling within the band, leaves the reputation at
    // normal for five years; a three-fold wave spikes it, and it is lived down ten times more slowly than it rose.
    let fdi = "[levers]\n\"fdi.endo_on\" = { default = 1.0, changes = [] }\n";
    let run = |days: &dyn Fn(usize) -> f64| {
        let mut e = engine(Some(fdi));
        let mut rows = Vec::new();
        for m in 0..60 {
            let i = MonthlyInput { sector_lost_days: vec![days(m); N_LEGACY_SECTORS], ..e.opening_input() };
            let o = e.tick_month(&i).unwrap();
            clean(&o);
            rows.push((o.fdi_strike_rep, o.fdi_disbursed));
        }
        rows
    };
    let flat = run(&|_| 2.0);
    let wobble = run(&|m| 2.0 * (1.0 + 0.2 * ((m as f64) * 0.9).sin()));
    let wave = run(&|m| if (12..18).contains(&m) { 6.0 } else { 2.0 });
    assert!(flat.iter().all(|r| r.0 == 0.0), "a stationary normal stream moved the reputation");
    assert!(wobble.iter().all(|r| r.0 == 0.0), "background strikes within the band moved the reputation");
    let peak = wave.iter().map(|r| r.0).fold(0.0, f64::max);
    let two_years_on = wave[17 + 24].0;
    println!("STRIKE peak {peak:.3}, two years on {two_years_on:.3}; FDI years 2-5 {:.0} vs {:.0}",
        wave[12..].iter().map(|r| r.1).sum::<f64>(), flat[12..].iter().map(|r| r.1).sum::<f64>());
    // The excess is 3 - 1.25 = 1.75: six months at 0.25 a month take it to 1.75 (1 - 0.75^6) = 1.44.
    assert!((peak - 1.75 * (1.0 - 0.75_f64.powi(6))).abs() < 1e-9, "peak {peak}");
    assert!(two_years_on > 0.5 * peak && two_years_on < peak, "decay {two_years_on} of {peak}");
    assert!(wave[12..].iter().map(|r| r.1).sum::<f64>() < flat[12..].iter().map(|r| r.1).sum::<f64>(), "the wave cost no FDI");
}
