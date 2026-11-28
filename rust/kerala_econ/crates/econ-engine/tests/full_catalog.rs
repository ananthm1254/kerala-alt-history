//! The research catalogue `config/kerala_full/`: boot, and the 180-month smoke run with its diagnostic. The other
//! ignored tests are tracing aids used for FULL_CATALOG_DIAGNOSTIC.md (env KE_MONTHS, KE_FROM, KE_GOODS, KE_RECIPES,
//! KE_AT, KE_IDLE select what they print).
//! The diagnostic prints Markdown for `FULL_CATALOG_DIAGNOSTIC.md`:
//! cargo test --release -p econ-engine --test full_catalog -- --ignored --nocapture
use std::path::PathBuf;
use std::time::Instant;

use econ_engine::Engine;
use econ_types::*;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full")
}

fn engine() -> Engine {
    Engine::from_config_dir(&dir(), None, 1962).unwrap()
}

/// Outside flows of the smoke run: the catalogue's opening public payroll and remittances (cells.toml).
fn baseline(e: &Engine) -> MonthlyInput {
    let c = &e.config().cells;
    MonthlyInput {
        public_wage_bill: c.opening_public,
        cell_remittances: c.income_shares.iter().map(|s| s[3] * 100.0).collect(),
        ..Default::default()
    }
}

fn finite(o: &MonthlyOutput) -> bool {
    let scalars = [o.nominal_gdp, o.real_gdp, o.cpi, o.fx_reserves, o.public_debt, o.investment, o.unemp_total];
    let vecs = [&o.good_prices, &o.good_supply, &o.good_demand, &o.good_ration_ratio, &o.recipe_output, &o.taluk_cpi];
    scalars.iter().all(|x| x.is_finite()) && vecs.iter().all(|v| v.iter().all(|x| x.is_finite()))
}

#[test]
fn full_catalog_boots() {
    let e = engine();
    let c = e.config();
    println!(
        "goods {} recipes {} sectors {} archetypes {} divisions {} regions {} taluks {}",
        c.goods.len(), c.recipes.len(), c.sectors.len(), c.construction.archetypes.len(), c.labour.divisions.len(),
        c.world.regions.len(), c.spatial.taluks.len()
    );
}

#[test]
#[ignore]
fn full_catalog_180_month_smoke() {
    let mut e = engine();
    let input = baseline(&e);
    let ng = e.config().goods.len();
    let mut out = Vec::with_capacity(180);
    let mut inv = Vec::with_capacity(180);
    let t0 = Instant::now();
    for _ in 0..180 {
        out.push(e.tick_month(&input).unwrap());
        inv.push(e.state().good_inventory.clone());
    }
    let ms = t0.elapsed().as_secs_f64() * 1e3 / 180.0;
    let (mut ledger, mut hh): (f64, f64) = (0.0, 0.0);
    let mut bad = Vec::new();
    for o in &out {
        ledger = ledger.max(o.ledger_max_row_err);
        hh = hh.max(o.hh_reconciliation_err);
        if !finite(o) {
            bad.push(o.month_idx);
        }
    }
    let months: Vec<usize> = if std::env::var("KE_YEARLY").is_ok() {
        (1..=15).map(|y| 12 * y).chain([1, 126, 132, 138, 150, 162, 174]).collect()
    } else {
        vec![1, 12, 24, 60, 120, 180]
    };
    println!("ms per tick {ms:.2}; max ledger {ledger:.2e}; max HH-3 {hh:.2e}; non-finite months {bad:?}");

    println!("\n| Month | Nom GDP | Real GDP | CPI | FX res | Debt/GDP | Invest | Unemp | Unemp ed | Projects (stalled) | Housing rel | Wage disp | Min CAR |");
    println!("|{}", "---|".repeat(13));
    for &m in &months {
        let o = &out[m - 1];
        let car = o.banks.iter().filter(|b| !b.merged).map(|b| b.car).fold(f64::INFINITY, f64::min);
        println!(
            "| {m} | {:.0} | {:.0} | {:.3} | {:.0} | {:.2} | {:.0} | {:.3} | {:.3} | {} ({}) | {:.3} | {:.3} | {:.3} |",
            o.nominal_gdp, o.real_gdp, o.cpi, o.fx_reserves, o.public_debt / (12.0 * o.nominal_gdp).max(1e-9),
            o.investment, o.unemp_total, o.unemp_ed, o.projects_active, o.projects_stalled, o.housing_rel,
            o.wage_dispersion, car
        );
    }

    // Goods flags: year-1 mean fill below 0.70, year-1 price drift beyond 30%, inventory runaway (x3 of opening
    // or of month 12 by month 180).
    let cfg = e.config();
    let y1 = &out[..12];
    println!("\n| Good | Year-1 fill | Price m12 / base | Price m180 / base | Inventory m12 | Inventory m180 | Flags |");
    println!("|{}", "---|".repeat(7));
    let mut flagged = 0;
    for g in 0..ng {
        let fill = y1.iter().map(|o| o.good_ration_ratio[g]).sum::<f64>() / 12.0;
        let base = cfg.goods[g].base_price;
        let (p12, p180) = (out[11].good_prices[g] / base, out[179].good_prices[g] / base);
        let (i0, i12, i180) = (cfg.goods[g].init_inventory, inv[11][g], inv[179][g]);
        let mut flags = Vec::new();
        if fill < 0.70 {
            flags.push("fill");
        }
        if (p12 - 1.0).abs() > 0.30 {
            flags.push("price");
        }
        if i180 > 3.0 * i0.max(i12).max(1e-6) && i180 > 1.0 {
            flags.push("inventory");
        }
        if !flags.is_empty() {
            flagged += 1;
            println!(
                "| {} | {:.2} | {:.2} | {:.2} | {:.1} | {:.1} | {} |",
                cfg.goods[g].id, fill, p12, p180, i12, i180, flags.join(", ")
            );
        }
    }
    println!("\n{flagged} of {ng} goods flagged");
    assert!(ledger <= 1e-9, "ledger {ledger:e}");
    assert!(hh <= 1e-9, "HH-3 {hh:e}");
    assert!(bad.is_empty(), "non-finite outputs in months {bad:?}");
}

#[test]
#[ignore]
fn full_catalog_first_months() {
    let mut e = engine();
    let input = baseline(&e);
    let cfg = e.config().clone();
    let inc: f64 = cfg.cells.income0.iter().sum();
    println!("opening income {inc:.0} surplus {:.0} public {:.0}", cfg.cells.opening_surplus, cfg.cells.opening_public);
    let cap: f64 = cfg.recipes.iter().map(|r| r.init_capacity * cfg.goods[r.output].base_price).sum();
    println!("capacity value {cap:.0}");
    let n: usize = std::env::var("KE_MONTHS").ok().and_then(|x| x.parse().ok()).unwrap_or(6);
    let show: usize = std::env::var("KE_FROM").ok().and_then(|x| x.parse().ok()).unwrap_or(0);
    for m in 0..n {
        let o = e.tick_month(&input).unwrap();
        if m + 1 < show {
            continue;
        }
        let mut bn = std::collections::BTreeMap::new();
        for b in o.recipe_bottleneck_good.iter().flatten() {
            *bn.entry(cfg.goods[*b as usize].id.clone()).or_insert(0) += 1;
        }
        let outv: f64 = o.recipe_output.iter().zip(&cfg.recipes).map(|(x, r)| x * cfg.goods[r.output].base_price).sum();
        let cons: f64 = o.cell_consumption.iter().sum();
        println!("m{} gdp {:.0} out {:.0} cons {:.0} unemp {:.3} cpi {:.3} bottlenecks {:?}", m + 1, o.nominal_gdp, outv, cons, o.unemp_total, o.cpi, bn);
        let gl = std::env::var("KE_GOODS").unwrap_or_default();
        for id in gl.split(',').filter(|x| !x.is_empty()) {
            let g = cfg.good_id(id).unwrap();
            println!("   {id}: supply {:.2} demand {:.2} imports {:.2} fill {:.2} price {:.2} inv {:.2}", o.good_supply[g], o.good_demand[g], o.good_imports[g], o.good_ration_ratio[g], o.good_prices[g], e.state().good_inventory[g]);
        }
        let rl = std::env::var("KE_RECIPES").unwrap_or_default();
        for id in rl.split(',').filter(|x| !x.is_empty()) {
            let r = cfg.recipes.iter().position(|x| x.id == id).unwrap();
            let bn = o.recipe_bottleneck_good[r].map(|g| cfg.goods[g as usize].id.clone());
            println!("   R {id}: cap {:.1} out {:.1} bottleneck {:?}", e.state().rec_capacity[r], o.recipe_output[r], bn);
        }
        println!("   port_ratio {:.2} port demand {:.2} licence {:?}", o.port_ratio, o.port_trade_demand, o.fx_licence);
        // Idle plant (KE_IDLE=1): recipes under half their capacity and what held them.
        if std::env::var("KE_IDLE").is_ok() {
            for (r, rec) in cfg.recipes.iter().enumerate().filter(|(_, r)| r.init_capacity > 0.0).take(91) {
                let u = o.recipe_output[r] / rec.init_capacity;
                if u < 0.5 {
                    let bn = o.recipe_bottleneck_good[r].map(|g| cfg.goods[g as usize].id.clone());
                    println!("   {} cap {:.2} out {:.2} bottleneck {:?}", rec.id, rec.init_capacity, o.recipe_output[r], bn);
                }
            }
        }
    }
}

#[test]
#[ignore]
fn full_catalog_stages() {
    let e = engine();
    let cfg = e.config();
    for (i, r) in cfg.recipes.iter().enumerate() {
        if !r.lagged_inputs.is_empty() {
            let l: Vec<&str> = r.lagged_inputs.iter().map(|&g| cfg.goods[g].id.as_str()).collect();
            println!("{} stage {} lagged {:?} cap {:.1}", r.id, r.stage, l, e.state().rec_capacity[i]);
        }
    }
    let p = cfg.world.port_good;
    println!("port prev_output {:.1} inv {:.1}", e.state().good_prev_output[p], e.state().good_inventory[p]);
    for id in ["electric_arc_steel", "port_cochin_ops"] {
        let r = cfg.recipes.iter().find(|x| x.id == id).unwrap();
        let ins: Vec<(&str, f64)> = r.essential.iter().map(|x| (cfg.goods[x.good].id.as_str(), x.qty)).collect();
        println!("{id} stage {} essential {:?}", r.stage, ins);
    }
}

#[test]
#[ignore]
fn full_catalog_stalls() {
    let mut e = engine();
    let input = baseline(&e);
    let at: Vec<usize> = std::env::var("KE_AT").unwrap_or("44,46,48,60,72".into()).split(',').filter_map(|x| x.parse().ok()).collect();
    for m in 1..=*at.iter().max().unwrap() {
        let o = e.tick_month(&input).unwrap();
        if !at.contains(&m) {
            continue;
        }
        let cfg = e.config();
        let short: Vec<String> = (0..cfg.goods.len())
            .filter(|&g| o.good_ration_ratio[g] < 0.8)
            .map(|g| format!("{} {:.2}", cfg.goods[g].id, o.good_ration_ratio[g]))
            .collect();
        let tm = cfg.recipes.iter().position(|r| r.id == "textile_mill_1961").unwrap();
        println!("m{m} short {short:?} textile cap {:.1} out {:.1}", e.state().rec_capacity[tm], o.recipe_output[tm]);
        let ps = &e.state().construction.projects;
        let mut by: std::collections::BTreeMap<(u8, &str), (usize, f64, u32)> = Default::default();
        for p in ps.iter().filter(|p| p.stall_months > 0 && !p.mothballed) {
            let k = (p.owner, if p.v_lab < 0.2 { "v_lab<thr" } else { "material" });
            let x = by.entry(k).or_default();
            x.0 += 1;
            x.1 += p.v_lab;
            x.2 = x.2.max(p.stall_months);
        }
        let owners: Vec<usize> = (0..3).map(|o| ps.iter().filter(|p| p.owner == o).count()).collect();
        println!("m{m} projects {} by owner {:?} stalled {:?}", ps.len(), owners,
            by.iter().map(|(k, v)| format!("{k:?}: n {} mean v_lab {:.3} max months {}", v.0, v.1 / v.0 as f64, v.2)).collect::<Vec<_>>());
    }
}

#[test]
#[ignore]
fn full_catalog_pool() {
    let mut e = engine();
    let input = baseline(&e);
    let tm = e.config().recipes.iter().position(|r| r.id == "textile_mill_1961").unwrap();
    for m in 1..=48 {
        let o = e.tick_month(&input).unwrap();
        if m % 6 != 0 && m != 1 {
            continue;
        }
        let c = o.companies.iter().find(|c| c.id == "sme_pool").unwrap();
        let s = e.state().finance.companies.iter().find(|c| c.id == "sme_pool").unwrap();
        let cap: f64 = e.state().rec_capacity.iter().zip(&e.config().recipes).map(|(x, r)| x * e.config().goods[r.output].base_price).sum();
        println!(
            "m{m} pool dep {:.0} committed {:.0} capex {:.0} newterm {:.1} term {:.0} ebitda {:.0} dscr {:.2} | textile cap {:.1} | all cap {:.0} invest {:.0}",
            c.deposits, s.committed, c.capex, c.new_term_loan, c.term_loan, c.ebitda, c.new_loan_dscr, e.state().rec_capacity[tm], cap, o.investment
        );
    }
}

#[test]
#[ignore]
fn full_catalog_textile_projects() {
    let mut e = engine();
    let input = baseline(&e);
    let tm = e.config().recipes.iter().position(|r| r.id == "textile_mill_1961").unwrap();
    let owners: Vec<String> = e.state().finance.companies.iter().filter(|c| c.capacity_of(tm) > 0.0).map(|c| format!("{} {:.1} expand {}", c.id, c.capacity_of(tm), c.can_expand.contains(&tm))).collect();
    println!("owners {owners:?} archetype {:?} build {} dep {} icor {}", e.config().construction.recipe_archetype[tm], e.config().recipes[tm].build_months, e.config().recipes[tm].dep_annual, e.config().recipes[tm].icor);
    for m in 1..=60 {
        let o = e.tick_month(&input).unwrap();
        if m % 12 != 0 && m != 1 {
            continue;
        }
        let ps: Vec<&Project> = e.state().construction.projects.iter().filter(|p| p.recipe == Some(tm)).collect();
        let value: f64 = ps.iter().map(|p| p.value).sum();
        let prog: f64 = ps.iter().map(|p| p.progress).sum::<f64>() / ps.len().max(1) as f64;
        let ue = e.state().finance.util_ema[tm];
        let cfgr = e.config();
        let g = cfgr.recipes[tm].output;
        let margin = o.good_prices[g] - o.recipe_unit_cost[tm];
        let cpu = econ_firms::capital_per_unit(cfgr, tm);
        println!("   price {:.3} unit cost {:.3} margin {:.3} cpu {:.2} profit {:.3} bank rate {:.3} cpi_yoy {:.3}", o.good_prices[g], o.recipe_unit_cost[tm], margin, cpu, margin * 12.0 * ue / cpu, o.bank_rate, o.cpi_yoy);
        println!("m{m} textile projects {} value {:.1} mean progress {:.2} util_ema {:.2} cap {:.1} out {:.1}", ps.len(), value, prog, ue, e.state().rec_capacity[tm], o.recipe_output[tm]);
    }
}

#[test]
#[ignore]
fn full_catalog_replacement_need() {
    let mut e = engine();
    let input = baseline(&e);
    for m in 1..=48 {
        let o = e.tick_month(&input).unwrap();
        if m % 12 != 0 && m != 1 {
            continue;
        }
        let cfg = e.config();
        for (k, c) in e.state().finance.companies.iter().enumerate() {
            let need: f64 = (0..cfg.recipes.len()).map(|r| c.capacity_of(r) * econ_firms::capital_per_unit(cfg, r) * cfg.recipes[r].dep_annual / 12.0).sum();
            let book: f64 = (0..cfg.recipes.len()).map(|r| c.capacity_of(r) * econ_firms::capital_per_unit(cfg, r)).sum();
            let own = econ_firms::own_funds(cfg, c, 0.08);
            println!("m{m} {} replacement need {:.0} book {:.0} capex {:.0} own funds {:.0} deposits {:.0} committed {:.0} new term {:.0}", c.id, need, book, o.companies[k].capex, own, c.deposits, c.committed, o.companies[k].new_term_loan);
        }
    }
}
