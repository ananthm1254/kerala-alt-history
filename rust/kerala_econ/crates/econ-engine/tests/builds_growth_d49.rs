//! The growth-goal builds (2026-12-06, Neon answer 2): D-242 `firms.pool_payout`, D-243 the chitty channel (`credit.chitty_*`),
//! D-245 `prod.svc_overtime`, D-246 `labour.share_fade` (the work-sharing fade, an engine fault fixed from 1963-01).
//! Each is neutral at its default.
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

fn engine() -> Engine {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    Engine::from_config_dir(&dir, None, 1962).unwrap()
}

fn run(months: usize, patches: &[(&str, f64)]) -> (Vec<MonthlyOutput>, Engine) {
    let mut e = engine();
    let mut p: Vec<LeverPatch> = patches.iter().map(|(k, v)| LeverPatch { key: k.to_string(), value: *v }).collect();
    p.sort_by(|a, b| a.key.cmp(&b.key));
    let mut out = Vec::new();
    for _ in 0..months {
        let mut x = e.opening_input();
        x.lever_patches = p.clone();
        out.push(e.tick_month(&x).unwrap());
    }
    (out, e)
}

fn gdp(o: &[MonthlyOutput]) -> Vec<f64> {
    o.iter().map(|x| x.real_gdp).collect()
}

fn pool_cash(e: &Engine) -> f64 {
    e.state().finance.companies.iter().filter(|c| c.kind == 3).map(|c| c.deposits).sum()
}

#[test]
fn growth_levers_at_their_defaults_change_nothing() {
    let (a, _) = run(18, &[("labour.on", 1.0)]);
    let (b, _) = run(
        18,
        &[
            ("labour.on", 1.0),
            ("firms.pool_payout", -1.0),
            ("credit.chitty_on", 0.0),
            ("credit.chitty_draw", 0.5),
            ("prod.svc_overtime", 1.0),
            ("labour.share_fade", 0.0),
            ("labour.share_u_hi", 0.3),
            ("labour.women_on", 0.0),
            ("labour.women_rate", 0.5),
        ],
    );
    assert_eq!(gdp(&a), gdp(&b));
}

#[test]
fn pools_that_keep_their_profit_hold_more_cash() {
    let (_, off) = run(12, &[]);
    let (_, on) = run(12, &[("firms.pool_payout", 0.35)]);
    println!("pool cash off {:.0} on {:.0}", pool_cash(&off), pool_cash(&on));
    assert!(pool_cash(&on) > pool_cash(&off));
}

#[test]
fn the_chitty_channel_lends_to_pools_and_survives_a_snapshot() {
    let (out, e) = run(36, &[("credit.chitty_on", 1.0), ("credit.chitty_draw", 0.15)]);
    let debt: f64 = e.state().chitty.iter().sum();
    let claims = e.state().ledger.get(Institution::Firm, Instrument::InfClaim);
    println!("chitty debt {debt:.1}, firms' InfClaim {claims:.1}, months {}", out.len());
    assert!(debt > 0.0, "the chitty lent nothing");
    // The ledger carries the debt as the firms' InfClaim liability (sign: the issuer holds the negative).
    assert!((debt + claims).abs() < 1e-6 * debt.max(1.0), "ledger {claims} against books {debt}");
    let blob = e.snapshot_bytes().unwrap();
    let mut f = engine();
    f.restore_bytes(&blob).unwrap();
    assert_eq!(f.state().chitty, e.state().chitty);
}

#[test]
fn service_overtime_lifts_output() {
    let svc = |o: &[MonthlyOutput]| o.iter().map(|x| x.real_gdp).sum::<f64>();
    let (a, _) = run(12, &[]);
    let (b, _) = run(12, &[("prod.svc_overtime", 1.18)]);
    println!("real output off {:.0} on {:.0}", svc(&a), svc(&b));
    assert!(svc(&b) >= svc(&a));
}

#[test]
fn the_work_sharing_fade_acts_only_through_the_labour_engine() {
    let (a, _) = run(24, &[("labour.on", 1.0), ("labour.emp_elasticity", 0.5)]);
    let (b, _) = run(24, &[("labour.on", 1.0), ("labour.emp_elasticity", 0.5), ("labour.share_fade", 1.0), ("labour.share_u_hi", 0.5), ("labour.share_u_lo", 0.4)]);
    let (c, _) = run(24, &[("labour.on", 0.0), ("labour.share_fade", 1.0), ("labour.share_u_hi", 0.5), ("labour.share_u_lo", 0.4)]);
    let (d, _) = run(24, &[("labour.on", 0.0)]);
    assert_ne!(gdp(&a), gdp(&b), "a full fade changes the labour engine's hiring");
    assert_eq!(gdp(&c), gdp(&d), "with the labour engine off the lever does nothing");
}

#[test]
fn women_join_a_tight_market_and_the_gain_survives_a_snapshot() {
    let lf = |e: &Engine| e.state().labour.lf.iter().sum::<f64>();
    let base = [("labour.on", 1.0), ("labour.women_u_hi", 0.9), ("labour.women_u_lo", 0.8)];
    let (_, off) = run(12, &base);
    let mut on_p = base.to_vec();
    on_p.push(("labour.women_on", 1.0));
    let (_, on) = run(12, &on_p);
    let added = &on.state().labour.women_add;
    println!("labour force off {:.0} on {:.0}; added {:?}", lf(&off), lf(&on), added);
    assert!(lf(&on) > lf(&off));
    // Openness differs by kind of work (manual or office), through the communities that do each.
    let id = |s: &str| on.config().labour.divisions.iter().position(|d| d.id == s).unwrap();
    assert!((added[id("agri_fishery_workers")] - added[id("managers_finance_prof")]).abs() > 1e-6);
    assert!(added.iter().all(|&x| x <= 0.04 + 1e-12));
    let blob = on.snapshot_bytes().unwrap();
    let mut f = engine();
    f.restore_bytes(&blob).unwrap();
    assert_eq!(&f.state().labour.women_add, added);
}

#[test]
fn openness_follows_the_kind_of_work() {
    // Neon answer 3: outdoor manual work is least open (savarna, Christian and Muslim households hold back), clean factories and office
    // work more; retail sits between factory and office.
    let outdoor = econ_labour::women_open("agri_fishery_workers", false);
    let factory = econ_labour::women_open("plant_operators_drivers", false);
    let office = econ_labour::women_open("edu_health_nursing", true);
    let retail = econ_labour::women_open("retail_hospitality_service", false);
    println!("openness outdoor {outdoor:.3} factory {factory:.3} office {office:.3} retail {retail:.3}");
    assert!(factory > outdoor);
    assert!((retail - 0.5 * (factory + office)).abs() < 1e-12);
}

#[test]
fn the_trade_margin_is_cost_neutral_at_base_prices_and_buys_trade_services() {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    let e = Engine::from_config_dir(&dir, None, 1962).unwrap();
    let cfg = e.config();
    let base: Vec<f64> = cfg.goods.iter().map(|g| g.base_price).collect();
    let mut levers: Vec<f64> = cfg.levers.iter().map(|l| l.default).collect();
    let rg = cfg.goods.iter().position(|g| g.id == cfg.households.retail_good).unwrap();
    let i = cfg.recipe_id("paddy_trad_1961").unwrap();
    let cost = |req: &[(usize, f64)]| req.iter().map(|x| x.1 * base[x.0]).sum::<f64>();
    let off = econ_prod::requirements(cfg, &cfg.recipes[i], &base, &levers);
    let li = cfg.lever_id("trade.input_margin").unwrap();
    levers[li] = 0.08;
    let on = econ_prod::requirements(cfg, &cfg.recipes[i], &base, &levers);
    println!("paddy inputs at base prices off {:.5} on {:.5}", cost(&off), cost(&on));
    assert!((cost(&off) - cost(&on)).abs() < 1e-9);
    assert!(on.iter().any(|x| x.0 == rg && x.1 > 0.0));
}

#[test]
fn trade_scale_and_margin_off_change_nothing() {
    let (a, _) = run(12, &[]);
    let (b, _) = run(12, &[("tfp.trade_scale", 0.0), ("trade.input_margin", 0.0), ("tfp.trade_scale_cap", 0.5)]);
    assert_eq!(gdp(&a), gdp(&b));
}

const SERVICES: [(&str, f64); 4] = [("trade.margin_b2b_on", 1.0), ("bank.fisim_on", 1.0), ("svc.b2b_on", 1.0), ("hh.engel_hosp", 0.013)];

#[test]
fn services_builds_off_change_nothing() {
    let (a, _) = run(12, &[]);
    let (b, _) = run(12, &[("trade.m_bulk_ind", 0.3), ("bank.fisim_share", 0.5), ("svc.b2b_trans", 0.05), ("trade.india_lorry_ker", 0.7)]);
    assert_eq!(gdp(&a), gdp(&b));
}

#[test]
fn margins_by_source_keep_cost_and_leave_out_of_state_margins_in_the_goods() {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    let e = Engine::from_config_dir(&dir, None, 1962).unwrap();
    let cfg = e.config();
    let base: Vec<f64> = cfg.goods.iter().map(|g| g.base_price).collect();
    let mut levers: Vec<f64> = cfg.levers.iter().map(|l| l.default).collect();
    levers[cfg.lever_id("trade.margin_b2b_on").unwrap()] = 1.0;
    let ng = cfg.goods.len();
    let paddy = cfg.good_id("paddy_rice").unwrap();
    // Bulk goods from home: all 10% kept; from India: 15% of which 0.46 kept.
    assert_eq!(econ_prod::input_margin(cfg, &levers, &[], paddy), (0.10, 0.10));
    let mut src = vec![0.0; 2 * ng];
    src[2 * paddy] = 1.0;
    let (m, kept) = econ_prod::input_margin(cfg, &levers, &src, paddy);
    assert!((m - 0.15).abs() < 1e-12 && (kept - 0.15 * 0.46).abs() < 1e-12);
    assert_eq!(econ_prod::input_margin(cfg, &levers, &src, cfg.good_id("svc_trade_retail").unwrap()), (0.0, 0.0));
    let cost = |req: &[(usize, f64)]| req.iter().map(|x| x.1 * base[x.0]).sum::<f64>();
    for r in &cfg.recipes {
        let off = econ_prod::requirements_phased(cfg, r, &base, &cfg.levers.iter().map(|l| l.default).collect::<Vec<_>>(), &[], &src);
        let on = econ_prod::requirements_phased(cfg, r, &base, &levers, &[], &src);
        assert!((cost(&off) - cost(&on)).abs() < 1e-9 * cost(&off).max(1.0), "{} cost moved", r.id);
    }
}

#[test]
fn services_builds_lift_services_and_survive_a_snapshot() {
    let (a, _) = run(30, &[("labour.on", 1.0)]);
    let mut on = vec![("labour.on", 1.0)];
    on.extend(SERVICES);
    let (b, e) = run(30, &on);
    let svc = |o: &[MonthlyOutput]| o[24..].iter().map(|x| x.sector_output_real[9] + x.sector_output_real[10]).sum::<f64>();
    println!("trade, transport, finance and real estate off {:.0} on {:.0}; src {} fisim u0 {:.2} i0 {:.1} y0 {:.0}", svc(&a), svc(&b),
        e.state().svc.src.len(), e.state().svc.fisim_u0, e.state().svc.fisim_i0, e.state().svc.b2b_y0);
    assert!(svc(&b) > svc(&a));
    assert!(e.state().svc.fisim_i0 > 0.0 && e.state().svc.b2b_y0 > 0.0 && !e.state().svc.src.is_empty());
    let blob = e.snapshot_bytes().unwrap();
    let mut f = engine();
    f.restore_bytes(&blob).unwrap();
    assert_eq!(f.state().svc, e.state().svc);
}

#[test]
fn wheat_and_kerosene_on_the_card_cost_the_treasury_and_cheapen_the_goods() {
    let (a, _) = run(12, &[]);
    let (b, _) = run(12, &[("ration.wheat_cover", 0.9), ("ration.kero_cover", 0.9)]);
    assert_eq!(gdp(&a), gdp(&b));
    let (c, _) = run(12, &[("ration.wheat_sub", 0.25), ("ration.kero_sub", 0.25)]);
    let sub: f64 = c.iter().map(|x| x.ration_x_subsidy).sum();
    let spend = |o: &[MonthlyOutput]| o.iter().map(|x| x.fiscal_expenditure).sum::<f64>();
    println!("card subsidy {sub:.1} lakh a year; spending off {:.0} on {:.0}; cpi off {:.4} on {:.4}", spend(&a), spend(&c), a[11].cpi, c[11].cpi);
    assert!(sub > 0.0);
    assert!(c[11].cpi < a[11].cpi);
}

#[test]
fn the_card_subsidy_is_the_food_corporations_when_it_is_on() {
    let (a, ea) = run(12, &[("fsc.on", 1.0)]);
    let (b, eb) = run(12, &[("fsc.on", 1.0), ("ration.wheat_sub", 0.25), ("ration.kero_sub", 0.25)]);
    let sub: f64 = b.iter().map(|x| x.ration_x_subsidy).sum();
    let spend = |o: &[MonthlyOutput]| o.iter().map(|x| x.fiscal_expenditure).sum::<f64>();
    let fsc = |e: &Engine| e.state().fsc.cum_surplus;
    println!("subsidy {sub:.1}; corporation surplus off {:.1} on {:.1}; Treasury spending off {:.0} on {:.0}", fsc(&ea), fsc(&eb), spend(&a), spend(&b));
    assert!(sub > 0.0);
    assert!((fsc(&ea) - fsc(&eb) - sub).abs() < 0.05 * sub, "the Corporation did not bear the subsidy");
}

#[test]
fn the_food_corporation_runs_as_a_special_purpose_company() {
    let (a, _) = run(14, &[("fsc.on", 1.0)]);
    let (b, e) = run(14, &[("fsc.on", 1.0), ("fsc.spv_on", 1.0), ("ration.wheat_sub", 0.25)]);
    let st = e.state();
    let k = st.finance.companies.iter().position(|c| c.id == "food_security_corp").expect("no company");
    let c = &st.finance.companies[k];
    let wh = e.config().recipe_id("warehousing_ops").unwrap();
    println!("kind {} deposits {:.1} loans {:.1} depots capacity {:.1} output {:.1}; gdp off {:.0} on {:.0}",
        c.kind, c.deposits, c.wc_loan + c.term_loan, c.capacity_of(wh), st.rec_output[wh], a[13].real_gdp, b[13].real_gdp);
    assert_eq!(c.kind, 4);
    assert!(st.rec_output[wh] > 0.0, "the depots did no work");
    assert!(c.deposits >= -1e-6);
    assert!((b[13].fsc_debt - (c.wc_loan + c.term_loan)).abs() < 1e-9);
    let blob = e.snapshot_bytes().unwrap();
    let mut f = engine();
    f.restore_bytes(&blob).unwrap();
    assert!(f.state().finance.companies.iter().any(|c| c.id == "food_security_corp"));
}

fn book(e: &Engine) -> f64 {
    e.state().finance.companies.iter().map(|c| c.wc_loan + c.term_loan).sum()
}

/// A14 (1963 builds): with every route under the growth ceiling the loan book grows no faster; off changes nothing.
#[test]
fn every_lending_route_keeps_to_the_credit_ceiling() {
    let (a, ea) = run(24, &[]);
    let (b, eb) = run(24, &[("credit.cap_all", 0.0), ("firms.pool_keep_dep", 0.0)]);
    assert_eq!(gdp(&a), gdp(&b));
    let (_, ec) = run(24, &[("credit.cap_all", 1.0)]);
    assert!(book(&ec) <= book(&ea) + 1e-6, "capped {} uncapped {}", book(&ec), book(&ea));
    let _ = eb;
}

/// A14: pools that strike profit after depreciation pay out less and keep more cash.
#[test]
fn pools_that_keep_depreciation_hold_more_cash() {
    let (_, ea) = run(12, &[]);
    let (_, eb) = run(12, &[("firms.pool_keep_dep", 1.0)]);
    assert!(pool_cash(&eb) > pool_cash(&ea), "{} vs {}", pool_cash(&eb), pool_cash(&ea));
}

/// A7 (1963 builds): the residual heads on household spending: off changes nothing; on, they are collected and reported apart, and
/// the profit tax falls by the cut.
#[test]
fn the_residual_heads_are_levied_on_household_spending() {
    let (a, _) = run(6, &[]);
    let (b, _) = run(6, &[("tax.resid_rate", 0.0129), ("tax.resid_corp_cut", 0.5)]);
    assert_eq!(gdp(&a), gdp(&b));
    let (c, _) = run(6, &[("tax.resid_on", 1.0), ("tax.resid_rate", 0.0129)]);
    let resid: f64 = c.iter().map(|x| x.rev_resid).sum();
    let ct_a: f64 = a.iter().map(|x| x.rev_corp_tax).sum();
    let ct_c: f64 = c.iter().map(|x| x.rev_corp_tax).sum();
    assert!(resid > 0.0 && a.iter().all(|x| x.rev_resid == 0.0));
    assert!(ct_c < 0.6 * ct_a && ct_c > 0.4 * ct_a, "{ct_c} vs {ct_a}");
    for x in &c {
        assert!((x.fiscal_revenue - x.fiscal_balance - x.fiscal_expenditure).abs() < 1e-6);
    }
}

/// A15 (D-282): the fade's informal share counted only the unplaced and unemployed (about a tenth of the general pool), so with the fade on
/// the sharing was dead and `emp_elasticity` 0.5 acted as 1.0. `labour.share_inf_def` 1 counts the informal-type divisions' workers as informal.
#[test]
fn a15_the_work_sharing_fade_sees_the_informal_divisions() {
    let base = [("labour.on", 1.0), ("labour.share_fade", 1.0)];
    let with = |extra: &[(&str, f64)]| {
        let mut p = base.to_vec();
        p.extend_from_slice(extra);
        run(24, &p)
    };
    let (dead, _) = with(&[("labour.emp_elasticity", 0.5)]);
    let (full, _) = run(24, &[("labour.on", 1.0), ("labour.emp_elasticity", 1.0)]);
    assert_eq!(gdp(&dead), gdp(&full), "the old measure kills the fade: 0.5 acts as 1.0");
    let (alive, e) = with(&[("labour.emp_elasticity", 0.5), ("labour.share_inf_def", 1.0)]);
    assert_ne!(gdp(&alive), gdp(&full), "the informal-type divisions keep sharing alive");
    // The pool measured by the new rule is most of the general pool.
    let st = e.state();
    let cfg = e.config();
    let (mut inf, mut lf) = (0.0, 0.0);
    for (k, d) in cfg.labour.divisions.iter().enumerate().filter(|x| !x.1.educated) {
        lf += st.labour.lf[k];
        inf += if econ_labour::informal_work(&d.id) { (st.labour.lf[k] - st.labour.emp_public[k]).max(0.0) } else { st.labour.informal[k] + st.labour.unemployed[k] };
    }
    println!("informal share {:.3}", inf / lf);
    assert!(inf / lf > 0.8 && inf / lf <= 1.0 + 1e-9, "{}", inf / lf);   // 1.0 here: the bare engine has no public posts; v3 feeds them (about 0.91)
}
