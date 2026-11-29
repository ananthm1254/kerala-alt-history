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

/// The catalogue, with `KE_OVERLAY` (TOML text) over it when set (tracing aids only; the smoke test sets none).
fn engine() -> Engine {
    let overlay = std::env::var("KE_OVERLAY").ok();
    Engine::from_config_dir(&dir(), overlay.as_deref(), 1962).unwrap()
}

/// Outside flows of the smoke run: the catalogue's opening public payroll and remittances (the cutover's).
fn baseline(e: &Engine) -> MonthlyInput {
    let c = &e.config().cells;
    MonthlyInput {
        public_wage_bill: c.opening_public,
        cell_remittances: c.income_shares.iter().map(|s| s[3] * c.opening_remit).collect(),
        ..Default::default()
    }
}

/// The growing variant of the outside flows (month `m` from 0): the public payroll is indexed by the engine
/// (`public_wage_bill` 0, with `pub.employment_growth_annual` in the overlay) and remittances rise 4% a year.
fn growing(base: &MonthlyInput, m: usize) -> MonthlyInput {
    let k = 1.04_f64.powf(m as f64 / 12.0);
    MonthlyInput {
        public_wage_bill: 0.0,
        cell_remittances: base.cell_remittances.iter().map(|x| x * k).collect(),
        ..base.clone()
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

/// Capacity at base prices (value of a month's full output), Rs lakh.
fn real_cap(e: &Engine) -> f64 {
    let c = e.config();
    e.state().rec_capacity.iter().zip(&c.recipes).map(|(k, r)| k * c.goods[r.output].base_price).sum()
}

/// Bisection aid: `KE_OVERLAY` (TOML text) over the catalogue; prints year-end real GDP, unemployment and CPI.
#[test]
#[ignore]
fn full_catalog_overlay_years() {
    let overlay = std::env::var("KE_OVERLAY").unwrap_or_default();
    let months: usize = std::env::var("KE_MONTHS").ok().and_then(|x| x.parse().ok()).unwrap_or(180);
    let mut e = Engine::from_config_dir(&dir(), Some(&overlay), 1962).unwrap();
    let input = baseline(&e);
    let grow = std::env::var("KE_GROW").is_ok();
    let mut line = String::new();
    for m in 0..months {
        let o = if grow { e.tick_month(&growing(&input, m)).unwrap() } else { e.tick_month(&input).unwrap() };
        if m == 0 || (m + 1) % 12 == 0 {
            let cap: f64 = o.companies.iter().map(|c| c.capacity).sum();
            let cond: f64 = o.companies.iter().map(|c| c.condition * c.capacity).sum::<f64>() / cap.max(1e-9);
            let stalled: usize = o.projects_stalled + o.projects_mothballed;
            line += &format!(" m{}:sav{:.2}/fe{:.0}/{:.0}/{:.2}/{:.2}/fx{:.0}/c{:.1}/x{:.0}/i{:.0}/inv{:.0}/w{:.2}/cap{:.0}/cond{:.3}/st{}/fb{:.0}/mon{:.0}/debt{:.2}/rcap{:.0}", m + 1, o.saving_rate, o.fiscal_expenditure, o.real_gdp, o.unemp_total, o.cpi, o.fx_reserves, o.reserve_cover_months, o.export_value, o.import_value, o.investment, o.wage_index, cap, cond, stalled, o.fiscal_balance, o.monetised_this_month, o.public_debt / (12.0 * o.nominal_gdp).max(1e-9), real_cap(&e));
        }
    }
    println!("YEARS{line}");
}

/// Tracing aid: goods whose fill (supply over demand) is lowest in months 1-`KE_MONTHS`, with imports.
#[test]
#[ignore]
fn full_catalog_trace_fill() {
    let months: usize = std::env::var("KE_MONTHS").ok().and_then(|x| x.parse().ok()).unwrap_or(4);
    let mut e = engine();
    let input = baseline(&e);
    let ids: Vec<String> = e.config().goods.iter().map(|g| g.id.clone()).collect();
    for m in 0..months {
        let o = e.tick_month(&input).unwrap();
        let from: usize = std::env::var("KE_FROM").ok().and_then(|x| x.parse().ok()).unwrap_or(0);
        if m + 1 < from {
            continue;
        }
        let mut v: Vec<(f64, usize)> = (0..ids.len())
            .filter(|&g| o.good_demand[g] > 1e-9)
            .map(|g| (o.good_supply[g] / o.good_demand[g], g))
            .collect();
        v.sort_by(|a, b| a.0.total_cmp(&b.0));
        let s: Vec<String> = v.iter().take(8)
            .map(|&(r, g)| format!("{}:{:.2} d{:.1} im{:.1} inv{:.1}", ids[g], r, o.good_demand[g], o.good_imports[g], e.state().good_inventory[g]))
            .collect();
        println!("m{} gdp {:.0} | {}", m + 1, o.real_gdp, s.join(" | "));
    }
}

/// Tracing aid: the goods named in `KE_GOODS` (comma list), month by month: demand, supply, imports, stock, price.
#[test]
#[ignore]
fn full_catalog_trace_goods() {
    let months: usize = std::env::var("KE_MONTHS").ok().and_then(|x| x.parse().ok()).unwrap_or(4);
    let names = std::env::var("KE_GOODS").unwrap_or_default();
    let mut e = engine();
    let input = baseline(&e);
    let gs: Vec<(String, usize)> =
        names.split(',').filter_map(|n| e.config().good_id(n).map(|g| (n.to_string(), g))).collect();
    let from: usize = std::env::var("KE_FROM").ok().and_then(|x| x.parse().ok()).unwrap_or(0);
    let recs = std::env::var("KE_RECIPES").unwrap_or_default();
    for m in 0..months {
        let o = e.tick_month(&input).unwrap();
        if m + 1 < from {
            continue;
        }
        let s: Vec<String> = gs.iter()
            .map(|(n, g)| format!("{n}: d{:.1} s{:.1} im{:.1} inv{:.1} p{:.2}", o.good_demand[*g], o.good_supply[*g], o.good_imports[*g], e.state().good_inventory[*g], o.good_prices[*g]))
            .collect();
        let bn: Vec<String> = e.config().recipes.iter().enumerate()
            .filter(|(_, r)| recs.is_empty() || recs.split(',').any(|x| x == r.id))
            .filter_map(|(i, r)| o.recipe_bottleneck_good.get(i).copied().flatten().map(|b| format!("{}<{} u{:.2}", r.id, e.config().goods[b as usize].id, e.state().rec_util[i])))
            .take(12).collect();
        println!("m{} | {} | bn {:?}", m + 1, s.join(" | "), bn);
    }
}

/// Tracing aid: the reserve change by flow, months 1-`KE_MONTHS`.
#[test]
#[ignore]
fn full_catalog_trace_bop() {
    let months: usize = std::env::var("KE_MONTHS").ok().and_then(|x| x.parse().ok()).unwrap_or(12);
    let overlay = std::env::var("KE_OVERLAY").unwrap_or_default();
    let mut e = Engine::from_config_dir(&dir(), Some(&overlay), 1962).unwrap();
    let input = baseline(&e);
    let remit: f64 = input.cell_remittances.iter().sum();
    let mut fx0 = e.state().ledger.get(Institution::Rbk, Instrument::Fx);
    let mut gold0 = e.state().finance.gold_qty;
    for m in 0..months {
        let o = e.tick_month(&input).unwrap();
        let rep: f64 = o.companies.iter().map(|c| c.repatriated).sum();
        let d = o.fx_reserves - fx0;
        println!(
            "m{} dFX {:.0} = X {:.0} - M {:.0} + remit {:.0} - repat {:.0} | other {:.0} | gold dq {:.2} invest {:.0} fdi {:.0} fx_rate {:.3}",
            m + 1, d, o.export_value, o.import_value, remit, rep, d - (o.export_value - o.import_value + remit - rep),
            o.gold_qty - gold0, o.investment, o.fdi_disbursed, o.fx_rate
        );
        fx0 = o.fx_reserves;
        gold0 = o.gold_qty;
    }
}

/// Tracing aid: fiscal accounts at year ends.
#[test]
#[ignore]
fn full_catalog_trace_fiscal() {
    let months: usize = std::env::var("KE_MONTHS").ok().and_then(|x| x.parse().ok()).unwrap_or(48);
    let overlay = std::env::var("KE_OVERLAY").unwrap_or_default();
    let mut e = Engine::from_config_dir(&dir(), Some(&overlay), 1962).unwrap();
    let input = baseline(&e);
    for m in 0..months {
        let o = e.tick_month(&input).unwrap();
        if m == 0 || (m + 1) % 12 == 0 {
            println!("m{} rev {:.0} exp {:.0} | pubwage {:.0} plan {:.0} interest {:.0} | nomGDP {:.0} taxmult {:.2} | goods {:.0} procure {:.0} grants {:.0} works {:.0} subs {:.0}",
                m + 1, o.fiscal_revenue, o.fiscal_expenditure, o.public_wage_bill, o.plan_purchases, o.gov_interest, o.nominal_gdp, o.tax_rule_mult, o.gov_goods, o.gov_procurement, o.gov_grants, o.gov_works, o.gov_subsidies);
        }
    }
}

/// Tracing aid: where plant goes — completions, depreciation, mothballed capacity and distress, at year ends.
#[test]
#[ignore]
fn full_catalog_trace_capacity() {
    let months: usize = std::env::var("KE_MONTHS").ok().and_then(|x| x.parse().ok()).unwrap_or(72);
    let overlay = std::env::var("KE_OVERLAY").unwrap_or_default();
    let mut e = Engine::from_config_dir(&dir(), Some(&overlay), 1962).unwrap();
    let input = baseline(&e);
    let (mut defaults, mut restr, mut inv, mut works) = (0.0, 0usize, 0.0, 0.0);
    for m in 0..months {
        let before: f64 = real_cap(&e);
        let o = e.tick_month(&input).unwrap();
        defaults += o.companies.iter().map(|c| c.default_amount).sum::<f64>();
        restr += o.companies.iter().filter(|c| c.restructured).count();
        inv += o.investment / o.cpi;
        works += o.gov_works;
        let _ = before;
        if (m + 1) % 12 == 0 {
            let mb: f64 = o.companies.iter().map(|c| c.mothballed_capacity).sum();
            let wip: f64 = o.companies.iter().map(|c| c.wip).sum();
            let st = e.state();
            let dep: f64 = st.finance.companies.iter().flat_map(|c| &c.facilities).filter(|f| !f.mothballed)
                .map(|f| f.capacity * e.config().recipes[f.recipe].dep_annual / 12.0 * e.config().goods[e.config().recipes[f.recipe].output].base_price).sum();
            let ind: usize = st.construction.projects.iter().filter(|p| p.owner == 0).count();
            println!("y{} rcap {:.0} mothballed {:.0} wip {:.0} dep/mo {:.1} | defaults {:.0} restructured {} real invest {:.0} gov works {:.0} | company projects {} all {}",
                (m + 1) / 12, real_cap(&e), mb, wip, dep, defaults, restr, inv, works, ind, st.construction.projects.len());
            defaults = 0.0; restr = 0; inv = 0.0; works = 0.0;
        }
    }
}

/// Tracing aid: book value, value added and depreciation by recipe at the cutover (largest books first).
#[test]
#[ignore]
fn full_catalog_capital_by_recipe() {
    let e = engine();
    let c = e.config();
    let util = c.engine.init_utilisation;
    let mut rows: Vec<(f64, String)> = Vec::new();
    let (mut kt, mut vat, mut dept) = (0.0, 0.0, 0.0);
    for (i, r) in c.recipes.iter().enumerate() {
        let cap = e.state().rec_capacity[i];
        if cap <= 0.0 { continue; }
        let book = cap * econ_firms::capital_per_unit(c, i);
        let out = cap * if r.mode == econ_config::Mode::SupplyLed { 1.0 } else { util } * c.goods[r.output].base_price;
        let va = out * econ_firms::va_share(c, i);
        kt += book; vat += va; dept += book * r.dep_annual / 12.0;
        rows.push((book, format!("{} book {:.0} K/VA(yr) {:.1} icor {:.1} va {:.2} dep {:.3} build {}", r.id, book, book / (12.0 * va).max(1e-9), r.icor, econ_firms::va_share(c, i), r.dep_annual, r.build_months)));
    }
    rows.sort_by(|a, b| b.0.total_cmp(&a.0));
    for r in rows.iter().take(15) { println!("{}", r.1); }
    println!("TOTAL book {kt:.0} VA/mo {vat:.0} K/VA(yr) {:.2} replacement/mo {dept:.0} ({:.1}% of VA)", kt / (12.0 * vat), 100.0 * dept / vat);
}

/// Tracing aid: one year's plant flows by company in book value: opening and closing book, depreciation, capex.
#[test]
#[ignore]
fn full_catalog_trace_books() {
    let year: usize = std::env::var("KE_YEAR").ok().and_then(|x| x.parse().ok()).unwrap_or(3);
    let overlay = std::env::var("KE_OVERLAY").unwrap_or_default();
    let mut e = Engine::from_config_dir(&dir(), Some(&overlay), 1962).unwrap();
    let input = baseline(&e);
    let book = |e: &Engine| -> Vec<f64> {
        let c = e.config();
        e.state().finance.companies.iter().map(|co| co.facilities.iter().filter(|f| !f.mothballed)
            .map(|f| f.capacity * econ_firms::capital_per_unit(c, f.recipe)).sum()).collect()
    };
    let wipv = |e: &Engine| -> Vec<f64> {
        let c = e.config();
        e.state().finance.companies.iter().map(|co| co.facilities.iter()
            .map(|f| f.wip.iter().sum::<f64>() * econ_firms::capital_per_unit(c, f.recipe)).sum()).collect()
    };
    for _ in 0..(year - 1) * 12 { e.tick_month(&input).unwrap(); }
    let (b0, w0) = (book(&e), wipv(&e));
    let n = b0.len();
    let (mut dep, mut capex) = (vec![0.0; n], vec![0.0; n]);
    for _ in 0..12 {
        let c = e.config().clone();
        for (k, co) in e.state().finance.companies.iter().enumerate() {
            dep[k] += co.facilities.iter().filter(|f| !f.mothballed)
                .map(|f| f.capacity * econ_firms::capital_per_unit(&c, f.recipe) * c.recipes[f.recipe].dep_annual / 12.0).sum::<f64>();
        }
        let o = e.tick_month(&input).unwrap();
        for k in 0..n { capex[k] += o.companies[k].capex / o.cpi; }
    }
    let (b1, w1) = (book(&e), wipv(&e));
    let ids: Vec<String> = e.state().finance.companies.iter().map(|c| c.id.clone()).collect();
    for k in 0..n {
        println!("{:<24} book {:>7.0} -> {:>7.0} (d {:>6.0}) wip {:>5.0}->{:>5.0} dep {:>5.0} real capex {:>5.0} added {:>6.0}",
            ids[k], b0[k], b1[k], b1[k] - b0[k], w0[k], w1[k], dep[k], capex[k], b1[k] - b0[k] + dep[k]);
    }
}

/// Tracing aid (D-88): machinery FX of investment over the first `KE_MONTHS` months, as a share of nominal GDP:
/// direct turnkey payments plus market imports of capital machinery and electricals.
#[test]
#[ignore]
fn full_catalog_trace_capex_fx() {
    let months: usize = std::env::var("KE_MONTHS").ok().and_then(|x| x.parse().ok()).unwrap_or(12);
    let mut e = engine();
    let input = baseline(&e);
    let g = |n: &str| e.config().good_id(n).unwrap();
    let (cm, el) = (g("capital_machinery"), g("electricals_cables"));
    let (mut direct, mut market, mut gdp) = (0.0, 0.0, 0.0);
    for _ in 0..months {
        let o = e.tick_month(&input).unwrap();
        direct += o.construction_fx;
        market += o.good_imports[cm] * o.good_prices[cm] + o.good_imports[el] * o.good_prices[el];
        gdp += o.nominal_gdp;
    }
    println!("CAPEXFX direct {:.2}% market {:.2}% total {:.2}% of GDP", 100.0 * direct / gdp, 100.0 * market / gdp, 100.0 * (direct + market) / gdp);
}

/// Tracing aid (Milestone 6): month-1 imports by good against the calibrated Armington share of demand.
#[test]
#[ignore]
fn full_catalog_trace_imports() {
    let mut e = engine();
    let input = baseline(&e);
    let o = e.tick_month(&input).unwrap();
    let cfg = e.config();
    let mut v: Vec<(f64, String)> = (0..cfg.goods.len())
        .filter(|&g| cfg.goods[g].importable)
        .map(|g| {
            let want = o.good_demand[g] * cfg.goods[g].armington_share0 * cfg.goods[g].base_price;
            let got = o.good_imports[g] * o.good_prices[g];
            (want - got, format!("{} want {:.1} got {:.1} share {:.2} supply {:.1} demand {:.1} cal_use {:.1} exp {:.1} inv0 {:.1}", cfg.goods[g].id, want, got, cfg.goods[g].armington_share0, o.good_supply[g], o.good_demand[g], cfg.goods[g].init_sales, o.good_exports[g], cfg.goods[g].init_inventory))
        })
        .collect();
    v.sort_by(|a, b| b.0.abs().total_cmp(&a.0.abs()));
    for (_, s) in v.iter().take(12) {
        println!("IMP {s}");
    }
    println!("IMP licence {:?} cover {:.1}", o.fx_licence, o.reserve_cover_months);
}

/// Tracing aid (Milestone 6): CPI, wage index, GDP, imports and unemployment month by month, then the goods whose
/// prices moved most by month `KE_MONTHS` (default 12).
#[test]
#[ignore]
fn full_catalog_trace_drift() {
    let months: usize = std::env::var("KE_MONTHS").ok().and_then(|x| x.parse().ok()).unwrap_or(12);
    let mut e = engine();
    let input = baseline(&e);
    let mut last = None;
    let grow = std::env::var("KE_GROW").is_ok();
    for m in 0..months {
        let o = if grow { e.tick_month(&growing(&input, m)).unwrap() } else { e.tick_month(&input).unwrap() };
        println!("DRIFT m{} cpi {:.4} w {:.4} gdp {:.0} rgdp {:.0} imp {:.0} exp {:.0} u {:.3} fx {:.0} inv {:.0} rho {:.2?} pay {:.0} hsg {:.3} rent {:.3}", m + 1, o.cpi, o.wage_index, o.nominal_gdp, o.real_gdp, o.import_value, o.export_value, o.unemp_total, o.fx_reserves, o.investment, o.labour_rho.iter().map(|x| (x * 100.0).round() / 100.0).collect::<Vec<_>>(), o.public_wage_bill, o.housing_rel, o.rent_price);
        last = Some(o);
    }
    let o = last.unwrap();
    let cfg = e.config();
    let mut v: Vec<(f64, usize)> = (0..cfg.goods.len()).map(|g| (o.good_prices[g] / cfg.goods[g].base_price, g)).collect();
    v.sort_by(|a, b| b.0.total_cmp(&a.0));
    for &(p, g) in v.iter().take(8).chain(v.iter().rev().take(4)) {
        println!("PRICE {} {:.3} supply {:.1} demand {:.1} imp {:.1}", cfg.goods[g].id, p, o.good_supply[g], o.good_demand[g], o.good_imports[g]);
    }
}

/// Tracing aid (Milestone 6): goods whose import value fell most between month 1 and month `KE_MONTHS` (12).
#[test]
#[ignore]
fn full_catalog_trace_import_drift() {
    let months: usize = std::env::var("KE_MONTHS").ok().and_then(|x| x.parse().ok()).unwrap_or(12);
    let mut e = engine();
    let input = baseline(&e);
    let first = e.tick_month(&input).unwrap();
    let mut o = first.clone();
    for _ in 1..months {
        o = e.tick_month(&input).unwrap();
    }
    let cfg = e.config();
    let mut v: Vec<(f64, usize)> = (0..cfg.goods.len())
        .map(|g| (o.good_imports[g] * o.good_prices[g] - first.good_imports[g] * first.good_prices[g], g))
        .collect();
    v.sort_by(|a, b| a.0.total_cmp(&b.0));
    for &(d, g) in v.iter().take(10) {
        println!("IMPD {} d {:.1} m1 {:.1} mN {:.1} demand {:.1}/{:.1} supply {:.1} home_out? a0 {:.2}", cfg.goods[g].id, d, first.good_imports[g], o.good_imports[g], first.good_demand[g], o.good_demand[g], o.good_supply[g], cfg.goods[g].armington_share0);
    }
}

/// Tracing aid (Milestone 6): recipes whose capacity fell most between months `KE_FROM` (100) and `KE_MONTHS`
/// (125), and the goods worst filled at the end.
#[test]
#[ignore]
fn full_catalog_trace_crunch() {
    let to: usize = std::env::var("KE_MONTHS").ok().and_then(|x| x.parse().ok()).unwrap_or(125);
    let from: usize = std::env::var("KE_FROM").ok().and_then(|x| x.parse().ok()).unwrap_or(100);
    let mut e = engine();
    let input = baseline(&e);
    let mut cap0 = Vec::new();
    let mut o = None;
    for m in 0..to {
        o = Some(e.tick_month(&input).unwrap());
        if m + 1 == from {
            cap0 = e.state().rec_capacity.clone();
        }
    }
    let o = o.unwrap();
    let cfg = e.config();
    let cap1 = &e.state().rec_capacity;
    let mut v: Vec<(f64, usize)> = (0..cfg.recipes.len()).map(|r| (cap1[r] / cap0[r].max(1e-9) - 1.0, r)).filter(|x| cap0[x.1] > 1e-6).collect();
    v.sort_by(|a, b| a.0.total_cmp(&b.0));
    for &(d, r) in v.iter().take(8) {
        println!("CRUNCH {} {:+.3} cap {:.1} -> {:.1} out {:.1} bottleneck {:?}", cfg.recipes[r].id, d, cap0[r], cap1[r], o.recipe_output[r], o.recipe_bottleneck_good[r].map(|g| cfg.goods[g as usize].id.clone()));
    }
    let mut f: Vec<(f64, usize)> = (0..cfg.goods.len()).filter(|&g| o.good_demand[g] > 1.0).map(|g| (o.good_supply[g] / o.good_demand[g], g)).collect();
    f.sort_by(|a, b| a.0.total_cmp(&b.0));
    for &(x, g) in f.iter().take(6) {
        println!("FILL {} {:.2} price {:.2}", cfg.goods[g].id, x, o.good_prices[g]);
    }
}

/// Tracing aid (Milestone 6): the construction projects of company `KE_COMPANY` after `KE_MONTHS` months.
#[test]
#[ignore]
fn full_catalog_trace_projects() {
    let months: usize = std::env::var("KE_MONTHS").ok().and_then(|x| x.parse().ok()).unwrap_or(60);
    let who = std::env::var("KE_COMPANY").unwrap_or("trade_logistics_pool".into());
    let mut e = engine();
    let input = baseline(&e);
    for _ in 0..months {
        e.tick_month(&input).unwrap();
    }
    let cfg = e.config();
    let k = e.state().finance.companies.iter().position(|c| c.id == who).unwrap();
    let ps: Vec<_> = e.state().construction.projects.iter().filter(|p| p.owner == 0 && p.company == k).collect();
    let (n, value, spent): (usize, f64, f64) = (ps.len(), ps.iter().map(|p| p.value).sum(), ps.iter().map(|p| p.spent).sum());
    let stalled = ps.iter().filter(|p| p.stall_months > 0).count();
    let mothballed = ps.iter().filter(|p| p.mothballed).count();
    println!("PROJ {who}: {n} projects value {value:.0} spent {spent:.0} stalled {stalled} mothballed {mothballed}");
    let mut by: std::collections::BTreeMap<String, (usize, f64, f64)> = Default::default();
    for p in &ps {
        let key = p.recipe.map(|r| cfg.recipes[r].id.clone()).unwrap_or_default();
        let x = by.entry(key).or_default();
        x.0 += 1;
        x.1 += p.value;
        x.2 += p.spent;
    }
    println!("PROJ by recipe {by:.1?}");
    let c = &e.state().finance.companies[k];
    for f in &c.facilities {
        println!("PROJ fac {} cap {:.1}", cfg.recipes[f.recipe].id, f.capacity);
    }
    for p in ps.iter().take(0) {
        println!("PROJ  {} {:?} value {:.1} spent {:.1} progress {:.2} months {} v {:.2} v_lab {:.2} fill {:.2}", cfg.construction.archetypes[p.archetype].id, p.recipe.map(|r| cfg.recipes[r].id.clone()), p.value, p.spent, p.progress, p.months, p.v, p.v_lab, p.last_fill);
    }
}

/// Tracing aid (Milestone 6): labour by division every 12 months: labour force, unemployed, informal, formal,
/// construction employment and the fill ratio rho.
#[test]
#[ignore]
fn full_catalog_trace_labour() {
    let months: usize = std::env::var("KE_MONTHS").ok().and_then(|x| x.parse().ok()).unwrap_or(120);
    let mut e = engine();
    let input = baseline(&e);
    for m in 0..months {
        e.tick_month(&input).unwrap();
        if (m + 1) % 24 == 0 || m + 1 == months {
            let ls = &e.state().labour;
            let d = |k: usize| format!("{:.0}/{:.0}/{:.0}/{:.0}/{:.0}/{:.2}", ls.lf[k] / 1e3, ls.unemployed[k] / 1e3, ls.informal[k] / 1e3, ls.emp_formal[k] / 1e3, ls.emp_construction[k] / 1e3, ls.rho[k]);
            println!("LAB m{} trades {} headload {} agri {}", m + 1, d(3), d(1), d(0));
        }
    }
}

/// Tracing aid (Milestone 6): construction projects by archetype and owner at months 96 and `KE_MONTHS` (118).
#[test]
#[ignore]
fn full_catalog_trace_construction() {
    let months: usize = std::env::var("KE_MONTHS").ok().and_then(|x| x.parse().ok()).unwrap_or(118);
    let mut e = engine();
    let input = baseline(&e);
    for m in 0..months {
        let o = e.tick_month(&input).unwrap();
        if m + 1 == 96 || m + 1 == months {
            let cfg = e.config();
            let mut by: std::collections::BTreeMap<(String, u8), (usize, f64)> = Default::default();
            for p in e.state().construction.projects.iter().filter(|p| !p.mothballed) {
                let x = by.entry((cfg.construction.archetypes[p.archetype].id.clone(), p.owner)).or_default();
                x.0 += 1;
                x.1 += p.value / p.months as f64;
            }
            println!("CONS m{} spend {:.0} real {:.0} housing {:.3} rent {:.3} {:?}", m + 1, o.construction_spend, o.construction_real_work, o.housing_rel, o.rent_price, by.iter().map(|(k, v)| format!("{}/{}:{}:{:.0}", k.0, k.1, v.0, v.1)).collect::<Vec<_>>());
        }
    }
}
