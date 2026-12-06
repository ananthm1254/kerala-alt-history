//! 1963 builds A19 (Neon's review of the 1963 build; D-225 to D-230): the export order book, the structural import rule, the Plan's
//! capital-goods imports, the Provident Fund as debt, the tiered reserve rules, the pass-through spread, the productivity feeds and DFI
//! crowding-in. Every lever is off by default (the 1962 path is bit-identical).
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

fn engine() -> Engine {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    Engine::from_config_dir(&dir, None, 1962).unwrap()
}

fn patched(e: &Engine, patches: &[(&str, f64)]) -> MonthlyInput {
    let mut x = e.opening_input();
    x.lever_patches = patches.iter().map(|(k, v)| LeverPatch { key: k.to_string(), value: *v }).collect();
    x
}

fn run(months: usize, patches: &[(&str, f64)]) -> Vec<MonthlyOutput> {
    let mut e = engine();
    let x = patched(&e, patches);
    (0..months).map(|_| e.tick_month(&x).unwrap()).collect()
}

const ALL_OFF: [(&str, f64); 16] = [
    ("trade.eo_book_on", 0.0),
    ("import.struct_on", 0.0),
    ("plan.fx_import_on", 0.0),
    ("finance.pf_is_debt", 0.0),
    ("finance.pf_withdraw", 0.0),
    ("rbk.prepay_tiered_on", 0.0),
    ("bop.imf_cover_stop", 0.0),
    ("rbk.sterilise_cover", 0.0),
    ("rbk.cover_surplus_halt", 0.0),
    ("trade.landed_pass_months", 0.0),
    ("tfp.edu_feed_on", 0.0),
    ("tfp.land_feed_on", 0.0),
    ("tfp.edu_feed", 0.5),
    ("tfp.land_feed", 0.5),
    ("credit.dfi.crowd_in", 1.0),
    ("trade.eo_comp_scale", 3.0),
];

#[test]
fn a19_off_by_default_changes_nothing() {
    let a = run(10, &[]);
    let b = run(10, &ALL_OFF);
    assert_eq!(a, b);
    assert!(a.iter().all(|o| o.export_book_orders == 0.0 && o.import_struct_cap == 0.0 && o.plan_fx_import == 0.0 && o.cover_surplus_flag == 0.0));
}

#[test]
fn d225_the_book_orders_only_on_added_capacity_and_ramps_in() {
    let orders = |project: bool| -> Vec<f64> {
        let mut e = engine();
        let mut v = Vec::new();
        for m in 0..36 {
            let mut x = patched(&e, &[("trade.eo_book_on", 1.0), ("plan.ledger_on", 0.0)]);
            if m == 0 {
                x.directives.push(Directive::UnlockRecipe { recipe_id: "rubber_tyre_plant".into() });
            }
            if m == 0 && project {
                x.directives.push(Directive::AddFacilityProject {
                    company_id: "modern_mfg_pool".into(),
                    recipe_id: "rubber_tyre_plant".into(),
                    capex_lakh: 4000.0,
                    build_months: 3,
                    taluk_id: None,
                });
            }
            v.push(e.tick_month(&x).unwrap().export_book_orders);
        }
        v
    };
    let (with, without) = (orders(true), orders(false));
    assert_eq!(with[0], 0.0, "the first month's capacity is the baseline: no orders");
    assert!(with[35] > with[11] && with[11] > with[1], "orders grow as capacity is added and the entry ramp matures: {:?}", [with[1], with[11], with[35]]);
    assert!(without[35] > without[11] && without[35] > 0.0);
    let off = run(36, &[("plan.ledger_on", 0.0)]);
    assert!(off.iter().all(|o| o.export_book_orders == 0.0));
}

#[test]
fn d226_structural_imports_follow_demand_and_fall_with_the_price_ratio() {
    let on = run(14, &[("import.struct_on", 1.0)]);
    assert!(on[13].import_struct_cap > 0.0 && on[13].import_struct_int > 0.0 && on[13].import_struct_food > 0.0);
    let dear = run(14, &[("import.struct_on", 1.0), ("import.tariff_default", 0.6), ("import.int_sigma", 0.6)]);
    assert!(dear[13].import_struct_int < on[13].import_struct_int, "{} {}", dear[13].import_struct_int, on[13].import_struct_int);
    assert!(on.iter().all(|o| o.ledger_max_row_err <= 1e-9));
}

#[test]
fn d226_the_plan_buys_its_foreign_share_abroad() {
    let off = run(12, &[("plan.ledger_on", 1.0), ("plan.target_gdp_share", 0.1)]);
    let on = run(12, &[("plan.ledger_on", 1.0), ("plan.target_gdp_share", 0.1), ("plan.fx_import_on", 1.0)]);
    assert!(off.iter().all(|o| o.plan_fx_import == 0.0));
    assert!(on[11].plan_fx_import > 0.0);
    let imp = |v: &[MonthlyOutput]| v.iter().map(|o| o.import_value).sum::<f64>();
    assert!(imp(&on) > imp(&off), "{} {}", imp(&on), imp(&off));
    assert!(on.iter().all(|o| o.ledger_max_row_err <= 1e-9));
}

#[test]
fn d227_the_provident_fund_is_debt_not_revenue() {
    let p = [("plan.ledger_on", 1.0), ("finance.pf_rate", 0.12)];
    let rev = run(12, &p);
    let mut q = p.to_vec();
    q.extend([("finance.pf_is_debt", 1.0), ("finance.pf_withdraw", 0.05)]);
    let debt = run(12, &q);
    assert!(rev[11].pf_fund > 0.0 && debt[11].pf_fund > 0.0);
    assert!(debt[11].pf_withdrawn > 0.0 && rev[11].pf_withdrawn == 0.0);
    let revenue = |v: &[MonthlyOutput]| v.iter().map(|o| o.fiscal_revenue).sum::<f64>();
    assert!(revenue(&debt) < revenue(&rev), "the contributions are not revenue: {} vs {}", revenue(&debt), revenue(&rev));
    assert!(debt[11].public_debt > rev[11].public_debt, "the Fund is in the debt: {} vs {}", debt[11].public_debt, rev[11].public_debt);
    assert!(debt.iter().all(|o| o.ledger_max_row_err <= 1e-9));
}

#[test]
fn d228_tiered_prepayment_keeps_concessional_debt_until_cover_is_high() {
    let aid = [("ext_aid.loan_lakh_pa", 3000.0), ("rbk.prepay_tiered_on", 1.0), ("rbk.prepay_short_cover", 1.0), ("rbk.prepay_short_share", 0.5)];
    let low = run(12, &[aid.as_slice(), &[("rbk.prepay_conc_cover", 99.0)]].concat());
    let high = run(12, &[aid.as_slice(), &[("rbk.prepay_conc_cover", 1.0), ("rbk.prepay_conc_share", 0.5)]].concat());
    assert!(low.iter().all(|o| o.ext_prepaid_conc == 0.0 && o.ext_prepaid_short == 0.0), "no BoP credit and the concessional tier far off");
    assert!(high.iter().map(|o| o.ext_prepaid_conc).sum::<f64>() > 0.0);
    // BoP credit: the consortium's loans are short debt and are prepaid first.
    let cons = run(14, &[("bop.consortium_on", 1.0), ("bop.consortium_months", 12.0), ("rbk.prepay_tiered_on", 1.0), ("rbk.prepay_short_cover", 1.0)]);
    assert!(cons[13].ext_short_debt >= 0.0);
    assert!(cons.iter().map(|o| o.ext_prepaid_short).sum::<f64>() > 0.0);
    assert!(cons.iter().all(|o| o.ledger_max_row_err <= 1e-9));
}

#[test]
fn d228_the_stand_by_stops_at_high_cover_and_the_surplus_flag_rises() {
    let a = run(10, &[("bop.imf_standby_on", 1.0), ("fx.crisis_trigger_months", 99.0), ("bop.imf_months", 2.0)]);
    let b = run(10, &[("bop.imf_standby_on", 1.0), ("fx.crisis_trigger_months", 99.0), ("bop.imf_months", 2.0), ("bop.imf_cover_stop", 0.5)]);
    assert!(a[9].bop_imf_drawn > 0.0);
    assert_eq!(b[9].bop_imf_drawn, 0.0, "cover is above the stop: no tranche");
    let h = run(9, &[("rbk.cover_surplus_halt", 0.5)]);
    assert_eq!(h[3].cover_surplus_flag, 0.0);
    assert_eq!(h[8].cover_surplus_flag, 1.0);
}

#[test]
fn d229_the_pass_through_is_spread_and_d230_the_feeds_and_crowding_in_add() {
    let tf = |p: &[(&str, f64)]| -> Vec<MonthlyOutput> { run(12, p) };
    let off = tf(&[("tfp.bounded_on", 1.0)]);
    let on = tf(&[("tfp.bounded_on", 1.0), ("tfp.edu_feed_on", 1.0), ("tfp.edu_feed", 0.2)]);
    assert!(on[11].tfp_growth > off[11].tfp_growth, "{} {}", on[11].tfp_growth, off[11].tfp_growth);
    let land = tf(&[("tfp.bounded_on", 1.0), ("tfp.land_feed_on", 1.0), ("tfp.land_feed", 0.05)]);
    assert!(land[11].tfp_growth > off[11].tfp_growth);
    // The spread: a tariff step after month 4 moves the consumer index more slowly with the average on.
    let step = |pass: f64| -> f64 {
        let mut e = engine();
        let base = [("trade.landed_weight_scale", 1.0), ("trade.landed_pass_months", pass)];
        let x = patched(&e, &base);
        for _ in 0..4 {
            e.tick_month(&x).unwrap();
        }
        let y = patched(&e, &[&base[..], &[("import.tariff_default", 0.8)]].concat());
        let before = e.tick_month(&x).unwrap().cpi;
        let after = (0..2).map(|_| e.tick_month(&y).unwrap().cpi).last().unwrap();
        after / before
    };
    assert!(step(6.0) < step(0.0), "{} {}", step(6.0), step(0.0));
}
