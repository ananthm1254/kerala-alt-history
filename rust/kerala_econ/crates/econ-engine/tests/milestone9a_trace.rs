//! Milestone 9A tracing aid (ignored): the first year's demand by use and value added by legacy sector.
use std::path::PathBuf;
use econ_engine::Engine;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full")
}

#[test]
#[ignore]
fn trace_demand_by_use() {
    let ov = std::env::var("KE_OVERLAY").ok();
    let mut e = Engine::from_config_dir(&dir(), ov.as_deref(), 1962).unwrap();
    let input = e.opening_input();
    let cfg = e.config().clone();
    let o = e.tick_month(&input).unwrap();
    println!("USE gdp {:.0} hh_cons {:.0} invest {:.0} constr_spend {:.0} constr_work {:.0} plan {:.0} gov_goods {:.0} exports {:.0} imports {:.0}",
        o.nominal_gdp, o.cell_consumption.iter().sum::<f64>(), o.investment, o.construction_spend, o.construction_real_work, o.plan_purchases, o.gov_goods, o.export_value, o.import_value);
    let mut rows: Vec<(usize, String, f64, f64, f64)> = Vec::new();
    for (g, good) in cfg.goods.iter().enumerate() {
        let leg = cfg.sectors[good.sector.ix()].legacy;
        let v = good.base_price;
        rows.push((leg, good.id.clone(), o.good_supply[g] * v, o.good_demand[g] * v, o.good_imports[g] * v));
    }
    rows.sort_by(|a, b| a.0.cmp(&b.0).then(b.3.total_cmp(&a.3)));
    for r in rows.iter().filter(|r| r.3 > 20.0) {
        println!("GOOD s{:>2} {:<28} supply {:>7.0} demand {:>7.0} imports {:>6.0}", r.0, r.1, r.2, r.3, r.4);
    }
}

#[test]
#[ignore]
fn trace_sol_spread() {
    let mut e = Engine::from_config_dir(&dir(), None, 1962).unwrap();
    let input = e.opening_input();
    let o = e.tick_month(&input).unwrap();
    let st = e.state();
    let mut bins = [0.0; 8];
    let edges = [0.8, 1.2, 1.6, 2.0, 2.5, 3.5, 6.0];
    let mut spend = [0.0; 8];
    for (i, s) in o.cell_sol.iter().enumerate() {
        let b = edges.iter().position(|e| s < e).unwrap_or(7);
        bins[b] += st.hh_persons[i];
        spend[b] += o.cell_consumption[i];
    }
    let p: f64 = bins.iter().sum();
    let c: f64 = spend.iter().sum();
    println!("SOL persons share by SoL bin (<0.8,<1.2,<1.6,<2,<2.5,<3.5,<6,6+): {:?}", bins.map(|x| (x / p * 1000.0).round() / 1000.0));
    println!("SOL spend share by bin: {:?}", spend.map(|x| (x / c * 1000.0).round() / 1000.0));
}

#[test]
#[ignore]
fn trace_cpi_path() {
    let ov = std::env::var("KE_OVERLAY").ok();
    let mut e = Engine::from_config_dir(&dir(), ov.as_deref(), 1962).unwrap();
    let input = e.opening_input();
    let cfg = e.config().clone();
    let first = e.tick_month(&input).unwrap();
    println!("CPI m1 {:.4} ext_int {:.3} rbk_int {:.3} remit {:.3}", first.cpi, first.ext_interest, first.rbk_bond_interest, first.rbk_remit);
    let mut o = first.clone();
    for m in 1..12 {
        o = e.tick_month(&input).unwrap();
        if m % 3 == 2 { println!("CPI m{} {:.4} gdp {:.0} ext_int {:.3} rbk_int {:.3}", m + 1, o.cpi, o.real_gdp, o.ext_interest, o.rbk_bond_interest); }
    }
    let mut v: Vec<(usize, f64)> = (0..cfg.goods.len()).map(|g| (g, o.good_prices[g] / first.good_prices[g].max(1e-12))).collect();
    v.sort_by(|a, b| b.1.total_cmp(&a.1));
    for &(g, r) in v.iter().take(10) {
        println!("PX {:<26} x{:.3} supply {:.1} demand {:.1} imports {:.1}", cfg.goods[g].id, r, o.good_supply[g], o.good_demand[g], o.good_imports[g]);
    }
}

const GATE_A9: &str = "[firms]\ntrend_growth_annual = 0.02\n\
[lever_drift]\n\"prod.tfp.agri\" = 0.006\n\"prod.tfp.mfg\" = 0.007\n\"prod.tfp.services\" = 0.005\n\"prod.tfp.utilities\" = 0.007\n\
[levers]\n\"pub.employment_growth_annual\" = { default = 0.022, changes = [] }\n\"fx.auto_devalue_on\" = { default = 1.0, changes = [] }\n\
\"fx.regime\" = { default = 1.0, changes = [] }\n\"fx.min_rate\" = { default = 0.98, changes = [] }\n\
\"credit.dfi_lakh_pa\" = { default = 2000.0, changes = [] }\n";

#[test]
#[ignore]
fn trace_gate_a_variants() {
    let variants = [
        ("as_is", ""),
        ("no_ext_service", "\"ext_debt.interest_rate\" = { default = 0.0, changes = [] }\n\"ext_debt.amort_years\" = { default = 0.0, changes = [] }\n"),
        ("no_rbk_interest", "\"rbk.bond_interest_on\" = { default = 0.0, changes = [] }\n"),
    ];
    for (name, extra) in variants {
        let ov = format!("{GATE_A9}{extra}");
        let mut e = Engine::from_config_dir(&dir(), Some(&ov), 1962).unwrap();
        let base = e.opening_input();
        let (mut first, mut last, mut pimax, mut umax, mut cover_min) = (0.0, 0.0, 0.0_f64, 0.0_f64, 99.0_f64);
        let (mut remit, mut rbk_int, mut path) = (0.0, 0.0, String::new());
        for m in 0..180usize {
            let k = 1.04_f64.powf(m as f64 / 12.0);
            let i = econ_types::MonthlyInput { public_wage_bill: 0.0, cell_remittances: base.cell_remittances.iter().map(|x| x * k).collect(), ..base.clone() };
            let o = e.tick_month(&i).unwrap();
            if m == 0 { first = o.real_gdp; }
            last = o.real_gdp;
            if m >= 12 { pimax = pimax.max(o.cpi_yoy); cover_min = cover_min.min(o.reserve_cover_months); }
            umax = umax.max(o.unemp_gen);
            remit += o.rbk_remit;
            rbk_int += o.rbk_bond_interest;
            if (m + 1) % 24 == 0 { path += &format!(" y{}:{:.2}/{:.3}", (m + 1) / 12, o.reserve_cover_months, o.cpi_yoy); }
        }
        println!("VAR {name:<16} ratio {:.3} cpi_yoy_max {:.3} unemp_max {:.3} cover_min {:.2} debt_mult {:.3}", last / first, pimax, umax, cover_min, e.state().fiscal.tax_rule_mult);
        println!("VAR {name:<16} remitted {remit:.0} rbk interest {rbk_int:.1}; cover/cpi_yoy{path}");
    }
}

#[test]
#[ignore]
fn trace_licences_first_two_years() {
    let mut e = Engine::from_config_dir(&dir(), None, 1962).unwrap();
    let input = e.opening_input();
    for m in 0..24 {
        let o = e.tick_month(&input).unwrap();
        if m % 3 == 0 {
            println!("LIC m{:>2} cover {:.2} lic {:?} imports {:.0} gdp {:.0}", m + 1, o.reserve_cover_months, o.fx_licence.map(|x| (x * 100.0).round() / 100.0), o.import_value, o.real_gdp);
        }
    }
}

#[test]
#[ignore]
fn trace_replacement_by_sector() {
    let e = Engine::from_config_dir(&dir(), std::env::var("KE_OVERLAY").ok().as_deref(), 1962).unwrap();
    let cfg = e.config();
    let mut by = [0.0; 13];
    let mut rows = Vec::new();
    for (r, rec) in cfg.recipes.iter().enumerate() {
        let v = rec.init_capacity * econ_firms::capital_per_unit(cfg, r) * rec.dep_annual / 12.0;
        let s = cfg.sectors[cfg.goods[rec.output].sector.ix()].legacy;
        by[s] += v;
        if v > 5.0 { rows.push((v, rec.id.clone(), rec.dep_annual, econ_firms::capital_per_unit(cfg, r) * cfg.goods[rec.output].base_price)); }
    }
    rows.sort_by(|a, b| b.0.total_cmp(&a.0));
    for r in rows.iter().take(15) { println!("REPL {:<26} {:>6.1}/mo dep {:.3} K/unit-value {:.2}", r.1, r.0, r.2, r.3); }
    println!("REPL by sector {:?} total {:.0}", by.map(|x| x.round()), by.iter().sum::<f64>());
}
