//! Milestone 7 tracing aids (ignored): imports by FX group month by month on the real cutover.
use std::path::PathBuf;
use econ_engine::Engine;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full")
}

#[test]
#[ignore]
fn trace_import_groups() {
    let ov = std::env::var("KE_OVERLAY").ok();
    let mut e = Engine::from_config_dir(&dir(), ov.as_deref(), 1962).unwrap();
    let input = e.opening_input();
    let cfg = e.config().clone();
    let grp = |g: usize| -> usize {
        let good = &cfg.goods[g];
        match good.fx_class { 0 => 0, 1 => if good.energy { 1 } else { 2 }, 2 => 3, _ => 4 }
    };
    for m in 0..36 {
        let o = e.tick_month(&input).unwrap();
        let mut v = [0.0; 5];
        let mut h = [0.0; 5];
        for g in 0..cfg.goods.len() {
            v[grp(g)] += o.good_imports[g] * cfg.goods[g].base_price;
            h[grp(g)] += (o.good_demand[g] - o.good_exports[g]).max(0.0) * cfg.goods[g].base_price;
        }
        println!("IMP m{:>2} total {:>6.0} val {:>6.0} groups {:?} homeuse {:?} gdp {:.0} cpi {:.3} res {:.0}", m + 1, o.import_value, v.iter().sum::<f64>(),
            v.map(|x| x.round()), h.map(|x| x.round()), o.real_gdp, o.cpi, o.fx_reserves);
    }
    // top importables by drop month1 -> month 12 printed elsewhere
}

#[test]
#[ignore]
fn trace_import_drop_goods() {
    let ov = std::env::var("KE_OVERLAY").ok();
    let mut e = Engine::from_config_dir(&dir(), ov.as_deref(), 1962).unwrap();
    let input = e.opening_input();
    let cfg = e.config().clone();
    let ng = cfg.goods.len();
    let first = e.tick_month(&input).unwrap();
    let inv1 = e.state().good_inventory.clone();
    let mut last = first.clone();
    for _ in 1..12 { last = e.tick_month(&input).unwrap(); }
    let mut v: Vec<(usize, f64)> = (0..ng).map(|g| (g, (first.good_imports[g] - last.good_imports[g]) * cfg.goods[g].base_price)).collect();
    v.sort_by(|a, b| b.1.total_cmp(&a.1));
    for &(g, d) in v.iter().take(15) {
        let good = &cfg.goods[g];
        println!("DROP {:<28} drop {:>6.1} imp {:>7.2}->{:>7.2} dem {:>7.2}->{:>7.2} out {:>7.2}->{:>7.2} inv {:>7.2}->{:>7.2} a0 {:.3} price {:.3} cls {}",
            good.id, d, first.good_imports[g], last.good_imports[g], first.good_demand[g], last.good_demand[g],
            first.good_supply[g], last.good_supply[g], inv1[g], e.state().good_inventory[g], good.armington_share0, e.state().good_price[g] / good.base_price, good.fx_class);
    }
}

#[test]
#[ignore]
fn trace_sector_va() {
    let ov = std::env::var("KE_OVERLAY").ok();
    let mut e = Engine::from_config_dir(&dir(), ov.as_deref(), 1962).unwrap();
    let input = e.opening_input();
    let cfg = e.config().clone();
    let mut va = [0.0; 13];
    let mut n = 0.0;
    let mut cons_va = 0.0;
    let mut pubw = 0.0;
    for _ in 0..12 {
        let o = e.tick_month(&input).unwrap();
        n += 1.0;
        for (i, r) in cfg.recipes.iter().enumerate() {
            let mut unit = cfg.goods[r.output].base_price;
            for x in &r.essential { unit -= x.qty * cfg.goods[x.good].base_price; }
            for g in &r.ces { let t: f64 = g.items.iter().map(|x| x.1).sum(); for &(good, a) in &g.items { unit -= g.qty * a / t * cfg.goods[good].base_price; } }
            va[cfg.sectors[cfg.goods[r.output].sector.ix()].legacy] += o.recipe_output[i] * unit;
        }
        cons_va += o.construction_real_work;
        pubw += input.public_wage_bill;
        if n == 1.0 { println!("SVA m1 gdp {:.0} nominal {:.0}", o.real_gdp, o.nominal_gdp); }
    }
    let t = &cfg.cutover.va_by_sector;
    for s in 0..13 { println!("SVA sector {s:>2} rust {:>7.0} v3 {:>7.0}", va[s] / n, t.get(s).copied().unwrap_or(0.0)); }
    println!("SVA total rust {:.0} v3 {:.0}; construction real work {:.0}/mo; public wage {:.0}", va.iter().sum::<f64>() / n, t.iter().sum::<f64>(), cons_va / n, pubw / n);
}

#[test]
#[ignore]
fn trace_recipe_va_share() {
    let e = Engine::from_config_dir(&dir(), None, 1962).unwrap();
    let cfg = e.config();
    let mut rows = Vec::new();
    for (i, r) in cfg.recipes.iter().enumerate() {
        let p = cfg.goods[r.output].base_price;
        let mut inp = 0.0;
        for x in &r.essential { inp += x.qty * cfg.goods[x.good].base_price; }
        for g in &r.ces { let t: f64 = g.items.iter().map(|x| x.1).sum(); for &(good, a) in &g.items { inp += g.qty * a / t * cfg.goods[good].base_price; } }
        let out = r.init_capacity * 0.8 * p;
        if out > 1.0 { rows.push((cfg.sectors[cfg.goods[r.output].sector.ix()].legacy, r.id.clone(), out, 1.0 - inp / p, r.wage_per_unit / p, r.markup / (1.0 + r.markup))); }
        let _ = i;
    }
    rows.sort_by(|a, b| a.0.cmp(&b.0).then(b.2.total_cmp(&a.2)));
    for r in rows { println!("RVA s{:>2} {:<28} out {:>7.0} va {:.2} lab {:.2} margin {:.2}", r.0, r.1, r.2, r.3, r.4, r.5); }
}

#[test]
#[ignore]
fn trace_quarry_modes() {
    let e = Engine::from_config_dir(&dir(), None, 1962).unwrap();
    let cfg = e.config();
    for r in &cfg.recipes {
        if ["quarry_limestone", "quarry_sand_laterite", "clay_kaolin_mining"].contains(&r.id.as_str()) {
            let owners: Vec<String> = cfg.companies.iter().filter(|c| c.can_expand_recipes.contains(&r.id)).map(|c| c.id.clone()).collect();
            println!("QM {} mode {:?} cap {:.2} umax {:.2} build {} expand {:?}", r.id, r.mode, r.init_capacity, r.umax, r.build_months, owners);
        }
    }
}

const GATE_A_T: &str = "[firms]\ntrend_growth_annual = 0.02\n\
[lever_drift]\n\"prod.tfp.agri\" = 0.02\n\"prod.tfp.mfg\" = 0.02\n\"prod.tfp.services\" = 0.015\n\"prod.tfp.utilities\" = 0.02\n\
[levers]\n\"pub.employment_growth_annual\" = { default = 0.022, changes = [] }\n\"fx.auto_devalue_on\" = { default = 1.0, changes = [] }\n";

#[test]
#[ignore]
fn trace_gate_a_drivers() {
    let extra = std::env::var("KE_OVERLAY").unwrap_or_default();
    let ov = format!("{GATE_A_T}{extra}");
    let mut e = Engine::from_config_dir(&dir(), Some(&ov), 1962).unwrap();
    let cfg = e.config().clone();
    let base = e.opening_input();
    let mut p0 = vec![0.0; cfg.goods.len()];
    for m in 0..180usize {
        let k = 1.04_f64.powf(m as f64 / 12.0);
        let i = econ_types::MonthlyInput { public_wage_bill: 0.0, cell_remittances: base.cell_remittances.iter().map(|x| x * k).collect(), ..base.clone() };
        let o = e.tick_month(&i).unwrap();
        if m == 0 { p0 = o.good_prices.clone(); }
        if m == 0 || (m + 1) % 12 == 0 {
            let util: f64 = o.sector_util.iter().sum::<f64>() / 13.0;
            let loans: f64 = e.state().finance.companies.iter().map(|c| c.wc_loan + c.term_loan).sum();
            println!("DRV m{:>3} gdp {:>5.0} cpi {:.3} inv {:>5.0} cons {:>5.0} work {:>5.0} cfx {:>4.0} wage {:.3} ugen {:.3} ued {:.3} util {:.3} loans {:>6.0} plan {:>5.0} pub {:>4.0} fbal {:>6.0} ster {:>5.0} imp {:>5.0} exp {:>5.0} cover {:.1} lic {:?}",
                m + 1, o.real_gdp, o.cpi, o.investment, o.construction_spend, o.construction_real_work, o.construction_fx, o.wage_index, o.unemp_gen, o.unemp_ed, util, loans, o.plan_purchases, o.public_wage_bill, o.fiscal_balance, o.sterilised, o.import_value, o.export_value, o.reserve_cover_months, o.fx_licence.map(|x| (x * 100.0).round() / 100.0));
            let mut v: Vec<(usize, f64)> = (0..cfg.goods.len()).map(|g| (g, o.good_prices[g] / p0[g].max(1e-12))).collect();
            v.sort_by(|a, b| b.1.total_cmp(&a.1));
            let top: Vec<String> = v.iter().take(6).map(|(g, r)| format!("{} {:.2}", cfg.goods[*g].id, r)).collect();
            println!("DRV      top prices {}", top.join(", "));
            let lf: f64 = o.labour_force.iter().sum(); let fo: f64 = o.labour_formal.iter().sum(); let pu: f64 = o.labour_public.iter().sum(); let inf: f64 = o.labour_informal.iter().sum();
            let crew: f64 = o.construction_crew_demand.iter().sum();
            println!("DRV      labour lf {:.0} formal {:.0} public {:.0} informal {:.0} crew {:.0} tfp {:.3} rho {:?}", lf, fo, pu, inf, crew, o.tfp_mean, o.labour_rho.iter().map(|x| (x * 100.0).round() / 100.0).collect::<Vec<_>>());
            println!("DRV      sector prices {:?} util {:?}", o.sector_price.map(|x| (x * 100.0).round() / 100.0), o.sector_util.map(|x| (x * 100.0).round() / 100.0));
        }
    }
}

#[test]
#[ignore]
fn trace_gate_a_invest_mix() {
    let extra = std::env::var("KE_OVERLAY").unwrap_or_default();
    let ov = format!("{GATE_A_T}{extra}");
    let mut e = Engine::from_config_dir(&dir(), Some(&ov), 1962).unwrap();
    let cfg = e.config().clone();
    let base = e.opening_input();
    let mut acc = [0.0; 3];
    for m in 0..180usize {
        let k = 1.04_f64.powf(m as f64 / 12.0);
        let i = econ_types::MonthlyInput { public_wage_bill: 0.0, cell_remittances: base.cell_remittances.iter().map(|x| x * k).collect(), ..base.clone() };
        let o = e.tick_month(&i).unwrap();
        // New project value started (committed) by owner this month: value of projects with progress near 0.
        for p in &e.state().construction.projects { if p.progress <= 1e-9 || p.months == 0 { } let _ = p; }
        let mut by = [0.0; 3];
        for p in &e.state().construction.projects { by[p.owner.min(2) as usize] += p.value / p.months.max(1) as f64; }
        for j in 0..3 { acc[j] += by[j]; }
        if (m + 1) % 12 == 0 {
            let ind: Vec<String> = {
                let mut v: Vec<(String, f64)> = Vec::new();
                for p in &e.state().construction.projects { if p.owner == 0 { let id = p.recipe.map(|r| cfg.recipes[r].id.clone()).unwrap_or("-".into()); if let Some(x) = v.iter_mut().find(|x| x.0 == id) { x.1 += p.value / p.months.max(1) as f64 } else { v.push((id, p.value / p.months.max(1) as f64)) } } }
                v.sort_by(|a, b| b.1.total_cmp(&a.1)); v.iter().take(6).map(|x| format!("{} {:.0}", x.0, x.1)).collect()
            };
            println!("MIX y{:>2} pipeline/mo firm {:>5.0} gov {:>5.0} hh {:>5.0} | inv {:.0} gdp {:.0} | top firm {}", (m + 1) / 12, acc[0] / 12.0, acc[1] / 12.0, acc[2] / 12.0, o.investment, o.nominal_gdp, ind.join(", "));
            acc = [0.0; 3];
        }
    }
}

#[test]
#[ignore]
fn trace_gate_a_works() {
    let extra = std::env::var("KE_OVERLAY").unwrap_or_default();
    let ov = format!("{GATE_A_T}{extra}");
    let mut e = Engine::from_config_dir(&dir(), Some(&ov), 1962).unwrap();
    let cfg = e.config().clone();
    let base = e.opening_input();
    let from: usize = std::env::var("KE_FROM").ok().and_then(|x| x.parse().ok()).unwrap_or(130);
    for m in 0..180usize {
        let k = 1.04_f64.powf(m as f64 / 12.0);
        let i = econ_types::MonthlyInput { public_wage_bill: 0.0, cell_remittances: base.cell_remittances.iter().map(|x| x * k).collect(), ..base.clone() };
        let o = e.tick_month(&i).unwrap();
        if m + 1 >= from && m + 1 <= from + 30 {
            let bom = ["cement", "basic_steel", "bricks_tiles_glass", "timber_bamboo", "sand_agg_laterite", "electricals_cables", "capital_machinery", "freight_logistics", "electricity_ind", "fabricated_metals"];
            let unmet: Vec<String> = { let mut v: Vec<(usize, f64)> = (0..cfg.goods.len()).filter(|&g| bom.contains(&cfg.goods[g].id.as_str()) || o.good_demand[g] > 1.0).map(|g| (g, o.good_supply[g] / o.good_demand[g].max(1e-9))).collect(); v.sort_by(|a, b| a.1.total_cmp(&b.1)); v.iter().take(5).map(|(g, u)| format!("{} {:.2}", cfg.goods[*g].id, u)).collect() };
            println!("WRK m{:>3} work {:>5.0} fill {:.3} active {} stalled {} moth {} scrapped {} ugen {:.3} crew {:?} | unmet {}", m + 1, o.construction_real_work, o.construction_material_fill, o.projects_active, o.projects_stalled, o.projects_mothballed, o.projects_scrapped, o.unemp_gen, o.construction_crew_demand.iter().map(|x| x.round()).collect::<Vec<_>>(), unmet.join(", "));
        }
    }
}

#[test]
#[ignore]
fn trace_gate_a_exports() {
    let extra = std::env::var("KE_OVERLAY").unwrap_or_default();
    let ov = format!("{GATE_A_T}{extra}");
    let mut e = Engine::from_config_dir(&dir(), Some(&ov), 1962).unwrap();
    let cfg = e.config().clone();
    let base = e.opening_input();
    let mut snaps = Vec::new();
    for m in 0..180usize {
        let k = 1.04_f64.powf(m as f64 / 12.0);
        let i = econ_types::MonthlyInput { public_wage_bill: 0.0, cell_remittances: base.cell_remittances.iter().map(|x| x * k).collect(), ..base.clone() };
        let o = e.tick_month(&i).unwrap();
        if [11usize, 59, 119, 143, 167, 179].contains(&m) { snaps.push((m + 1, o.clone(), e.state().good_price.clone(), e.state().world.fx_rate)); }
    }
    let ng = cfg.goods.len();
    let mut idx: Vec<usize> = (0..ng).filter(|&g| cfg.goods[g].exportable).collect();
    idx.sort_by(|&a, &b| (snaps[2].1.good_exports[b] * cfg.goods[b].base_price).total_cmp(&(snaps[2].1.good_exports[a] * cfg.goods[a].base_price)));
    for &g in idx.iter().take(12) {
        let row: Vec<String> = snaps.iter().map(|(m, o, p, _)| format!("m{} x {:.0} q {:.0} p {:.2}", m, o.good_exports[g] * cfg.goods[g].base_price, o.good_supply[g], p[g] / cfg.goods[g].base_price)).collect();
        println!("EXP {:<24} {}", cfg.goods[g].id, row.join(" | "));
    }
    let fx: Vec<String> = snaps.iter().map(|(m, o, _, fx)| format!("m{} fx {:.3} wp0 {:.2}", m, fx, o.world_price.first().copied().unwrap_or(0.0))).collect();
    println!("EXP fx {}", fx.join(" | "));
}

#[test]
#[ignore]
fn trace_gate_a_quarry() {
    let extra = std::env::var("KE_OVERLAY").unwrap_or_default();
    let ov = format!("{GATE_A_T}{extra}");
    let mut e = Engine::from_config_dir(&dir(), Some(&ov), 1962).unwrap();
    let cfg = e.config().clone();
    let base = e.opening_input();
    let rs: Vec<usize> = ["quarry_sand_laterite", "const_rural_housing", "freight_road_rail"].iter().map(|r| cfg.recipe_id(r).unwrap()).collect();
    for m in 0..132usize {
        let k = 1.04_f64.powf(m as f64 / 12.0);
        let i = econ_types::MonthlyInput { public_wage_bill: 0.0, cell_remittances: base.cell_remittances.iter().map(|x| x * k).collect(), ..base.clone() };
        let o = e.tick_month(&i).unwrap();
        if (m + 1) % 12 == 0 {
            let caps: Vec<String> = rs.iter().map(|&r| format!("{} cap {:.0} out {:.0} util {:.2} wip {:.0}", cfg.recipes[r].id, e.state().rec_capacity[r], o.recipe_output[r], e.state().rec_util[r],
                e.state().finance.companies.iter().flat_map(|c| &c.facilities).filter(|f| f.recipe == r).map(|f| f.wip.iter().sum::<f64>()).sum::<f64>())).collect();
            let pool = o.companies.iter().find(|c| c.id == "mining_quarry_pool").unwrap();
            let tl = o.companies.iter().find(|c| c.id == "trade_logistics_pool");
            println!("QRY m{:>3} {} | mining dep {:.0} capex {:.1} newloan {:.1} ebitda {:.1} locked {} | trade capex {:.1} newloan {:.1} dep {:.0}", m + 1, caps.join(" ; "), pool.deposits, pool.capex, pool.new_term_loan, pool.ebitda_ema, pool.dividend_locked,
                tl.map_or(0.0, |c| c.capex), tl.map_or(0.0, |c| c.new_term_loan), tl.map_or(0.0, |c| c.deposits));
        }
    }
}

#[test]
#[ignore]
fn trace_demand_composition() {
    let ov = std::env::var("KE_OVERLAY").ok();
    let mut e = Engine::from_config_dir(&dir(), ov.as_deref(), 1962).unwrap();
    let input = e.opening_input();
    let cfg = e.config().clone();
    let inc: f64 = cfg.cells.income0.iter().sum();
    println!("DC boot income {:.0} surplus_payout {:.2} needs {:?}", inc, cfg.buffer.surplus_payout_share, cfg.needs.iter().map(|n| n.id.clone()).collect::<Vec<_>>());
    let months: usize = std::env::var("KE_MONTHS").ok().and_then(|x| x.parse().ok()).unwrap_or(12);
    for m in 0..months {
        let o = e.tick_month(&input).unwrap();
        let c: f64 = o.cell_consumption.iter().sum();
        let s: f64 = o.cell_saving.iter().sum();
        if std::env::var("KE_ALL").is_ok() || m == 0 || m == 11 {
            println!("DC m{} gdp {:.0} C {:.0} S {:.0} I {:.0} Gpur {:.0} pubw {:.0} X {:.0} M {:.0} cons {:.0} works {:.0} lab {:?} sol {:.2} cpi {:.3} wage {:.3} ued {:.3} ugen {:.3} real {:.0} Y {:.0} wb {:.0} sav {:.3} cover {:.2} fbal {:.0} rev {:.0} fdep {:.0} lic {:?} needs {:?}",
                m + 1, o.nominal_gdp, c, s, o.investment, o.plan_purchases + o.gov_goods, o.public_wage_bill, o.export_value, o.import_value,
                o.construction_spend, o.gov_works, (o.labour_force.iter().sum::<f64>(), o.unemp_total), o.mean_sol, o.cpi, o.wage_index, o.unemp_ed, o.unemp_gen, o.real_gdp, c + s, o.labour_wage_bill.iter().sum::<f64>(), o.saving_rate, o.reserve_cover_months, o.fiscal_balance, o.fiscal_revenue, e.state().finance.companies.iter().map(|c| c.deposits).sum::<f64>(), o.fx_licence.map(|x| (x * 100.0).round() / 100.0), o.need_spend_share.iter().map(|x| (x * 1000.0).round() / 1000.0).collect::<Vec<_>>());
        }
    }
    for c in &e.state().finance.companies {
        println!("CO {:<28} dep {:>8.0} wc {:>7.0} term {:>7.0} payout {:.2} op_cash {:>7.1} depr {:>6.1} freeze {} running {:.0} committed {:.0}", c.id, c.deposits, c.wc_loan, c.term_loan, c.payout, c.op_cash, econ_firms::depreciation_charge(&cfg, c), c.dividend_freeze, c.running_cost, c.committed);
    }
}

#[test]
#[ignore]
fn trace_export_oriented() {
    let e = Engine::from_config_dir(&dir(), None, 1962).unwrap();
    let cfg = e.config();
    let on_path: Vec<usize> = cfg.paths.iter().flat_map(|p| p.1.clone()).collect();
    for (i, r) in cfg.recipes.iter().enumerate() {
        let g = &cfg.goods[r.output];
        if g.exportable && (g.cet_share0 >= 0.5 || on_path.contains(&i)) {
            println!("EO {:<26} mode {:?} good {:<24} cet {:.2} cap {:.1} path {} uc/p {:.2}", r.id, r.mode, g.id, g.cet_share0, e.state().rec_capacity[i], on_path.contains(&i), e.state().rec_unit_cost[i] / g.base_price);
        }
    }
}

#[test]
#[ignore]
fn trace_export_orders() {
    let ov = std::env::var("KE_OVERLAY").ok();
    let mut e = Engine::from_config_dir(&dir(), ov.as_deref(), 1962).unwrap();
    let input = e.opening_input();
    let cfg = e.config().clone();
    let ids = ["cashew_manual_kollam", "coir_retting_handloom", "copra_mill_pressing"];
    for m in 0..12 {
        let o = e.tick_month(&input).unwrap();
        if m % 3 != 2 { continue; }
        for id in ids {
            let i = cfg.recipe_id(id).unwrap();
            let g = cfg.recipes[i].output;
            println!("XO m{} {:<24} out {:>7.1} cap {:>7.1} exp {:>7.1} imp {:>6.1} dem {:>7.1} inv {:>7.1} price {:.3} uc {:.3} gdp {:.0}", m + 1, id, o.recipe_output[i], e.state().rec_capacity[i], o.good_exports[g], o.good_imports[g], o.good_demand[g], e.state().good_inventory[g], o.good_prices[g] / cfg.goods[g].base_price, o.recipe_unit_cost[i] / cfg.goods[g].base_price, o.nominal_gdp);
        }
    }
}
