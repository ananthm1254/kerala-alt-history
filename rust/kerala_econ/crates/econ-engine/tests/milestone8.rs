//! Milestone 8 on the full catalogue at the real 1961-12 cutover: taluk service clustering and targeted plant
//! (corporate head offices), import-first goods with `min_sol` adoption, the crawl's competitive floor, automatic
//! infrastructure investment, development-bank refinance and bank profit retention. Thresholds are the brief's
//! (`docs/new_engine/phase8.md`) or the builder's.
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

/// Milestone 7's Gate A scenario (managed crawl, trend expectations, 1960s TFP drift).
const SCENARIO: &str = "[firms]\ntrend_growth_annual = 0.02\n\
[lever_drift]\n\"prod.tfp.agri\" = 0.006\n\"prod.tfp.mfg\" = 0.007\n\"prod.tfp.services\" = 0.005\n\"prod.tfp.utilities\" = 0.007\n\
[levers]\n\"pub.employment_growth_annual\" = { default = 0.022, changes = [] }\n\"fx.auto_devalue_on\" = { default = 1.0, changes = [] }\n\
\"fx.regime\" = { default = 1.0, changes = [] }\n";

fn with_levers(extra: &str) -> String {
    SCENARIO.replace("[levers]\n", &format!("[levers]\n{extra}"))
}

fn lever(name: &str, v: f64) -> String {
    format!("\"{name}\" = {{ default = {v}, changes = [] }}\n")
}

fn input(e: &Engine, m: usize) -> MonthlyInput {
    let base = e.opening_input();
    let k = 1.04_f64.powf(m as f64 / 12.0);
    MonthlyInput { public_wage_bill: 0.0, cell_remittances: base.cell_remittances.iter().map(|x| x * k).collect(), ..base }
}

fn taluk(e: &Engine, id: &str) -> usize {
    e.config().spatial.taluks.iter().position(|t| t.id == id).unwrap()
}

const HQ: &str = r#"
[[company]]
id = "malabar_trading_hq"
kind = "private_dom"
bank = "federal_bank"
ownership = { dom_priv = 1.0 }
init_deposits = 150.0
init_wc_loan = 0.0
init_term_loan = 0.0
dividend_payout = 0.5
max_leverage = 2.0
can_expand_recipes = ["hq_corporate_office"]
facilities = [{ recipe = "hq_corporate_office", capacity = 60.0, taluk = "kochi" }]
"#;

#[test]
fn test_taluk_service_clustering_and_hq_placement() {
    let mut base = engine(None);
    let mut hub = engine(None);
    let (kochi, control) = (taluk(&base, "kochi"), taluk(&base, "kundapura"));
    let hq = base.config().recipe_id("hq_corporate_office").unwrap();
    let retail = base.config().recipe_id("retail_wholesale_ops").unwrap();
    let mut rows = Vec::new();
    for m in 0..36 {
        let mut i = input(&hub, m);
        if m == 0 {
            i.directives.push(Directive::SpawnCompany { toml: HQ.into() });
            // A second office for the group, ordered for Kochi and built over a year.
            i.directives.push(Directive::AddFacilityProject {
                company_id: "malabar_trading_hq".into(),
                recipe_id: "hq_corporate_office".into(),
                capex_lakh: 40.0,
                build_months: 12,
                taluk_id: Some("kochi".into()),
            });
        }
        let oh = hub.tick_month(&i).unwrap();
        let ob = base.tick_month(&input(&base, m)).unwrap();
        clean(&oh);
        clean(&ob);
        rows.push((oh.clone(), ob.clone()));
        if std::env::var("KE_HQ_TRACE").is_ok() {
            let c = hub.state().finance.companies.iter().position(|c| c.id == "malabar_trading_hq").unwrap();
            let co = &hub.state().finance.companies[c];
            let g = hub.config().recipes[hq].output;
            println!("HQT m{} out {:.1} cap {:.1} price {:.3} exp {:.1} dep {:.1} arrears {} util_cap {:.2} ebitda {:.1} skill {:.2} fac {:?}", m + 1, oh.recipe_output[hq],
                hub.state().rec_capacity[hq], oh.good_prices[g], oh.good_exports[g], co.deposits, co.arrears_months, co.util_cap, co.ebitda, oh.recipe_skill_cap[hq],
                co.facilities.iter().map(|f| (f.capacity, f.taluk, f.mothballed)).collect::<Vec<_>>());
        }
        if m == 0 {
            // The office stands in Kochi from the start; the rest of the recipe has no plant.
            let s = &hub.state().spatial.recipe_taluk_share[hq];
            assert!((s[kochi] - 1.0).abs() < 1e-9, "head office share in Kochi {}", s[kochi]);
        }
    }
    let at = |m: usize| &rows[m];
    for m in [0, 2, 5, 11, 23, 35] {
        let (h, b) = at(m);
        println!(
            "HUB m{:>2} Kochi income {:.4} vs {:.4}, services {:.4} vs {:.4}, cpi {:.4} vs {:.4}; control income {:.4} vs {:.4}; retail share {:.4}",
            m + 1, h.taluk_income_share[kochi], b.taluk_income_share[kochi], h.taluk_service_share[kochi], b.taluk_service_share[kochi],
            h.taluk_cpi[kochi] / h.cpi, b.taluk_cpi[kochi] / b.cpi, h.taluk_income_share[control], b.taluk_income_share[control],
            hub.state().spatial.recipe_taluk_share[retail][kochi]
        );
    }
    let (h, b) = at(35);
    // Kochi's purchasing power and its consumer services rise against the baseline; a rural taluk's barely move.
    let income_gain = h.taluk_income_share[kochi] / b.taluk_income_share[kochi];
    let service_gain = h.taluk_service_share[kochi] / b.taluk_service_share[kochi];
    let control_move = h.taluk_service_share[control] / b.taluk_service_share[control];
    assert!(income_gain > 1.25, "Kochi income share gain {income_gain}");
    assert!(service_gain > 1.05, "Kochi service share gain {service_gain}");
    assert!(service_gain - 1.0 > 3.0 * (1.0 - control_move).abs(), "control taluk moved {control_move}");
    // The office's maturing project adds plant in Kochi only (capacity-weighted share stays 1).
    assert!((hub.state().spatial.recipe_taluk_share[hq][kochi] - 1.0).abs() < 1e-9);
    // A smelter extension ordered for Kochi: once it stands, the recipe's Kochi share is the capacity-weighted mix of
    // the untargeted plant at its base shares and the new plant.
    let smelter = hub.config().recipe_id("alupuram_smelter").unwrap();
    let s0 = hub.state().spatial.recipe_taluk_share[smelter][kochi];
    let mut i = input(&hub, 36);
    i.directives.push(Directive::AddFacilityProject {
        company_id: "alupuram_smelter".into(),
        recipe_id: "alupuram_smelter".into(),
        capex_lakh: 300.0,
        build_months: 12,
        taluk_id: Some("kochi".into()),
    });
    clean(&hub.tick_month(&i).unwrap());
    for m in 37..72 {
        clean(&hub.tick_month(&input(&hub, m)).unwrap());
    }
    let st = hub.state();
    let (mut free, mut placed) = (0.0, 0.0);
    for f in st.finance.companies.iter().flat_map(|c| &c.facilities).filter(|f| f.recipe == smelter && !f.mothballed) {
        match f.taluk {
            Some(z) if z as usize == kochi => placed += f.capacity,
            _ => free += f.capacity,
        }
    }
    let want = (free * st.spatial.recipe_base_share[smelter][kochi] + placed) / (free + placed);
    let s1 = st.spatial.recipe_taluk_share[smelter][kochi];
    println!("HUB smelter Kochi share {s0:.4} -> {s1:.4} (placed {placed:.2} of {:.2})", free + placed);
    assert!(placed > 0.0 && s1 > s0 && (s1 - want).abs() < 1e-12, "smelter share {s1} vs {want}");
    // Prices in Kochi rise before the services catch up: the gap over the baseline is widest early.
    let gap = |m: usize| (at(m).0.taluk_cpi[kochi] / at(m).0.cpi) / (at(m).1.taluk_cpi[kochi] / at(m).1.cpi);
    println!("HUB Kochi price gap m3 {:.4} m36 {:.4}", gap(2), gap(35));
    assert!(gap(2) > 1.0 && gap(2) > gap(35), "Kochi local prices did not lead: {} {}", gap(2), gap(35));
}

#[test]
fn test_unlock_good_import_first_and_min_sol_adoption() {
    let mut e = engine(None);
    let cfg = e.config().clone();
    let g = cfg.good_id("consumer_electronics").unwrap();
    // No home recipe of the good is open.
    assert!(cfg.recipes.iter().enumerate().filter(|(_, r)| r.output == g).all(|(i, _)| e.state().rec_capacity[i] <= 1e-9));
    let mut outs = Vec::new();
    let mut snap = None;
    for m in 0..30 {
        let mut i = input(&e, m);
        if m == 0 {
            i.directives.push(Directive::UnlockGood { good_id: "consumer_electronics".into(), target_availability: 1.0, ramp_months: 24 });
        }
        if m == 10 {
            snap = Some((e.snapshot_bytes().unwrap(), m));
        }
        let o = e.tick_month(&i).unwrap();
        clean(&o);
        outs.push(o);
    }
    for m in [0, 1, 2, 5, 11, 17, 23, 29] {
        let o = &outs[m];
        println!(
            "GOOD m{:>2} avail {:.4} adoption {:.4} demand {:.2} imports {:.2} price {:.4}",
            m + 1, e.state().good_avail_curr.get(g).copied().unwrap_or(0.0), o.good_adoption_mean[g], o.good_demand[g], o.good_imports[g], o.good_prices[g] / cfg.goods[g].base_price
        );
    }
    // The ramp is a smoothstep: tiny in the first month, full after 24.
    assert!(outs[0].good_adoption_mean[g] < 0.02 && outs[0].good_demand[g] > 0.0);
    assert!((e.state().good_avail_curr[g] - 1.0).abs() < 1e-12);
    // Demand is met by imports (no home plant), and the price does not jump.
    for o in &outs[..6] {
        assert!(o.good_imports[g] >= 0.9 * o.good_demand[g] - 1e-9, "imports {} demand {}", o.good_imports[g], o.good_demand[g]);
    }
    let p = |m: usize| outs[m].good_prices[g];
    assert!((0..5).all(|m| (p(m + 1) / p(m) - 1.0).abs() < 0.05), "price jumped early");
    // Under the min_sol gate (2.5 here) better-off cells take a larger share of their durables budget than the poorest.
    let st = e.state();
    let n = cfg.needs.iter().position(|n| n.id == "household_durables").unwrap();
    let j = cfg.needs[n].goods.iter().position(|x| x.0 == g).unwrap();
    let cons: Vec<f64> = st.good_price.clone();
    let share = |sol: f64| {
        let need = &cfg.needs[n];
        let terms: Vec<f64> = need
            .goods
            .iter()
            .enumerate()
            .map(|(k, &(h, w, a))| {
                let a = if h == g { 1.0 } else { a };
                let gate = econ_households::adoption_gate(need.gate[k].0, need.gate[k].1, sol);
                w * a * gate * (cons[h] / cfg.goods[h].base_price).powf(1.0 - need.sigma)
            })
            .collect();
        terms[j] / terms.iter().sum::<f64>()
    };
    let rich: Vec<f64> = st.hh_sol_ema.iter().copied().filter(|s| *s > 3.5).collect();
    let poor: Vec<f64> = st.hh_sol_ema.iter().copied().filter(|s| *s < 1.5).collect();
    println!("GOOD cells SoL>3.5: {}, SoL<1.5: {}; share at 4.0 {:.4}, at 1.2 {:.4}", rich.len(), poor.len(), share(4.0), share(1.2));
    assert!(!rich.is_empty() && !poor.is_empty());
    let mean = |v: &[f64]| v.iter().map(|s| share(*s)).sum::<f64>() / v.len() as f64;
    assert!(mean(&rich) > 2.0 * mean(&poor), "rich {} poor {}", mean(&rich), mean(&poor));
    assert!(outs[29].good_adoption_mean[g] < 0.999, "the gate does not bind");
    // A snapshot taken mid-ramp resumes the same path, bit for bit.
    let (blob, from) = snap.unwrap();
    let mut r = engine(None);
    r.restore_bytes(&blob).unwrap();
    for m in from..30 {
        let o = r.tick_month(&input(&r, m)).unwrap();
        assert_eq!(o, outs[m], "month {} differs after restore", m + 1);
    }
}

#[test]
fn test_competitive_fx_floor_and_auto_infra() {
    // An FDI surge on the crawl: free-trade zone, tax holiday, the Malaysian path in month 12.
    let surge = lever("fdi.endo_on", 1.0) + &lever("fdi.ftz", 1.0) + &lever("fdi.tax_holiday", 1.0);
    let run = |extra: &str, months: usize| {
        let mut e = engine(Some(&with_levers(&format!("{surge}{extra}"))));
        let mut v = Vec::new();
        for m in 0..months {
            let mut i = input(&e, m);
            if m == 11 {
                i.directives.push(Directive::UnlockPath { path_name: "malaysia".into() });
            }
            let o = e.tick_month(&i).unwrap();
            clean(&o);
            v.push(o);
        }
        (e, v)
    };
    let (_, free) = run("", 84);
    let (_, floored) = run(&lever("fx.min_rate", 0.98), 84);
    let low = |v: &[MonthlyOutput]| v.iter().map(|o| o.fx_rate).fold(f64::INFINITY, f64::min);
    let reserves = |v: &[MonthlyOutput]| v.last().unwrap().fx_reserves;
    let ster = |v: &[MonthlyOutput]| v.iter().map(|o| o.sterilised).sum::<f64>();
    println!(
        "FX lowest rate free {:.4} floored {:.4}; reserves {:.0} vs {:.0}; sterilised {:.0} vs {:.0}",
        low(&free), low(&floored), reserves(&free), reserves(&floored), ster(&free), ster(&floored)
    );
    assert!(low(&free) < 0.98, "the free crawl never appreciated below the floor");
    assert!(low(&floored) >= 0.98 - 1e-12);
    // The floor holds reserves the free rate would have spent on cheaper imports, and RBK absorbs more bank reserves.
    assert!(reserves(&floored) > reserves(&free) && ster(&floored) >= ster(&free));

    // Automatic infrastructure (hydro runs above 0.88 of plant from the cutover): with the budget cap out of the way
    // the operator orders the whole gap at the first review, then only tops it up for demand growth while the plant
    // it ordered is building; with the cap the gap is closed a review at a time.
    let auto = lever("soe.auto_infra_on", 1.0);
    let (e, v) = run(&format!("{auto}{}", lever("soe.auto_infra_cap_gdp", 1.0)), 24);
    let starts: Vec<(u32, f64, f64)> =
        v.iter().filter(|o| o.auto_infra_starts > 0.0).map(|o| (o.month_idx, o.auto_infra_starts, o.auto_infra_capex)).collect();
    println!("INFRA uncapped starts {starts:?}");
    assert!(!starts.is_empty() && starts[0].0 == 3, "no infrastructure queued at the first review");
    let tagged = e.config().auto_infra.len() as f64;
    assert!(starts.iter().all(|x| x.1 <= tagged));
    assert!(starts[1..].iter().all(|x| x.2 < 0.25 * starts[0].2), "over-building: {starts:?}");
    let (_, capped) = run(&auto, 24);
    let spend: Vec<f64> = capped.iter().filter(|o| o.auto_infra_starts > 0.0).map(|o| o.auto_infra_capex).collect();
    let cap = 0.025 * 3.0 * capped.iter().map(|o| o.nominal_gdp).fold(0.0, f64::max);
    println!("INFRA capped quarterly spend {spend:.0?} (cap about {cap:.0})");
    assert!(spend.iter().all(|x| *x <= cap * 1.0001));
    let off = run("", 24).1;
    assert!(off.iter().all(|o| o.auto_infra_starts == 0.0));
}

#[test]
fn test_dfi_refinance_and_car_retention() {
    let run = |extra: &str, ov: &str| {
        let mut e = engine(Some(&format!("{}{ov}", with_levers(extra))));
        let mut v = Vec::new();
        for m in 0..60 {
            let o = e.tick_month(&input(&e, m)).unwrap();
            clean(&o);
            v.push(o);
        }
        (e, v)
    };
    let (a, va) = run(&lever("credit.dfi_lakh_pa", 600.0), "");
    let (b, vb) = run("", "");
    let pools = |e: &Engine, v: &[MonthlyOutput]| -> f64 {
        v.iter()
            .map(|o| o.companies.iter().zip(&e.state().finance.companies).filter(|(_, c)| c.kind == 3).map(|(x, _)| x.new_term_loan).sum::<f64>())
            .sum()
    };
    let lent: f64 = va.iter().map(|o| o.dfi_credit_disbursed).sum();
    let rbk = a.state().ledger.get(Institution::Rbk, Instrument::TermLoan);
    let owed: f64 = a.state().finance.dfi_outstanding.iter().sum();
    println!("DFI lent {lent:.0}, outstanding {owed:.0} (RBK claim {rbk:.0}); pool term credit {:.0} vs {:.0}; real GDP m60 {:.0} vs {:.0}",
        pools(&a, &va), pools(&b, &vb), va[59].real_gdp, vb[59].real_gdp);
    assert!(lent > 0.0, "no refinance lent");
    assert!((rbk - owed).abs() <= 1e-6 * owed.max(1.0), "RBK claim {rbk} vs refinance owed {owed}");
    assert!(pools(&a, &va) > pools(&b, &vb), "refinance did not relieve pool rationing");
    assert!(vb.iter().all(|o| o.dfi_credit_disbursed == 0.0));
    // Retention: the same scenario with banks paying out regardless of capital ends with less bank capital.
    let (_, vc) = run("", "[finance]\ncar_retain_thresh = 0.0\n");
    let equity = |v: &[MonthlyOutput]| v[59].banks.iter().map(|x| x.equity).sum::<f64>();
    println!("CAR bank equity m60 retained {:.0} paid out {:.0}", equity(&vb), equity(&vc));
    assert!(equity(&vb) > equity(&vc));
}

/// Tracing aid (ignored): runs the Gate A scenario plus `KE_GATE_EXTRA` (inside its [levers] table) and `KE_GATE_TAIL`
/// (appended) and prints, at the months in `KE_TRACE_AT` (default 60,120,180), the goods whose prices rose most, the
/// recipes running at their ceiling and the labour market.
#[test]
#[ignore]
fn trace_gate_bottlenecks() {
    let extra = std::env::var("KE_GATE_EXTRA").unwrap_or_default();
    let tail = std::env::var("KE_GATE_TAIL").unwrap_or_default();
    let at: Vec<usize> = std::env::var("KE_TRACE_AT").unwrap_or("60,120,180".into()).split(',').map(|x| x.parse().unwrap()).collect();
    let mut e = engine(Some(&format!("{}{tail}", with_levers(&extra))));
    let cfg = e.config().clone();
    let last = *at.iter().max().unwrap();
    for m in 0..last {
        let o = e.tick_month(&input(&e, m)).unwrap();
        clean(&o);
        if !at.contains(&(m + 1)) {
            continue;
        }
        let st = e.state();
        let mut rel: Vec<(f64, usize)> = (0..cfg.goods.len()).map(|g| (o.good_prices[g] / cfg.goods[g].base_price / o.cpi, g)).collect();
        rel.sort_by(|a, b| b.0.total_cmp(&a.0));
        let top: Vec<String> = rel.iter().take(10).map(|(r, g)| format!("{} {:.2} unmet {:.2}", cfg.goods[*g].id, r, st.good_unmet[*g])).collect();
        let mut hot: Vec<(f64, usize)> = (0..cfg.recipes.len())
            .filter(|&i| st.rec_capacity[i] > 1e-6)
            .map(|i| (o.recipe_output[i] / st.rec_capacity[i], i))
            .collect();
        hot.sort_by(|a, b| b.0.total_cmp(&a.0));
        let hot: Vec<String> = hot
            .iter()
            .take(10)
            .map(|(u, i)| format!("{} {:.2} {:?}", cfg.recipes[*i].id, u, o.recipe_bottleneck_good[*i].map(|b| cfg.goods[b as usize].id.clone())))
            .collect();
        println!("TRACE m{} gdp {:.0} cpi {:.3} unemp {:.3} gen {:.3} ed {:.3} invest {:.0} cover {:.1}", m + 1, o.real_gdp, o.cpi, o.unemp_total, o.unemp_gen, o.unemp_ed, o.investment, o.reserve_cover_months);
        println!("TRACE m{} prices {top:?}", m + 1);
        println!("TRACE m{} hot {hot:?}", m + 1);
        println!("TRACE m{} sector util {:.2?} real {:.0?}", m + 1, o.sector_util, o.sector_output_real);
        println!("TRACE m{} lf {:.0?} unemp {:.2?}", m + 1, o.labour_force, o.labour_unemp_rate);
    }
}

/// Tracing aid (ignored): mean reserve cover, imports and real GDP over 24 months at the opening inputs, under the
/// overlay in `KE_OVERLAY`.
#[test]
#[ignore]
fn trace_cover() {
    let ov = std::env::var("KE_OVERLAY").ok();
    let mut e = engine(ov.as_deref());
    let input = e.opening_input();
    let (mut cover, mut im, mut gdp) = (0.0, 0.0, 0.0);
    for _ in 0..24 {
        let o = e.tick_month(&input).unwrap();
        cover += o.reserve_cover_months / 24.0;
        im += o.import_value / 24.0;
        gdp += o.nominal_gdp / 24.0;
    }
    println!("COVER {cover:.3} imports {im:.0} gdp {gdp:.0}");
}
