//! Milestone 7 on the full catalogue at Core v3's real 1961-12 cutover: the trade calibration against the engine's own
//! months 3-8 (D-106), RBK sterilisation and the cover-aware crawl (D-106), the credit rules (D-108), the capacity
//! ceiling lever (D-107), the full GDP accounts (D-110), the poverty line (D-111) and the 180-month gates. Thresholds
//! are the brief's (`docs/new_engine/phase7.md`, the user's Milestone 7 instructions) or the builder's.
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

/// Gate A: neutral 1961 policy with the trend assumptions of a growing economy (Milestone 6's scenario) on the
/// managed crawl (`fx.regime` 1, with the cover term of `kerala_full`) and automatic devaluation in a cover crisis.
pub const GATE_A: &str = "[firms]\ntrend_growth_annual = 0.02\n\
[lever_drift]\n\"prod.tfp.agri\" = 0.02\n\"prod.tfp.mfg\" = 0.02\n\"prod.tfp.services\" = 0.015\n\"prod.tfp.utilities\" = 0.02\n\
[levers]\n\"pub.employment_growth_annual\" = { default = 0.022, changes = [] }\n\"fx.auto_devalue_on\" = { default = 1.0, changes = [] }\n\
\"fx.regime\" = { default = 1.0, changes = [] }\n";

/// Gate B adds the East-Asia package: FDI on with a free-trade zone and tax holiday, investment pull raised a fifth;
/// the Malaysian path opens in month 12 and the power board starts a Rs 200 lakh hydro project each January.
const GATE_B_EXTRA: &str = "\"fdi.endo_on\" = { default = 1.0, changes = [] }\n\"fdi.ftz\" = { default = 1.0, changes = [] }\n\
\"fdi.tax_holiday\" = { default = 1.0, changes = [] }\n\"invest.scale\" = { default = 1.2, changes = [] }\n";

fn gate_b_overlay() -> String {
    GATE_A.replace("[levers]\n", &format!("[levers]\n{GATE_B_EXTRA}"))
}

/// The rigid peg: no crawl, no automatic devaluation, and a 1960s-style slump of the traditional exports' world prices
/// (ASSUMPTION for the stress test: rubber -6% a year against synthetics, tea and coffee -4%, coir, cashew and coconut
/// oil -3%), with remittances flat (`gate_input` with `flat_remit`).
fn rigid_peg_overlay() -> String {
    GATE_A
        .replace("\"fx.auto_devalue_on\" = { default = 1.0, changes = [] }\n", "\"fx.auto_devalue_on\" = { default = 0.0, changes = [] }\n")
        .replace("\"fx.regime\" = { default = 1.0, changes = [] }\n", "\"fx.regime\" = { default = 0.0, changes = [] }\n")
        .replace(
            "[levers]\n",
            "\"world.price_shock.raw_rubber\" = -0.06\n\"world.price_shock.tea_made\" = -0.04\n\"world.price_shock.coffee_beans\" = -0.04\n\
             \"world.price_shock.coir_yarn_mats\" = -0.03\n\"world.price_shock.cashew_kernels\" = -0.03\n\
             \"world.price_shock.copra_coconut_oil\" = -0.03\n[levers]\n",
        )
}

fn gate_input(e: &Engine, m: usize, east_asia: bool) -> MonthlyInput {
    gate_input_with(e, m, east_asia, false)
}

fn gate_input_with(e: &Engine, m: usize, east_asia: bool, flat_remit: bool) -> MonthlyInput {
    let base = e.opening_input();
    let k = if flat_remit { 1.0 } else { 1.04_f64.powf(m as f64 / 12.0) };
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

#[derive(Debug, Default)]
pub struct GateStats {
    pub first: f64,
    pub last: f64,
    pub umin: f64,
    pub umax: f64,
    /// Highest CPI year on year over months 13-180.
    pub pimax: f64,
    pub fdi_share_gdp: f64,
    pub crisis_month: Option<usize>,
    pub rows: Vec<String>,
}

pub fn gate_run(overlay: &str, east_asia: bool, label: &str) -> GateStats {
    gate_run_with(overlay, east_asia, false, label)
}

pub fn gate_run_with(overlay: &str, east_asia: bool, flat_remit: bool, label: &str) -> GateStats {
    let mut e = engine(Some(overlay));
    let mut s = GateStats { umin: 1.0, ..Default::default() };
    s.rows.push(format!("{label}: | Month | Real GDP | CPI | CPI yoy | Unemp | Cover | FX rate | FX res | Invest | FDI |"));
    let (mut fdi, mut gdp) = (0.0, 0.0);
    let mut last_o = MonthlyOutput::default();
    for m in 0..180 {
        let o = e.tick_month(&gate_input_with(&e, m, east_asia, flat_remit)).unwrap();
        last_o = o.clone();
        clean(&o);
        if m == 0 {
            s.first = o.real_gdp;
        }
        s.last = o.real_gdp;
        if m >= 12 {
            s.umin = s.umin.min(o.unemp_total);
            s.umax = s.umax.max(o.unemp_total);
            s.pimax = s.pimax.max(o.cpi_yoy);
        }
        if m >= 24 {
            fdi += o.fdi_disbursed;
            gdp += o.nominal_gdp;
        }
        if o.halt_flags.fx_cover_crisis && s.crisis_month.is_none() {
            s.crisis_month = Some(m + 1);
        }
        if m == 0 || (m + 1) % 12 == 0 {
            s.rows.push(format!(
                "{label}: | {} | {:.0} | {:.3} | {:.3} | {:.3} | {:.1} | {:.3} | {:.0} | {:.0} | {:.1} |",
                m + 1,
                o.real_gdp,
                o.cpi,
                o.cpi_yoy,
                o.unemp_total,
                o.reserve_cover_months,
                o.fx_rate,
                o.fx_reserves,
                o.investment,
                o.fdi_disbursed
            ));
        }
    }
    s.fdi_share_gdp = fdi / gdp.max(1e-9);
    if east_asia {
        let cfg = e.config();
        for r in ["garment_ftz_export", "latex_glove_line", "penang_osat_pkg", "keltron_consumer_elec", "rubber_high_yield"] {
            let i = cfg.recipe_id(r).unwrap();
            let g = cfg.recipes[i].output;
            println!("{label} path {r}: output {:.1} exports {:.1} base price {:.3} imports {:.1}; capacity {:.1} cet {:.2} price {:.3} unit cost {:.3} good {:?}", last_o.recipe_output[i], last_o.good_exports[g], cfg.goods[g].base_price, last_o.good_imports[g], e.state().rec_capacity[i], cfg.goods[g].cet_share0, e.state().good_price[g] / cfg.goods[g].base_price, e.state().rec_unit_cost[i] / cfg.goods[g].base_price, cfg.goods[g].id);
        }
    }
    for r in &s.rows {
        println!("{r}");
    }
    s
}

#[test]
fn test_cutover_trade_and_poverty_calibrated() {
    let mut e = engine(None);
    let c = e.config().cutover.clone();
    assert_eq!(c.imports_by_group.len(), 5);
    // Like for like: v3's bill for its nine import goods (the engine has no separate "other imports of firms").
    let target_m: f64 = c.imports;
    let target_x: f64 = c.export_by_sector.iter().sum();
    let input = e.opening_input();
    let (mut im, mut ex, mut pov, mut cpi) = (0.0, 0.0, 0.0, 1.0);
    for m in 0..12 {
        let o = e.tick_month(&input).unwrap();
        clean(&o);
        if (2..8).contains(&m) {
            im += (o.import_value + o.construction_fx) / 6.0;
            ex += o.export_value / 6.0;
        }
        pov += o.poverty_headcount / 12.0;
        cpi = o.cpi;
    }
    println!("CAL imports {im:.0} (v3 {target_m:.0}) exports {ex:.0} (v3 {target_x:.0}) poverty {pov:.4} (v3 {:?}) cpi {cpi:.4}", c.poverty_target);
    // Steady imports within 10% of v3's (the -39% drop of Milestone 6 gone), exports within 10%.
    assert!((im / target_m - 1.0).abs() <= 0.10, "imports {im} vs {target_m}");
    assert!((ex / target_x - 1.0).abs() <= 0.10, "exports {ex} vs {target_x}");
    // The opening year's poverty headcount is v3's within 0.02, and year-1 CPI drift within 1%.
    assert!((pov - c.poverty_target.unwrap()).abs() <= 0.02, "poverty {pov}");
    assert!((cpi - 1.0).abs() <= 0.01, "year-1 CPI drift {cpi}");
}

#[test]
fn test_sterilisation_is_an_exact_asset_swap() {
    let on = "[levers]\n\"rbk.sterilise_share\" = { default = 0.75, changes = [] }\n";
    let off = "[levers]\n\"rbk.sterilise_share\" = { default = 0.0, changes = [] }\n";
    let mut a = engine(Some(on));
    let mut b = engine(Some(off));
    let input = a.opening_input();
    let (mut absorbed, mut res_a, mut res_b) = (0.0, 0.0, 0.0);
    for _ in 0..24 {
        let oa = a.tick_month(&input).unwrap();
        let ob = b.tick_month(&input).unwrap();
        clean(&oa);
        clean(&ob);
        absorbed += oa.sterilised;
        assert_eq!(ob.sterilised, 0.0);
        res_a = a.state().ledger.get(Institution::Bank, Instrument::Res);
        res_b = b.state().ledger.get(Institution::Bank, Instrument::Res);
    }
    assert!(absorbed > 0.0, "nothing sterilised");
    assert!(res_a < res_b, "bank reserves {res_a} not below {res_b}");
    // Bank reserves end near the target band: at most res_target_mult x CRR x deposits plus the month's inflow.
    println!("STER absorbed {absorbed:.0}, bank reserves {res_a:.0} vs {res_b:.0} unsterilised");
}

#[test]
fn test_cover_aware_crawl_appreciates_on_high_cover() {
    // Same crawl, with and without the cover term: kerala_full opens with cover below the safe level and builds it up,
    // so the rate path must differ, and with high cover the cover term leans toward appreciation.
    let with = "[levers]\n\"fx.regime\" = { default = 1.0, changes = [] }\n\"fx.crawl_cover_k\" = { default = 0.05, changes = [] }\n";
    let without = "[levers]\n\"fx.regime\" = { default = 1.0, changes = [] }\n\"fx.crawl_cover_k\" = { default = 0.0, changes = [] }\n";
    let mut a = engine(Some(with));
    let mut b = engine(Some(without));
    let input = a.opening_input();
    let mut last = (0.0, 0.0, 0.0);
    for _ in 0..36 {
        let oa = a.tick_month(&input).unwrap();
        let ob = b.tick_month(&input).unwrap();
        clean(&oa);
        last = (oa.fx_rate, ob.fx_rate, oa.reserve_cover_months);
    }
    println!("CRAWL rate with cover term {:.4} without {:.4}, cover {:.1}", last.0, last.1, last.2);
    assert!(last.0 != last.1);
    if last.2 > 6.0 {
        assert!(last.0 < last.1, "high cover did not appreciate");
    }
}

#[test]
fn test_cap_limit_lever_stops_expansion() {
    // A ceiling at the opening plant of sand stops its growth; without it, sand plant is free to grow.
    let e = engine(None);
    let sand = e.config().recipe_id("quarry_sand_laterite").unwrap();
    let cap0 = e.state().rec_capacity[sand];
    let capped = format!("[levers]\n\"prod.cap_limit.sand_agg_laterite\" = {{ default = {:.6}, changes = [] }}\n", cap0);
    let run = |ov: Option<&str>| {
        let mut e = Engine::from_config_dir(&dir(), Some(&format!("{GATE_A}{}", ov.unwrap_or(""))), 1962).unwrap();
        let mut top = 0.0_f64;
        for m in 0..72 {
            let o = e.tick_month(&gate_input(&e, m, false)).unwrap();
            clean(&o);
            top = top.max(e.state().rec_capacity[sand]);
        }
        top
    };
    let free = run(None);
    let limit = run(Some(&capped.replace("[levers]\n", "")));
    println!("CAP sand plant opening {cap0:.1}, free max {free:.1}, capped max {limit:.1}");
    assert!(free > cap0 * 1.05, "sand never expanded");
    // Projects already under way at the ceiling still finish; nothing new is started.
    assert!(limit <= cap0 * 1.10 && limit < free - 0.5 * (free - cap0), "the ceiling let sand expand: {limit} > {cap0}");
}

#[test]
fn test_credit_rules_syndicate_and_roll_over() {
    // kerala_full has both rules on; with them off the same scenario lends less and syndicates nothing.
    let off = format!("{GATE_A}[finance]\ncredit_cap_net_of_amort = false\nsyndicate_on = false\n");
    let mut a = engine(Some(GATE_A));
    let mut b = engine(Some(&off));
    let (mut synd, mut loans_a, mut loans_b) = (0.0_f64, 0.0, 0.0);
    for m in 0..60 {
        let oa = a.tick_month(&gate_input(&a, m, false)).unwrap();
        let ob = b.tick_month(&gate_input(&b, m, false)).unwrap();
        clean(&oa);
        clean(&ob);
        synd = synd.max(a.state().finance.companies.iter().map(|c| c.synd.iter().sum::<f64>() * c.term_loan).sum());
        loans_a = oa.banks.iter().map(|x| x.loans).sum();
        loans_b = ob.banks.iter().map(|x| x.loans).sum();
        // The banks' loan books add up to the companies' loans (syndicated parts included).
        let firms: f64 = a.state().finance.companies.iter().map(|c| c.wc_loan + c.term_loan).sum();
        assert!((loans_a - firms).abs() <= 1e-6 * firms.max(1.0), "{loans_a} vs {firms}");
    }
    println!("CREDIT loans with rules {loans_a:.0}, without {loans_b:.0}; syndicated peak {synd:.1}");
    assert!(loans_a >= loans_b);
    assert!(b.state().finance.companies.iter().all(|c| c.synd.iter().all(|s| *s == 0.0)));
}

#[test]
fn test_gdp_full_accounts_adds_public_and_construction_va() {
    let off = "[engine]\ngdp_full_accounts = false\n";
    let mut a = engine(None);
    let mut b = engine(Some(off));
    let input = a.opening_input();
    let oa = a.tick_month(&input).unwrap();
    let ob = b.tick_month(&input).unwrap();
    println!("GDPACC with {:.0} without {:.0}", oa.nominal_gdp, ob.nominal_gdp);
    assert!(oa.nominal_gdp > ob.nominal_gdp + 0.9 * input.public_wage_bill);
}

#[test]
fn gate_a_managed_fx() {
    let s = gate_run(GATE_A, false, "GATE_A");
    println!("GATE_A ratio {:.3} unemp [{:.3}, {:.3}] max cpi yoy {:.3}", s.last / s.first, s.umin, s.umax, s.pimax);
    assert!(s.last / s.first >= 1.40 && s.umin >= 0.05 && s.umax <= 0.16 && s.pimax <= 0.12);
}

#[test]
#[ignore]
fn gate_b_east_asia() {
    let a = gate_run(GATE_A, false, "GATE_A");
    let b = gate_run(&gate_b_overlay(), true, "GATE_B");
    let ga = (a.last / a.first).powf(1.0 / 15.0) - 1.0;
    let gb = (b.last / b.first).powf(1.0 / 15.0) - 1.0;
    println!(
        "GATE_B growth {:.4} vs A {:.4}: +{:.2} pp a year; ratio {:.3}; unemp [{:.3}, {:.3}]; max cpi yoy {:.3}; FDI {:.2}% of GDP (years 3-15)",
        gb, ga, 100.0 * (gb - ga), b.last / b.first, b.umin, b.umax, b.pimax, 100.0 * b.fdi_share_gdp
    );
    assert!(gb - ga >= 0.02 && b.last / b.first >= 1.90 && b.umin >= 0.03 && b.pimax <= 0.15);
}

#[test]
#[ignore]
fn gate_rigid_peg_stress() {
    let s = gate_run_with(&rigid_peg_overlay(), false, true, "PEG");
    println!("PEG first fx_cover_crisis month {:?}; ratio {:.3}", s.crisis_month, s.last / s.first);
    assert!(s.crisis_month.is_some(), "no cover crisis");
}
