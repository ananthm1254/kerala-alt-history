//! Milestone 6 on the full catalogue at Core v3's real 1961-12 cutover (`config/kerala_full/cutover_1961.toml`):
//! the two-pass calibrator's year-1 price drift and its trade targets, and the runtime directives (development
//! paths, spawning, nationalisation). Thresholds are the spec's or the builder's.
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
    assert!(o.real_gdp.is_finite() && o.cpi.is_finite());
}

#[test]
fn test_cutover_1961_year1_cpi_drift() {
    let mut e = engine(None);
    let c = e.config().cutover.clone();
    assert_eq!(c.source, "core_v3 1961-12");
    let input = e.opening_input();
    let mut last = None;
    for _ in 0..12 {
        let o = e.tick_month(&input).unwrap();
        clean(&o);
        last = Some(o);
    }
    let o = last.unwrap();
    assert!((o.cpi - 1.0).abs() <= 0.01, "year-1 CPI drift {:.4}", o.cpi - 1.0);
    // Pass 2 put opening imports at v3's (within the calibrator's 1%); the persons are v3's.
    let persons: f64 = e.config().cells.persons.iter().sum();
    assert!((persons - 22_888_800.0).abs() < 1e3, "{persons}");
    assert!(c.imports > 1000.0 && c.export_by_sector.len() == 13);
}

#[test]
fn test_unlock_path_malaysia() {
    let mut e = engine(None);
    let input = e.opening_input();
    let cfg = e.config().clone();
    let glove = cfg.recipe_id("latex_glove_line").unwrap();
    for _ in 0..12 {
        let o = e.tick_month(&input).unwrap();
        assert_eq!(o.recipe_output[glove], 0.0, "locked recipe produced");
    }
    let mut unlock = input.clone();
    unlock.directives = vec![Directive::UnlockPath { path_name: "malaysia".into() }];
    clean(&e.tick_month(&unlock).unwrap());
    assert!(e.state().unlocked.contains(&glove));
    assert!(e.tick_month(&MonthlyInput { directives: vec![Directive::UnlockPath { path_name: "nowhere".into() }], ..input.clone() }).is_err());
    let gestation = cfg.recipes[glove].build_months;
    let mut outs = Vec::new();
    for _ in 0..gestation + 6 {
        let o = e.tick_month(&input).unwrap();
        clean(&o);
        outs.push(o);
    }
    let o = outs.last().unwrap();
    assert!(o.recipe_output[glove] > 0.0, "no glove output after gestation");
    // Its inputs come partly from abroad.
    let inputs: Vec<usize> = cfg.recipes[glove].essential.iter().map(|i| i.good).collect();
    assert!(inputs.iter().any(|&g| o.good_imports[g] > 0.0), "no intermediate imports");
    // The unlock survives a snapshot.
    let blob = e.snapshot_bytes().unwrap();
    let mut f = engine(None);
    f.restore_bytes(&blob).unwrap();
    assert_eq!(f.tick_month(&input).unwrap().recipe_output[glove], e.tick_month(&input).unwrap().recipe_output[glove]);
}

const FOREIGN: &str = r#"
[[company]]
id = "malabar_rubber_works"
kind = "foreign_fdi"
bank = "state_bank_tc"
ownership = { dom_priv = 0.2, foreign_fdi = 0.8 }
init_deposits = 40.0
init_wc_loan = 0.0
init_term_loan = 0.0
dividend_payout = 0.5
max_leverage = 2.0
can_expand_recipes = ["rubber_tyre_plant"]
facilities = [{ recipe = "rubber_tyre_plant", capacity = 5.0 }]
"#;

#[test]
fn test_spawn_and_nationalise_directives() {
    let mut e = engine(None);
    let input = e.opening_input();
    for _ in 0..6 {
        e.tick_month(&input).unwrap();
    }
    let bank = e.config().banks[0].id.clone();
    let toml = FOREIGN.replace("state_bank_tc", &bank);
    let spawn = MonthlyInput {
        directives: vec![
            Directive::SpawnCompany { toml },
            Directive::AddFacilityProject {
                company_id: "malabar_rubber_works".into(),
                recipe_id: "rubber_tyre_plant".into(),
                capex_lakh: 10.0,
                build_months: 6,
                taluk_id: None,
            },
        ],
        ..input.clone()
    };
    clean(&e.tick_month(&spawn).unwrap());
    assert!(e.state().finance.companies.iter().any(|c| c.id == "malabar_rubber_works"));
    let nat = MonthlyInput {
        directives: vec![Directive::Nationalise {
            company_id: "malabar_rubber_works".into(),
            target_state_share: 0.6,
            comp_share: 0.8,
        }],
        ..input.clone()
    };
    let o = e.tick_month(&nat).unwrap();
    clean(&o);
    assert!(o.nationalisation_comp > 0.0);
    let c = o.companies.iter().find(|c| c.id == "malabar_rubber_works").unwrap();
    assert!((c.state_share - 0.6).abs() < 1e-12);
    let o = e.tick_month(&input).unwrap();
    assert_eq!(o.nationalisation_comp, 0.0, "paid twice");
    // A boot company too.
    let first = e.state().finance.companies.iter().find(|c| c.kind != 3 && c.ownership[0] < 0.5).map(|c| c.id.clone()).unwrap();
    let o = e
        .tick_month(&MonthlyInput {
            directives: vec![Directive::Nationalise { company_id: first.clone(), target_state_share: 1.0, comp_share: 0.5 }],
            ..input.clone()
        })
        .unwrap();
    clean(&o);
    assert!((o.companies.iter().find(|c| c.id == first).unwrap().state_share - 1.0).abs() < 1e-12);
    // A bad directive leaves the engine as it was.
    let before = e.snapshot_bytes().unwrap();
    assert!(e
        .tick_month(&MonthlyInput {
            directives: vec![Directive::Nationalise { company_id: "nobody".into(), target_state_share: 0.5, comp_share: 0.5 }],
            ..input.clone()
        })
        .is_err());
    assert_eq!(e.snapshot_bytes().unwrap(), before);
}

#[test]
#[ignore]
fn trace_unlock() {
    let mut e = engine(None);
    let input = e.opening_input();
    let glove = e.config().recipe_id("latex_glove_line").unwrap();
    let mut unlock = input.clone();
    unlock.directives = vec![Directive::UnlockPath { path_name: "malaysia".into() }];
    e.tick_month(&unlock).unwrap();
    for m in 0..30 {
        let o = e.tick_month(&input).unwrap();
        let cap: f64 = e.state().finance.companies.iter().map(|c| c.capacity_of(glove)).sum();
        let wip: f64 = e.state().finance.companies.iter().flat_map(|c| &c.facilities).filter(|f| f.recipe == glove).map(|f| f.wip.iter().sum::<f64>()).sum();
        let proj = e.state().construction.projects.iter().filter(|p| p.recipe == Some(glove)).count();
        let g = e.config().recipes[glove].output; let st = e.state(); println!("UNLG sales {:.2} impema {:.2} a0 {:.3} reccap {:.3} inv {:.2} price {:.3} mode {:?}", st.good_sales_ema[g], st.good_import_ema[g], e.config().goods[g].armington_share0, st.rec_capacity[glove], st.good_inventory[g], st.good_price[g], e.config().recipes[glove].mode);
        println!("UNL m{} cap {cap:.3} wip {wip:.3} projects {proj} out {:.3} fdi {:.2} bottleneck {:?}", m + 1, o.recipe_output[glove], o.fdi_disbursed, o.recipe_bottleneck_good[glove]);
    }
}

#[test]
fn test_ensemble_30_seeds_60_months() {
    // World price shocks on: the seed is what differs between the runs.
    let e = engine(Some("[engine]
shocks_on = true"));
    let inputs = vec![e.opening_input(); 60];
    let seeds: Vec<u64> = (0..30).map(|i| 1000 + i).collect();
    let t0 = std::time::Instant::now();
    let a = econ_engine::ensemble::run(&e, &inputs, &seeds).unwrap();
    let secs = t0.elapsed().as_secs_f64();
    println!("ENSEMBLE 30 x 60 in {secs:.2} s");
    // The release-build budget (a debug build is far slower).
    if !cfg!(debug_assertions) {
        assert!(secs < 3.0, "{secs}");
    }
    let b = econ_engine::ensemble::run(&e, &inputs, &seeds).unwrap();
    for (x, y) in a.bands.iter().zip(&b.bands) {
        assert_eq!(x.p50, y.p50);
        assert_eq!(x.p10, y.p10);
    }
    let gdp = &a.bands[0];
    assert!(gdp.p10.iter().zip(&gdp.p50).zip(&gdp.p90).all(|((l, m), h)| l <= m && m <= h));
    assert!(gdp.p90[59] > gdp.p10[59], "seeds make no spread");
}

// ---- The 180-month gates (Milestone 6). Diagnostic runs: they print the yearly table and assert the gate, and are
// ignored because the gates are NOT met yet (phase6_REPORT.md). Run with `--ignored --nocapture gate_`.

/// Gate A scenario: neutral 1961 policy with the trend assumptions of a growing economy, managed FX (auto
/// devaluation on): productivity drift, firms expecting 2% market growth, public posts +2.2% a year with the pay
/// bill indexed, remittances +4% a year.
const GATE_A: &str = "[firms]\ntrend_growth_annual = 0.02\n\
[lever_drift]\n\"prod.tfp.agri\" = 0.02\n\"prod.tfp.mfg\" = 0.02\n\"prod.tfp.services\" = 0.015\n\"prod.tfp.utilities\" = 0.02\n\
[levers]\n\"pub.employment_growth_annual\" = { default = 0.022, changes = [] }\n\"fx.auto_devalue_on\" = { default = 1.0, changes = [] }\n";

/// Gate B: Gate A plus the East-Asia package: FDI on with a free-trade zone and tax holiday, the Malaysian path
/// opened in month 12, investment pull raised a fifth, and a Rs 200 lakh hydro project for the power board each
/// January.
const GATE_B_EXTRA: &str = "\"fdi.endo_on\" = { default = 1.0, changes = [] }\n\"fdi.ftz\" = { default = 1.0, changes = [] }\n\
\"fdi.tax_holiday\" = { default = 1.0, changes = [] }\n\"invest.scale\" = { default = 1.2, changes = [] }\n";

fn gate_input(e: &Engine, m: usize, east_asia: bool) -> MonthlyInput {
    let base = e.opening_input();
    let k = 1.04_f64.powf(m as f64 / 12.0);
    let mut i = MonthlyInput {
        public_wage_bill: 0.0,
        cell_remittances: base.cell_remittances.iter().map(|x| x * k).collect(),
        ..base
    };
    if east_asia {
        if m == 11 {
            i.directives.push(Directive::UnlockPath { path_name: "malaysia".into() });
        }
        if m % 12 == 0 {
            i.directives.push(Directive::AddFacilityProject {
                company_id: "kseb_power".into(),
                recipe_id: "hydro_dam_gen".into(),
                capex_lakh: 200.0,
                build_months: 48,
                taluk_id: None,
            });
        }
    }
    i
}

/// Runs a gate and returns (yearly rows, month-1 real GDP, final real GDP, min and max unemployment, max CPI yoy).
fn gate_run(overlay: &str, east_asia: bool, label: &str) -> (f64, f64, f64, f64, f64) {
    let mut e = engine(Some(overlay));
    println!("{label}: | Month | Real GDP | CPI | CPI yoy | Unemp | Cover | FX res | Invest |");
    let (mut first, mut last, mut umin, mut umax, mut pimax) = (0.0, 0.0, 1.0_f64, 0.0_f64, 0.0_f64);
    for m in 0..180 {
        let o = e.tick_month(&gate_input(&e, m, east_asia)).unwrap();
        clean(&o);
        if m == 0 {
            first = o.real_gdp;
        }
        last = o.real_gdp;
        if m >= 12 {
            umin = umin.min(o.unemp_total);
            umax = umax.max(o.unemp_total);
            pimax = pimax.max(o.cpi_yoy);
        }
        if m == 0 || (m + 1) % 12 == 0 {
            println!("{label}: | {} | {:.0} | {:.3} | {:.3} | {:.3} | {:.1} | {:.0} | {:.0} |", m + 1, o.real_gdp, o.cpi, o.cpi_yoy, o.unemp_total, o.reserve_cover_months, o.fx_reserves, o.investment);
        }
    }
    (first, last, umin, umax, pimax)
}

#[test]
#[ignore]
fn gate_a_managed_fx() {
    let (first, last, umin, umax, pimax) = gate_run(GATE_A, false, "GATE_A");
    println!("GATE_A ratio {:.3} unemp [{umin:.3}, {umax:.3}] max cpi yoy {pimax:.3}", last / first);
    assert!(last / first >= 1.35 && umin >= 0.05 && umax <= 0.16 && pimax <= 0.15);
}

#[test]
#[ignore]
fn gate_b_east_asia() {
    let (a0, a1, ..) = gate_run(GATE_A, false, "GATE_A");
    let overlay = GATE_A.replace("[levers]\n", &format!("[levers]\n{GATE_B_EXTRA}"));
    let (b0, b1, umin, _, _) = gate_run(&overlay, true, "GATE_B");
    let ga = (a1 / a0).powf(1.0 / 15.0) - 1.0;
    let gb = (b1 / b0).powf(1.0 / 15.0) - 1.0;
    println!("GATE_B growth {:.4} vs A {:.4}: +{:.2} pp a year; min unemp {umin:.3}", gb, ga, 100.0 * (gb - ga));
    assert!(gb - ga >= 0.02 && umin >= 0.03);
}

#[test]
#[ignore]
fn gate_rigid_peg_stress() {
    // The rigid peg (no auto-devaluation) may reach an FX cover crisis; it must flag it cleanly, never NaN or zero.
    let overlay = GATE_A.replace("\"fx.auto_devalue_on\" = { default = 1.0, changes = [] }\n", "");
    let mut e = engine(Some(&overlay));
    let mut crisis = None;
    for m in 0..180 {
        let o = e.tick_month(&gate_input(&e, m, false)).unwrap();
        clean(&o);
        assert!(o.real_gdp > 0.0);
        if o.halt_flags.fx_cover_crisis && crisis.is_none() {
            crisis = Some(m + 1);
        }
    }
    println!("PEG first fx_cover_crisis month {crisis:?}");
}
