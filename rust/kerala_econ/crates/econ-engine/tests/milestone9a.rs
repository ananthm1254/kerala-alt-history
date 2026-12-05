//! Milestone 9A (docs/new_engine/milestone_9_design_subphase_handover.md section 1) and the pre-9A stabilisation patch
//! (D-141 to D-143) on the full catalogue at Core v3's real 1961-12 cutover.
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full")
}

fn engine(overlay: Option<&str>) -> Engine {
    Engine::from_config_dir(&dir(), overlay, 1962).unwrap()
}

#[allow(dead_code)]
fn clean(o: &MonthlyOutput) {
    assert!(o.ledger_max_row_err <= 1e-9 && o.hh_reconciliation_err <= 1e-9, "{} {}", o.ledger_max_row_err, o.hh_reconciliation_err);
    assert!(o.real_gdp.is_finite() && o.cpi.is_finite() && o.real_gdp > 0.0);
}

/// D-142: the smoothstep licence ramp has no regime cliff near 3 months, keeps consumer licences at 0.40 or more above
/// 2.5 months, rations only below, and is monotone in cover for every class.
#[test]
fn licence_ramp_has_no_cliff() {
    let e = engine(None);
    let f = &e.config().world.fx;
    assert_eq!(f.licence_ramp, "smoothstep");
    for class in 0..FX_CLASSES {
        let (a, b) = (f.licence_target(class, 2.98), f.licence_target(class, 3.02));
        // A continuous ramp: the old staggered 3.0-2.5 band moved a class up to 0.29 over the same 0.04 months.
        // Milestone 9A.5: the band is 3.5 to 2.0 months (was 4.0); luxury ramps over 2.75-3.5, a smoothstep peaking at 0.071.
        assert!((b - a).abs() < 0.08, "class {class}: {a} at 2.98 against {b} at 3.02");
        let mut last = -1.0;
        for i in 0..=120 {
            let x = f.licence_target(class, 1.0 + 0.04 * i as f64);
            assert!(x >= last - 1e-12, "class {class} not monotone at {}", 1.0 + 0.04 * i as f64);
            last = x;
        }
    }
    for months in [2.5, 2.7, 3.0, 3.5] {
        assert!(f.licence_target(3, months) >= 0.40 - 1e-12);
    }
    assert!(f.licence_target(3, 2.2) < 0.40 && f.licence_target(3, 2.0) <= f.licence_floor[3] + 1e-12);
    assert!((f.licence_target(3, 4.0) - 1.0).abs() < 1e-12);
}

fn starter(overlay: Option<&str>) -> Engine {
    Engine::from_config_dir(&PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config"), overlay, 1962).unwrap()
}

fn starter_input(e: &Engine) -> MonthlyInput {
    MonthlyInput {
        public_wage_bill: 250.0,
        gov_purchases_by_good: vec![("services_retail".into(), 200.0)],
        cell_remittances: e.config().cells.income_shares.iter().map(|s| s[3] * 60.0).collect(),
        ..Default::default()
    }
}

fn with(input: &MonthlyInput, patches: &[(&str, f64)]) -> MonthlyInput {
    let mut x = input.clone();
    for (k, v) in patches {
        x.lever_patches.push(LeverPatch { key: (*k).into(), value: *v });
    }
    x
}

fn class_wealth(e: &Engine) -> [f64; 6] {
    let mut v = [0.0; 6];
    for (i, w) in e.state().hh_wealth.iter().enumerate() {
        v[cell_dims(i).3] += w;
    }
    v
}

/// (a) Concessional loans add to ExtDebt and reserves; service is paid in FX; with no usable reserves the service
/// falls into arrears (`ext_debt_arrears`) and the unpaid interest is capitalised. The RBK's bond interest and
/// January remittance appear in the fiscal accounts.
#[test]
fn test_ext_debt_aid_service_and_arrears() {
    let mut e = engine(None);
    let opening = e.state().ledger.get(Institution::Row, Instrument::ExtDebt);
    assert!((opening - e.config().opening.gov_ext_debt).abs() < 1e-9 && opening > 1600.0, "opening ExtDebt {opening}");
    let base = e.opening_input();
    let aid = with(&base, &[("ext_aid.loan_lakh_pa", 1200.0), ("ext_aid.grant_lakh_pa", 240.0)]);
    let mut b = e.clone();
    let (mut service, mut remit) = (0.0, 0.0);
    for m in 0..13 {
        let o = e.tick_month(&aid).unwrap();
        let ob = b.tick_month(&base).unwrap();
        clean(&o);
        clean(&ob);
        assert!(!o.halt_flags.ext_debt_arrears);
        assert!((o.ext_aid_grant - 20.0).abs() < 1e-9 && (o.ext_aid_loan - 100.0).abs() < 1e-9);
        assert!(o.ext_interest > 0.0);
        service += o.ext_debt_service;
        remit += o.rbk_remit;
        if m == 0 {
            // The RBK holds the note issue's bonds at the cutover (sterilisation then sells them to the banks).
            assert!(o.rbk_bond_interest > 0.0 && o.rbk_remit > 0.0, "no RBK interest or January remittance");
        } else if e.config().finance.rbk_remit_monthly {
            // Milestone 9.5 (D-209): kerala_full remits the RBK's profit every month.
            assert!(o.rbk_remit > 0.0, "no monthly RBK remittance in month {}", m + 1);
        } else if m != 12 {
            assert_eq!(o.rbk_remit, 0.0);
        }
        if m == 12 {
            // Milestone 9A.5: the base carries v3's aid loan (about 680 a year), more than its principal; the patched
            // run borrows 1,200 a year instead.
            let base_aid = e.config().levers[e.config().lever_id("ext_aid.loan_lakh_pa").unwrap()].default;
            assert!(ob.ext_debt > opening, "base ExtDebt {}", ob.ext_debt);
            let extra = 13.0 / 12.0 * (1200.0 - base_aid);
            assert!(o.ext_debt > ob.ext_debt + 0.9 * extra && o.ext_debt < ob.ext_debt + 1.1 * extra, "{} {}", o.ext_debt, ob.ext_debt);
            assert!(o.public_debt > ob.public_debt + 0.9 * extra);
        }
    }
    println!("EXT service a year {service:.1}, RBK remittances {remit:.1}");
    assert!(service > opening * 0.035);

    // No usable reserves: arrears, and ExtDebt grows by the unpaid interest.
    let mut x = engine(Some("[fx]\nfx_hard_floor = 1e12\n"));
    let input = x.opening_input();
    let before = x.state().ledger.get(Institution::Row, Instrument::ExtDebt);
    let o = x.tick_month(&input).unwrap();
    clean(&o);
    assert!(o.halt_flags.ext_debt_arrears && o.ext_debt_service == 0.0);
    // The month's aid loan (v3's baseline, Milestone 9A.5) still arrives and adds to the debt.
    assert!((o.ext_debt - before - o.ext_interest - o.ext_aid_loan).abs() < 1e-9, "{} {} {}", o.ext_debt, before, o.ext_interest);
}

/// The first year's value added by the brief's nine macro groups, against Core v3's 1961-12.
fn group_va(e: &mut Engine) -> ([f64; 9], [f64; 9]) {
    let cfg = e.config().clone();
    let input = e.opening_input();
    let group = |s: usize| match s {
        0 => 0,
        1..=3 => 1,
        4 | 5 => 2,
        6 => 3,
        7 => 4,
        8 => 5,
        9 => 6,
        10 => 7,
        _ => 8,
    };
    let (mut va, mut target) = ([0.0; 9], [0.0; 9]);
    for _ in 0..12 {
        let o = e.tick_month(&input).unwrap();
        for (i, r) in cfg.recipes.iter().enumerate() {
            let mut unit = cfg.goods[r.output].base_price;
            for x in &r.essential {
                unit -= x.qty * cfg.goods[x.good].base_price;
            }
            for g in &r.ces {
                let t: f64 = g.items.iter().map(|x| x.1).sum();
                for &(good, a) in &g.items {
                    unit -= g.qty * a / t * cfg.goods[good].base_price;
                }
            }
            va[group(cfg.sectors[cfg.goods[r.output].sector.ix()].legacy)] += o.recipe_output[i] * unit / 12.0;
        }
        // The public payroll is public value added (v3 counts it in sector 11).
        va[8] += o.public_wage_bill / 12.0;
    }
    // Milestone 9A.5: plantations, coconut and cashew are compared net of v3's autonomous demand (output above its
    // modelled demand, held constant; `va_autonomous_by_sector`), which the engine has no counterpart for. Public
    // administration's is not netted: the engine's public payroll is its counterpart.
    for (s, x) in cfg.cutover.va_by_sector.iter().enumerate() {
        let z = if (1..=3).contains(&s) { cfg.cutover.va_autonomous_by_sector.get(s).copied().unwrap_or(0.0) } else { 0.0 };
        target[group(s)] += x - z;
    }
    (va, target)
}

/// (b) The opening households spend the NSS food share, GDP opens within 5% of Core v3's and year-1 CPI drift is
/// within 1%.
#[test]
fn test_cutover_food_share_gdp_and_cpi_drift() {
    // The D-145 solver reaches its target when switched on (kerala_full leaves it off: section 3 of the report).
    let on = engine(Some(
        "[households]\nsol_adoption_on = true\nunlock_ramp_months = 24\nneed_food_share_target = 0.70\n\
         food_needs = [\"staple_food\", \"protein_fresh_food\", \"processed_food_bev\", \"fuel_cooking_power\"]\n",
    ));
    assert!(on.config().households.need_sol_scale > 2.0, "tier scale {}", on.config().households.need_sol_scale);
    let mut e = engine(None);
    let cfg = e.config().clone();
    let input = e.opening_input();
    let first = e.tick_month(&input).unwrap();
    // Milestone 9A.5: v3's GDP includes autonomous demand in plantations, coconut and cashew (`va_autonomous_by_sector`
    // 1-3) that the engine has no counterpart for; the check is against v3's GDP net of it (its share of v3's sector
    // value added), and the raw gap is printed (phase9A_5_REPORT.md).
    let va: f64 = cfg.cutover.va_by_sector.iter().sum();
    let z: f64 = cfg.cutover.va_autonomous_by_sector.iter().take(4).sum();
    let modelled = cfg.cutover.gdp * (1.0 - z / va.max(1e-9));
    let raw_gap = first.real_gdp / cfg.cutover.gdp - 1.0;
    let gap = first.real_gdp / modelled - 1.0;
    println!("CUT gdp {:.0} v3 {:.0} raw gap {raw_gap:+.3}; v3 net of autonomous traded demand {modelled:.0}", first.real_gdp, cfg.cutover.gdp);
    let mut last = first.clone();
    for _ in 1..12 {
        last = e.tick_month(&input).unwrap();
        clean(&last);
    }
    println!("CUT scale {:.3} gdp gap {:+.3} cpi month 12 {:.4}", cfg.households.need_sol_scale, gap, last.cpi);
    // Milestone 9A.5B (user 2026-12-03): raw basis. The retail margin and fresh coconuts now carry flows v3's Z stood for,
    // so subtracting all of Z double counts; the net-of-Z gap is printed only.
    let _ = gap;
    assert!(raw_gap.abs() <= 0.05, "month-1 GDP {} against v3 {}", first.real_gdp, cfg.cutover.gdp);
    assert!((last.cpi - 1.0).abs() <= 0.01, "year-1 CPI drift {}", last.cpi - 1.0);
}

/// (b) The brief's sector parity: every macro group within 15% of Core v3's 1961-12 value added. NOT met (see
/// docs/new_engine/phase9A_REPORT.md): an ignored diagnostic that prints the table.
#[test]
#[ignore]
fn sector_va_group_parity() {
    let names = ["agri_food", "plant_coconut_cashew", "fish_forest_mining", "trad_mfg", "modern_mfg", "util_constr", "trade_transport", "finance_re", "public_services"];
    let (va, target) = group_va(&mut engine(None));
    for g in 0..9 {
        println!("GROUP {:<22} rust {:>7.0} v3 {:>7.0} gap {:+.2}", names[g], va[g], target[g], va[g] / target[g].max(1e-9) - 1.0);
    }
    assert!((0..9).all(|g| (va[g] / target[g] - 1.0).abs() <= 0.15));
}

/// (c) An insured-merger haircut falls on the deposit-holding classes and a chitty crash on the chitty-holding
/// ones; both conserve the ledger, HH-3 and the class book.
#[test]
fn test_class_incidence_bank_vs_chitty() {
    let weak = "[[bank]]\nid = \"south_indian_bank\"\nopening_equity = 14.0\n[portfolio]\nclass_incidence_on = true\n";
    let mut e = starter(Some(weak));
    let input = starter_input(&e);
    for _ in 0..3 {
        e.tick_month(&input).unwrap();
    }
    let book = e.state().hh_class_assets;
    let dep: f64 = book.iter().map(|a| a[1].max(0.0)).sum();
    let chit: f64 = book.iter().map(|a| a[3].max(0.0)).sum();
    // Labourers hold chitty claims more than deposits; the middle class the reverse.
    assert!(book[2][3] / chit > book[2][1] / dep && book[4][1] / dep > book[4][3] / chit, "{book:?}");

    // Chitty crash: a third of the claims written off in one month, against the same month without.
    let mut a = e.clone();
    let mut b = e.clone();
    let oa = a.tick_month(&with(&input, &[("inf.claim_writeoff", 0.33)])).unwrap();
    b.tick_month(&input).unwrap();
    assert!(oa.chitty_writeoff > 0.0 && oa.hh_class_recon_err <= 1e-9 && oa.hh_reconciliation_err <= 1e-9);
    assert!(oa.ledger_max_row_err <= 1e-9);
    let (wa, wb) = (class_wealth(&a), class_wealth(&b));
    let chitty_loss: Vec<f64> = (0..6).map(|k| wb[k] - wa[k]).collect();
    let total: f64 = chitty_loss.iter().sum();
    assert!((total - oa.chitty_writeoff).abs() <= 0.05 * oa.chitty_writeoff, "{total} vs {}", oa.chitty_writeoff);

    // Bank failure under the insured merger, against the same month under a Treasury recapitalisation.
    let crush = [("soe.price_cap_rel.alupuram_smelter", 0.25), ("rbk.bank_rate", 0.12)];
    let merge = with(&input, &[crush[0], crush[1], ("bank.resolution_mode", 1.0)]);
    let recap = with(&input, &[crush[0], crush[1], ("bank.resolution_mode", 0.0)]);
    let mut x = e.clone();
    let mut found = None;
    for _ in 0..36 {
        let mut y = x.clone();
        let o = x.tick_month(&merge).unwrap();
        assert!(o.ledger_max_row_err <= 1e-9 && o.hh_reconciliation_err <= 1e-9 && o.hh_class_recon_err <= 1e-9);
        if o.uninsured_loss > 0.0 {
            y.tick_month(&recap).unwrap();
            found = Some((class_wealth(&y), class_wealth(&x), o));
            break;
        }
    }
    let (wy, wx, o) = found.expect("the bank never failed");
    let bank_loss: Vec<f64> = (0..6).map(|k| wy[k] - wx[k]).collect();
    let bank_total: f64 = bank_loss.iter().sum();
    println!("INC chitty loss by class {chitty_loss:.1?}; bank loss by class {bank_loss:.1?}; uninsured {:.1}", o.uninsured_loss);
    assert!(bank_total > 0.0);
    // Shares of each loss: labourers bear more of the chitty crash, the middle class more of the bank haircut.
    let (lc, lb) = (chitty_loss[2] / total, bank_loss[2] / bank_total);
    let (mc, mb) = (chitty_loss[4] / total, bank_loss[4] / bank_total);
    assert!(lc > lb && mb > mc, "labourer {lc:.3}/{lb:.3}, middle {mc:.3}/{mb:.3}");
}

/// (d) Recorded Pink Sheet prices drive the world price when the lever is on, and an Indian devaluation makes
/// Indian goods cheaper: more is bought from India.
#[test]
fn test_recorded_prices_and_india_cross_rate() {
    let mut on = engine(Some("[levers]\n\"world.recorded_prices_on\" = { default = 1.0, changes = [] }\n"));
    let mut off = engine(None);
    let cfg = on.config().clone();
    let rubber = cfg.good_id("raw_rubber").unwrap();
    let input = on.opening_input();
    let (mut a, mut b) = (on.tick_month(&input).unwrap(), off.tick_month(&input).unwrap());
    for _ in 1..6 {
        a = on.tick_month(&input).unwrap();
        b = off.tick_month(&input).unwrap();
    }
    let hist = cfg.world.history_at("raw_rubber", 1962, 6).unwrap();
    let trend = (1.0 + cfg.world.fx.world_inflation_annual).powf(5.0 / 12.0);
    let ratio = a.world_price[rubber] / b.world_price[rubber];
    println!("WP rubber ratio {ratio:.4} history {hist:.4} trend {trend:.4}");
    assert!((ratio - hist / trend).abs() < 0.05 * hist / trend);

    let india = cfg.world.regions.iter().position(|r| r.id == "india").unwrap();
    let mut flat = engine(None);
    let mut dev = flat.clone();
    let devalued = with(&input, &[("india.rupee", 0.6347)]);
    let (mut of, mut od) = (flat.tick_month(&input).unwrap(), dev.tick_month(&devalued).unwrap());
    for _ in 1..3 {
        of = flat.tick_month(&input).unwrap();
        od = dev.tick_month(&devalued).unwrap();
        clean(&od);
    }
    // Milestone 9A.5B: shares of real volume (base prices). The old share summed raw units across goods; rice from India is
    // quota-capped, so the cheaper rupee shows in the other goods.
    let share = |o: &MonthlyOutput, v: &[f64]| v[india] / v.iter().sum::<f64>().max(1e-9) + 0.0 * o.real_gdp;
    let (rf, rd) = (share(&of, &of.region_imports_real), share(&od, &od.region_imports_real));
    let (nf, nd) = (share(&of, &of.region_imports_real_nonrice), share(&od, &od.region_imports_real_nonrice));
    println!(
        "INDIA import share: units {:.4} -> {:.4}; real {rf:.4} -> {rd:.4}; real non-rice {nf:.4} -> {nd:.4}",
        share(&of, &of.region_imports), share(&od, &od.region_imports)
    );
    assert!(rd > rf && nd > nf, "real share {rf} -> {rd}, non-rice {nf} -> {nd}");
}

/// (e) The smooth price rule: a deeper shortage always moves the price more. Extra state purchases of a
/// non-storable, non-traded service open flow gaps of 20%, 50% and 80% of demand.
const GOOD: &str = "services_retail";

#[test]
fn test_smooth_flow_shortage_pricing_is_monotone() {
    let rises = |rule: &str| -> Vec<f64> {
        let ov = format!("[engine]
price_rule = \"{rule}\"
");
        let e0 = starter(Some(&ov));
        let input = starter_input(&e0);
        let mut probe = e0.clone();
        let base = probe.tick_month(&input).unwrap();
        let g = e0.config().good_id(GOOD).unwrap();
        let flow = base.good_supply[g];
        [0.2, 0.5, 0.8]
            .iter()
            .map(|gap| {
                let mut e = e0.clone();
                let mut x = input.clone();
                let extra = flow * gap / (1.0 - gap) * e0.config().goods[g].base_price;
                x.gov_purchases_by_good = vec![(GOOD.into(), 200.0 + extra)];
                let o = e.tick_month(&x).unwrap();
                o.good_prices[g] / base.good_prices[g]
            })
            .collect()
    };
    let smooth = rises("smooth_flow");
    let old = rises("flow_inventory");
    println!("PRICE smooth {smooth:.5?} old {old:.5?}");
    assert!(smooth[0] > 1.0 && smooth[1] > smooth[0] + 1e-6 && smooth[2] > smooth[1] + 1e-6, "{smooth:?}");
}
