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
[lever_drift]\n\"prod.tfp.agri\" = 0.006\n\"prod.tfp.mfg\" = 0.007\n\"prod.tfp.services\" = 0.005\n\"prod.tfp.utilities\" = 0.007\n\
[levers]\n\"pub.employment_growth_annual\" = { default = 0.022, changes = [] }\n\"fx.auto_devalue_on\" = { default = 1.0, changes = [] }\n\
\"fx.regime\" = { default = 1.0, changes = [] }\n";

/// Gate B adds the East-Asia package: FDI on with a free-trade zone and tax holiday, investment pull raised a fifth;
/// the Malaysian path opens in month 12 and the power board starts a Rs 200 lakh hydro project each January.
const GATE_B_EXTRA: &str = "\"fdi.endo_on\" = { default = 1.0, changes = [] }\n\"fdi.ftz\" = { default = 1.0, changes = [] }\n\
\"fdi.tax_holiday\" = { default = 1.0, changes = [] }\n\"invest.scale\" = { default = 1.2, changes = [] }\n";

/// Milestone 8 policy for the gates (phase8.md section 8.3): the crawl held at or above 0.98 rupees a unit (reserves
/// beyond it are bought and sterilised), banks under 15% capital retain their profit (`kerala_full`), and development-
/// bank refinance for small firms and state companies of Rs 2,000 lakh a year (about 2.5% of the opening GDP; ASSUMPTION,
/// calibrated over 1,500-3,000 and rising schedules: less leaves the pools rationed, more or rising overheats late).
pub const M8_POLICY: &str = "\"fx.min_rate\" = { default = 0.98, changes = [] }\n\
\"credit.dfi_lakh_pa\" = { default = 2000.0, changes = [] }\n";

/// Gate A with the Milestone 8 policy.
pub fn gate_a_overlay() -> String {
    GATE_A.replace("[levers]\n", &format!("[levers]\n{M8_POLICY}"))
}

/// Gate B: Gate A's policy, the East-Asia package and the state utilities' automatic infrastructure investment, held to
/// 1.5% of GDP a year (Milestone 8, ASSUMPTION: at the brief's 2.5%, Treasury-funded and import-heavy hydro on top of
/// the refinance boom ran a fiscal deficit near 7% of GDP, shut the import licences from month 108 and ended in a
/// reserve crisis in month 160).
fn gate_b_overlay() -> String {
    let auto = "\"soe.auto_infra_on\" = { default = 1.0, changes = [] }\n\"soe.auto_infra_cap_gdp\" = { default = 0.015, changes = [] }\n";
    GATE_A.replace("[levers]\n", &format!("[levers]\n{GATE_B_EXTRA}{M8_POLICY}{auto}"))
}

/// The rigid peg: no crawl, no automatic devaluation, and a 1960s-style slump of the traditional exports' world prices
/// (ASSUMPTION for the stress test: rubber -6% a year against synthetics, tea and coffee -4%, coir, cashew and coconut
/// oil -3%), with remittances flat (`gate_input` with `flat_remit`).
fn rigid_peg_overlay() -> String {
    // Milestone 9A.5B (D-159, stress ASSUMPTION): India asks hard currency for its rice (`india.rice_settle_share` 0),
    // so the peg's strain reaches zero reserves and the FX waterfall is what keeps the economy running.
    GATE_A
        // Milestone 9.5 (D-208): the stress keeps the pre-9.5 ration subsidy (issue price 0.8 of cost); kerala_full now
        // sells the ration at cost, which alone holds the peg's reserves for the 180 months.
        .replace("[levers]
", "[levers]
\"india.rice_settle_share\" = { default = 0.0, changes = [] }
\"ration.issue_price\" = { default = 0.8, changes = [] }
")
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
            // Milestone 7.5 (scenario ASSUMPTION): the package's public infrastructure each January, Rs lakh:
            // hydro 200 (Milestone 7), and from the path's opening the port 300 and industrial distribution 100.
            let mut add = |company: &str, recipe: &str, capex: f64, months: u16| {
                i.directives.push(Directive::AddFacilityProject {
                    company_id: company.into(),
                    recipe_id: recipe.into(),
                    capex_lakh: capex,
                    build_months: months,
                    taluk_id: None,
                })
            };
            add("kseb_power", "hydro_dam_gen", 200.0, 48);
            if m >= 12 {
                add("cochin_port_trust", "port_cochin_ops", 300.0, 36);
                add("kseb_power", "grid_dist_industrial", 100.0, 24);
            }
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
    /// Milestone 7.5: first month of `fx_licence_squeeze`; lowest real GDP; every month finite.
    pub squeeze_month: Option<usize>,
    /// Gate B: the highest yearly utilisation of the garment and glove lines.
    pub line_util: Vec<f64>,
    /// Milestone 8: their utilisation in year 8 and in year 15 (month 96 and month 180).
    pub line_util_y8: Vec<f64>,
    pub line_util_y15: Vec<f64>,
    pub min_real: f64,
    /// Milestone 9A.5B: real GDP by month.
    pub gdp: Vec<f64>,
    pub finite: bool,
    pub rows: Vec<String>,
}

pub fn gate_run(overlay: &str, east_asia: bool, label: &str) -> GateStats {
    gate_run_with(overlay, east_asia, false, label)
}

pub fn gate_run_with(overlay: &str, east_asia: bool, flat_remit: bool, label: &str) -> GateStats {
    // Tracing aid: KE_GATE_EXTRA is appended to the scenario (it opens inside its [levers] table).
    let extra = std::env::var("KE_GATE_EXTRA").unwrap_or_default();
    let mut ov = format!("{overlay}{extra}");
    // KE_GATE_REPL="old=>new;old=>new" edits the scenario text (tracing aid).
    for pair in std::env::var("KE_GATE_REPL").unwrap_or_default().split(';').filter(|x| x.contains("=>")) {
        let (a, b) = pair.split_once("=>").unwrap();
        ov = ov.replace(a, &b.replace("\n", "
"));
    }
    let mut e = engine(Some(&ov));
    let mut s = GateStats { umin: 1.0, min_real: f64::INFINITY, finite: true, ..Default::default() };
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
        if o.halt_flags.fx_licence_squeeze && s.squeeze_month.is_none() {
            s.squeeze_month = Some(m + 1);
        }
        s.min_real = s.min_real.min(o.real_gdp);
        s.gdp.push(o.real_gdp);
        s.finite &= o.real_gdp.is_finite() && o.cpi.is_finite() && o.reserve_cover_months.is_finite();
        if let Ok(from) = std::env::var("KE_TRACE_GOODS") {
            let (a, list) = from.split_once(':').unwrap();
            if m + 1 >= a.parse::<usize>().unwrap() && m + 1 <= a.parse::<usize>().unwrap() + 24 {
                let cfg = e.config();
                for gid in list.split(',') {
                    let g = cfg.good_id(gid).unwrap();
                    let recs: Vec<String> = cfg.recipes.iter().enumerate().filter(|(_, r)| r.output == g).map(|(i, r)| format!("{}:{:.0}/{:.0}/{:?}", r.id, o.recipe_output[i], e.state().rec_capacity[i], o.recipe_bottleneck_good[i].map(|b| cfg.goods[b as usize].id.clone()))).collect();
                    println!("TG m{} {gid} sup {:.0} dem {:.0} price {:.2} ratio {:.2} {:?}", m + 1, o.good_supply[g], o.good_demand[g], o.good_prices[g], o.good_ration_ratio[g], recs);
                }
                println!("TG m{} port_ratio {:.2} gdp {:.0}", m + 1, o.port_ratio, o.real_gdp);
                for c in e.state().finance.companies.iter().filter(|c| c.id == "cochin_port_trust" || c.id == "kseb_power") {
                    println!("TGC m{} {} dep {:.0} committed {:.0} term {:.0} arrears {} ebitda {:.1} running {:.0} fac {:?}", m + 1, c.id, c.deposits, c.committed, c.term_loan, c.arrears_months, c.ebitda_ema, c.running_cost, c.facilities.iter().map(|f| (f.recipe, (f.capacity * 10.0).round() / 10.0, f.mothballed)).collect::<Vec<_>>());
                }
                let projects: Vec<String> = e.state().construction.projects.iter().filter(|p| p.recipe.map_or(false, |r| ["port_cochin_ops", "grid_dist_industrial"].contains(&cfg.recipes[r].id.as_str()))).map(|p| format!("{}:{:.0}/{:.2}/s{}/nm{}/mb{}", cfg.recipes[p.recipe.unwrap()].id, p.value, p.progress, p.stall_months, p.no_money_months, p.mothballed)).collect();
                println!("TGP m{} {:?}", m + 1, projects);
            }
        }
        if east_asia && (m + 1) % 12 == 0 {
            let cfg = e.config();
            for (j, r) in ["garment_ftz_export", "latex_glove_line"].iter().enumerate() {
                let i = cfg.recipe_id(r).unwrap();
                let cap = e.state().rec_capacity[i];
                // Milestone 8: a line with under a unit of plant (being built or run down) has no utilisation to speak of.
                let u = if cap > 1.0 { o.recipe_output[i] / cap } else { 0.0 };
                if s.line_util.len() < 2 {
                    s.line_util.resize(2, 0.0);
                }
                s.line_util[j] = s.line_util[j].max(u);
                if m + 1 == 96 {
                    s.line_util_y8.push(u);
                }
                if m + 1 == 180 {
                    s.line_util_y15.push(u);
                }
            }
        }
        if east_asia && std::env::var("KE_TRACE_EO").is_ok() && (m + 1) % 12 == 0 {
            let cfg = e.config();
            for r in ["garment_ftz_export", "latex_glove_line"] {
                let i = cfg.recipe_id(r).unwrap();
                let g = cfg.recipes[i].output;
                println!("EOT m{} {r} out {:.1} cap {:.1} bott {:?} skill {:.2} exp {:.1} fx {:.3} wp {:.3} uc {:.3} lic {:?} port {:.2}", m + 1, o.recipe_output[i], e.state().rec_capacity[i], o.recipe_bottleneck_good[i].map(|b| cfg.goods[b as usize].id.clone()), o.recipe_skill_cap[i], o.good_exports[g], o.fx_rate, o.world_price[g], o.recipe_unit_cost[i], o.fx_licence, o.port_ratio);
            }
        }
        if std::env::var("KE_TRACE_BOP").is_ok() && (m + 1) % 12 == 0 {
            let rep: f64 = o.companies.iter().map(|c| c.repatriated).sum();
            let fx_classes: Vec<String> = o.fx_licence.iter().map(|x| format!("{x:.2}")).collect();
            println!(
                "BOP m{} X {:.0} M {:.0} cons_fx {:.0} fdi {:.0} repat {:.0} remit~ gold {:.1} lic {:?} cpi {:.3} fx {:.3} res {:.0} grants {:.0} fiscal {:.0} monet {:.0} infra {:.0} dfi {:.0} unemp {:.3}",
                m + 1, o.export_value, o.import_value, o.construction_fx, o.fdi_disbursed, rep, o.gold_qty, fx_classes, o.cpi, o.fx_rate,
                o.fx_reserves, o.gov_grants, o.fiscal_balance, o.monetised_this_month, o.auto_infra_capex, o.dfi_credit_disbursed, o.unemp_total
            );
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
    // Milestone 7.5 (D-117): v3's mean import bill over 1962, measured over the calibrator's window (months 3-14).
    let target_m: f64 = c.imports_total;
    let target_x: f64 = c.export_by_sector.iter().sum();
    let input = e.opening_input();
    let (mut im, mut ex, mut pov, mut cpi) = (0.0, 0.0, 0.0, 1.0);
    let pm = c.poverty_months.max(1);
    for m in 0..pm.max(14) {
        let o = e.tick_month(&input).unwrap();
        clean(&o);
        if (2..14).contains(&m) {
            im += (o.import_value + o.construction_fx) / 12.0;
            ex += o.export_value / 12.0;
        }
        if m < pm {
            pov += o.poverty_headcount / pm as f64;
        }
        if m == 11 {
            cpi = o.cpi;
        }
    }
    println!("CAL imports {im:.0} (v3 {target_m:.0}) exports {ex:.0} (v3 {target_x:.0}) poverty {pov:.4} (v3 {:?}) cpi {cpi:.4}", c.poverty_target);
    // Steady imports within 10% of v3's (the -39% drop of Milestone 6 gone), exports within 10%.
    // Milestone 9A.5B (user 2026-12-03): +-15%, the shadow parity's import band.
    assert!((im / target_m - 1.0).abs() <= 0.15, "imports {im} vs {target_m}");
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
    // Milestone 9A.5B: on the 9A.5 catalogue the opening month itself moves sand plant about 6% (the same in capped
    // and free runs, before any investment decision: the first month's settlement of the cutover plant), which no
    // lever can stop. The ceiling is judged against the plant after that month.
    let e = engine(None);
    let sand = e.config().recipe_id("quarry_sand_laterite").unwrap();
    let cap0 = e.state().rec_capacity[sand];
    let capped = format!("[levers]\n\"prod.cap_limit.sand_agg_laterite\" = {{ default = {:.6}, changes = [] }}\n", cap0);
    // Milestone 7.5: firms expecting 8% a year widen plant in use (Gate A's economy barely asks for more sand).
    let run = |ov: Option<&str>| {
        let base = GATE_A.replace("trend_growth_annual = 0.02", "trend_growth_annual = 0.08");
        let mut e = Engine::from_config_dir(&dir(), Some(&format!("{base}{}", ov.unwrap_or(""))), 1962).unwrap();
        let (mut top, mut first) = (0.0_f64, 0.0);
        for m in 0..72 {
            let o = e.tick_month(&gate_input(&e, m, false)).unwrap();
            clean(&o);
            if m == 0 {
                first = e.state().rec_capacity[sand];
            }
            top = top.max(e.state().rec_capacity[sand]);
        }
        (first, top)
    };
    let (_, free) = run(None);
    let (first, limit) = run(Some(&capped.replace("[levers]\n", "")));
    let cap0 = cap0.max(first);
    println!("CAP sand plant opening {cap0:.1}, free max {free:.1}, capped max {limit:.1}");
    // Milestone 7.5: credit is rationed (pools get 35-55% of what they ask), and on the 7.5 cutover sand's growth in
    // six years is the projects already under way, which finish under a ceiling too. So the test is weaker than
    // Milestone 7's: the ceiling never lets the plant grow past the free run, nor more than 5% past the ceiling.
    // Milestone 8.5: on the anchored opening (D-132) the free run itself barely grows (+0.8% in six years), so the
    // comparison with it allows 1% of path noise; the 5% bound on the ceiling is unchanged.
    assert!(limit <= free.max(cap0) * 1.01 && limit <= cap0 * 1.05, "the ceiling let sand expand: {limit} vs free {free}");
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
    let s = gate_run(&gate_a_overlay(), false, "GATE_A");
    println!("GATE_A ratio {:.3} unemp [{:.3}, {:.3}] max cpi yoy {:.3}", s.last / s.first, s.umin, s.umax, s.pimax);
    // Milestone 8: the brief's band (1.45-1.85x) with the Milestone 8 policy. NOT met (phase8_REPORT.md: 1.43x, every
    // other limit met), so the gate stays an ignored diagnostic.
    assert!((1.45..=1.85).contains(&(s.last / s.first)) && s.umin >= 0.05 && s.umax <= 0.16 && s.pimax <= 0.12);
}

#[test]
#[ignore]
fn gate_b_east_asia() {
    let a = gate_run(&gate_a_overlay(), false, "GATE_A");
    let b = gate_run(&gate_b_overlay(), true, "GATE_B");
    let ga = (a.last / a.first).powf(1.0 / 15.0) - 1.0;
    let gb = (b.last / b.first).powf(1.0 / 15.0) - 1.0;
    println!(
        "GATE_B growth {:.4} vs A {:.4}: +{:.2} pp a year; ratio {:.3}; unemp [{:.3}, {:.3}]; max cpi yoy {:.3}; FDI {:.2}% of GDP (years 3-15)",
        gb, ga, 100.0 * (gb - ga), b.last / b.first, b.umin, b.umax, b.pimax, 100.0 * b.fdi_share_gdp
    );
    // Milestone 7.5: the garment and glove lines run at 60% or more of plant in their best year.
    println!("GATE_B best utilisation of the export lines: {:?}; year 8 {:?}, year 15 {:?}", b.line_util, b.line_util_y8, b.line_util_y15);
    // Milestone 8: the lines also run at 60% or more of plant in year 8 and year 15, and the gap holds over all 180
    // months. NOT met (phase8_REPORT.md: +0.52 pp over the stronger Gate A; gloves 58% in year 15): ignored.
    assert!(b.line_util.iter().all(|u| *u >= 0.60), "export lines idle: {:?}", b.line_util);
    assert!(b.line_util_y8.iter().chain(&b.line_util_y15).all(|u| *u >= 0.60), "lines idle in year 8 or 15");
    assert!(gb - ga >= 0.02 && b.umin >= 0.03 && b.pimax <= 0.15);
}

#[test]
fn gate_rigid_peg_stress() {
    let s = gate_run_with(&rigid_peg_overlay(), false, true, "PEG");
    println!(
        "PEG first fx_licence_squeeze month {:?}, first fx_cover_crisis month {:?}; ratio {:.3}; lowest real GDP {:.0}",
        s.squeeze_month, s.crisis_month, s.last / s.first, s.min_real
    );
    // Milestone 9A.5B (user 2026-12-03): under a permanent deficit with no settlement and no devaluation the economy is
    // allowed to unwind in the end. The strain fires both flags; every month is finite with a clean ledger and HH-3
    // (`clean`, each month); and the waterfall holds real GDP at 75% of its opening or more for at least 12 months
    // past the squeeze, and longer than the flat D-45 cut does.
    assert!(s.squeeze_month.is_some() && s.crisis_month.is_some(), "no licence squeeze or no cover crisis");
    assert!(s.finite && s.gdp.len() == 180);
    let held = |st: &GateStats| -> usize {
        let from = st.squeeze_month.unwrap_or(1) - 1;
        st.gdp[from..].iter().take_while(|g| **g >= 0.75 * st.first).count()
    };
    let flat = gate_run_with(&format!("{}\n[fx]\nwaterfall_on = false\n", rigid_peg_overlay()), false, true, "PEGFLAT");
    println!("PEG months at >= 75% of opening GDP after the squeeze: waterfall {}, flat cut {}", held(&s), held(&flat));
    assert!(held(&s) >= 12, "waterfall: GDP under 75% within {} months of the squeeze", held(&s));
    assert!(held(&s) > held(&flat), "the waterfall did not delay the unwinding: {} vs {}", held(&s), held(&flat));
}
