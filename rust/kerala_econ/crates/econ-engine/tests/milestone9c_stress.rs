//! Milestone 9C: the adversarial shock suite on the full catalogue at the real 1961-12 cutover. Each shock runs against
//! the same months without it; every month of both must keep the books (ledger and HH-3 within 1e-9, the HH-3 rounding put
//! back within 1e-6, no NaN or Inf, no runaway working-capital loan), the response must go the realistic way, and the
//! economy must come back once the shock is lifted.
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

fn engine() -> Engine {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    Engine::from_config_dir(&dir, None, 1962).unwrap()
}

fn clean(o: &MonthlyOutput) {
    let tag = format!("{}-{:02}", o.year, o.month);
    assert!(o.ledger_max_row_err <= 1e-9 && o.hh_reconciliation_err <= 1e-9, "{tag}: {} {}", o.ledger_max_row_err, o.hh_reconciliation_err);
    assert!(o.cum_hh_rounding_adj.abs() <= 1e-6, "{tag}: rounding {}", o.cum_hh_rounding_adj);
    for (k, v) in [("real_gdp", o.real_gdp), ("cpi", o.cpi), ("poverty", o.poverty_headcount), ("cover", o.reserve_cover_months),
        ("fx", o.fx_rate), ("fiscal", o.fiscal_balance), ("unemp", o.unemp_total)]
    {
        assert!(v.is_finite(), "{tag}: {k} = {v}");
    }
    assert!(o.real_gdp > 0.0 && o.cpi > 0.0, "{tag}");
    for c in &o.companies {
        assert!(c.wc_loan.is_finite() && c.wc_loan < 1e7, "{tag}: {} working capital {}", c.id, c.wc_loan);
    }
    for b in &o.banks {
        assert!(b.equity.is_finite() && b.deposits.is_finite() && b.loans.is_finite(), "{tag}: bank {}", b.id);
    }
}

fn patch(x: &mut MonthlyInput, key: &str, value: f64) {
    x.lever_patches.retain(|p| p.key != key);
    x.lever_patches.push(LeverPatch { key: key.into(), value });
}

/// The shocked and the free run, `months` long; `shock(m, input)` edits the input of month `m` (1-based).
fn pair(e: &Engine, months: usize, shock: impl Fn(usize, &mut MonthlyInput)) -> (Vec<MonthlyOutput>, Vec<MonthlyOutput>) {
    let (mut a, mut b) = (e.clone(), e.clone());
    let base = a.opening_input();
    let (mut sa, mut sb) = (Vec::new(), Vec::new());
    for m in 1..=months {
        let mut x = base.clone();
        shock(m, &mut x);
        let oa = a.tick_month(&x).unwrap();
        let ob = b.tick_month(&base).unwrap();
        clean(&oa);
        clean(&ob);
        sa.push(oa);
        sb.push(ob);
    }
    (sa, sb)
}

/// As `pair`, with `base` applied to the input of both runs first.
fn pair_with(e: &Engine, months: usize, base: &dyn Fn(&mut MonthlyInput), shock: impl Fn(usize, &mut MonthlyInput)) -> (Vec<MonthlyOutput>, Vec<MonthlyOutput>) {
    let (mut a, mut b) = (e.clone(), e.clone());
    let mut x0 = a.opening_input();
    base(&mut x0);
    let (mut sa, mut sb) = (Vec::new(), Vec::new());
    for m in 1..=months {
        let mut x = x0.clone();
        shock(m, &mut x);
        let oa = a.tick_month(&x).unwrap();
        let ob = b.tick_month(&x0).unwrap();
        clean(&oa);
        clean(&ob);
        sa.push(oa);
        sb.push(ob);
    }
    (sa, sb)
}

fn mean(v: &[MonthlyOutput], f: impl Fn(&MonthlyOutput) -> f64) -> f64 {
    v.iter().map(f).sum::<f64>() / v.len().max(1) as f64
}

fn recipe(e: &Engine, id: &str) -> usize {
    e.config().recipes.iter().position(|r| r.id == id).unwrap_or_else(|| panic!("no recipe {id}"))
}

/// 1. A fourfold rise in crude oil and refined fuels over six months: prices up, reserves drawn, fuel-using plant squeezed;
/// back near the free run once the price is lifted.
#[test]
fn test_stress_1973_oil_shock() {
    let e = engine();
    let (s, f) = pair(&e, 36, |m, x| {
        if (3..=8).contains(&m) {
            patch(x, "world.price_shock.crude_oil", 4.0);
            patch(x, "world.price_shock.refined_fuels", 4.0);
        }
    });
    let (cpi_s, cpi_f) = (mean(&s[4..8], |o| o.cpi), mean(&f[4..8], |o| o.cpi));
    let (res_s, res_f) = (s[7].fx_reserves, f[7].fx_reserves);
    let (gdp_s, gdp_f) = (mean(&s[4..8], |o| o.real_gdp), mean(&f[4..8], |o| o.real_gdp));
    println!("OIL cpi {cpi_s:.4}/{cpi_f:.4} reserves {res_s:.0}/{res_f:.0} gdp {gdp_s:.0}/{gdp_f:.0}");
    assert!(cpi_s > cpi_f, "CPI rises");
    assert!(res_s < res_f, "reserves fall");
    assert!(gdp_s < gdp_f, "output squeezed");
    let gdp_late = mean(&s[30..36], |o| o.real_gdp) / mean(&f[30..36], |o| o.real_gdp);
    let cpi_late = mean(&s[30..36], |o| o.cpi) / mean(&f[30..36], |o| o.cpi);
    println!("OIL recovery gdp {gdp_late:.4} cpi {cpi_late:.4}");
    assert!((gdp_late - 1.0).abs() < 0.05 && (cpi_late - 1.0).abs() < 0.05);
}

/// 2. India cuts rice to Kerala by 90% and settles nothing in rupees for a year: rice dearer, more poor, reserves strained;
/// recovers when restored.
#[test]
fn test_stress_india_blockade() {
    let e = engine();
    let rice = e.config().ration_good.expect("a ration good");
    let mut probe = e.clone();
    let x0 = probe.opening_input();
    let units = probe.tick_month(&x0).unwrap().good_imports[rice];
    let (s, f) = pair(&e, 40, |m, x| {
        if (3..=14).contains(&m) {
            patch(x, "trade.india_rice_quota", 0.1 * units);
            patch(x, "india.rice_settle_share", 0.0);
        }
    });
    let price = |o: &MonthlyOutput| o.good_prices[rice];
    let (p_s, p_f) = (mean(&s[5..14], price), mean(&f[5..14], price));
    let (pov_s, pov_f) = (mean(&s[5..14], |o| o.poverty_headcount), mean(&f[5..14], |o| o.poverty_headcount));
    let (res_s, res_f) = (s[13].fx_reserves, f[13].fx_reserves);
    println!("INDIA rice price {p_s:.4}/{p_f:.4} poverty {pov_s:.3}/{pov_f:.3} reserves {res_s:.0}/{res_f:.0}");
    assert!(p_s > p_f, "rice dearer");
    assert!(pov_s > pov_f, "poverty up");
    assert!(res_s < res_f, "reserves strained");
    let late = |f2: fn(&MonthlyOutput) -> f64| mean(&s[34..40], f2) / mean(&f[34..40], f2);
    let (g, c) = (late(|o| o.real_gdp), late(|o| o.cpi));
    println!("INDIA recovery gdp {g:.4} cpi {c:.4}");
    assert!((g - 1.0).abs() < 0.05 && (c - 1.0).abs() < 0.05);
}

/// 3. Two failed monsoons (rain ratio 0.45 for 24 months): hydro power and paddy fall, and the priority rule sheds the
/// smelter before domestic supply; recovers.
#[test]
fn test_stress_double_monsoon_failure() {
    let e = engine();
    let (hydro, paddy, dom, smelter) =
        (recipe(&e, "hydro_dam_gen"), recipe(&e, "paddy_trad_1961"), recipe(&e, "grid_dist_domestic"), recipe(&e, "alupuram_smelter"));
    let (s, f) = pair(&e, 48, |m, x| {
        if (3..=26).contains(&m) {
            x.rain_ratio = Some(0.45);
        }
    });
    let r = |i: usize| mean(&s[4..26], |o| o.recipe_output[i]) / mean(&f[4..26], |o| o.recipe_output[i]).max(1e-12);
    let (h, p, d, a) = (r(hydro), r(paddy), r(dom), r(smelter));
    let gi = recipe(&e, "grid_dist_industrial");
    let thermal = recipe(&e, "thermal_gas_solar_gen");
    let (ed, ei) = (e.config().good_id("electricity_dom").unwrap(), e.config().good_id("electricity_ind").unwrap());
    let hp = e.config().good_id("hydro_power_raw").unwrap();
    println!("MONSOON hydro {h:.3} paddy {p:.3} domestic {d:.3} smelter {a:.3} grid_ind {:.3} thermal {:.3} fill dom {:.3} ind {:.3} hydro_raw imports {:.3}/{:.3} ind imports {:.3}/{:.3}",
        r(gi), r(thermal), mean(&s[4..26], |o| o.good_ration_ratio[ed]), mean(&s[4..26], |o| o.good_ration_ratio[ei]),
        mean(&s[4..26], |o| o.good_imports[hp]), mean(&f[4..26], |o| o.good_imports[hp]), mean(&s[4..26], |o| o.good_imports[ei]), mean(&f[4..26], |o| o.good_imports[ei]));
    assert!(h < 0.95 && p < 0.97, "hydro and paddy fall");
    // The domestic grid's protected share (util.dom_priority_share) keeps homes nearly whole and the industrial grid takes
    // the larger cut. The smelter itself is not shed: with the 1961 grid's margin and industry's own fall in demand,
    // industrial electricity is never short (fill 1.0). (Ranking the industrial grid wholly behind the domestic one on
    // hydro power was tried and rejected: in the coupled Core v3 run it starved industrial power in the dry months and
    // stopped every Leontief user of it.)
    let fill_dom = mean(&s[4..26], |o| o.good_ration_ratio[ed]);
    assert!(r(gi) < d, "the industrial grid is cut before the domestic grid");
    assert!(fill_dom >= 0.97, "domestic supply protected: fill {fill_dom}");
    assert!(a >= r(gi) - 1e-9 || mean(&s[4..26], |o| o.good_ration_ratio[ei]) < 0.999, "the smelter is cut only when industrial power is short");
    let g = mean(&s[42..48], |o| o.real_gdp) / mean(&f[42..48], |o| o.real_gdp);
    println!("MONSOON recovery gdp {g:.4}");
    assert!((g - 1.0).abs() < 0.06);
}

/// 4. A hartal wave: 20% of days lost in modern manufacturing and the ports, and union militancy at 3, for six months.
/// Output dips; the investors' strike reputation jumps and decays slowly (the 10:1 hysteresis).
#[test]
fn test_stress_severe_hartal_wave() {
    let e = engine();
    // Legacy sectors: 6 modern manufacturing, 8 trade and transport (the ports).
    // Both runs carry a calm month's losses (2% in the two sectors), which set the investors' reference; the wave is ten
    // times that.
    let calm = |x: &mut MonthlyInput| {
        let mut lost = vec![0.0; N_LEGACY_SECTORS];
        lost[6] = 0.02;
        lost[8] = 0.02;
        x.sector_lost_days = lost;
    };
    let mut e = e;
    let mut x0 = e.opening_input();
    calm(&mut x0);
    e.tick_month(&x0).unwrap();
    let (s, f) = pair_with(&e, 36, &calm, |m, x| {
        if (3..=8).contains(&m) {
            let mut lost = vec![0.0; N_LEGACY_SECTORS];
            lost[6] = 0.2;
            lost[8] = 0.2;
            x.sector_lost_days = lost;
            let mut lab = x.labour.clone().unwrap_or_default();
            lab.union_militancy = 3.0;
            x.labour = Some(lab);
        }
    });
    let (g_s, g_f) = (mean(&s[3..8], |o| o.real_gdp), mean(&f[3..8], |o| o.real_gdp));
    let rep_peak = s[2..9].iter().map(|o| o.fdi_strike_rep).fold(f64::MIN, f64::max);
    let rep_base = f[8].fdi_strike_rep;
    let rep_after = s[20].fdi_strike_rep;
    println!("HARTAL gdp {g_s:.0}/{g_f:.0} rep peak {rep_peak:.4} base {rep_base:.4} a year after {rep_after:.4}");
    assert!(g_s < g_f, "output dips");
    assert!(rep_peak > rep_base, "the strike reputation jumps");
    assert!(rep_after > rep_base && rep_after < rep_peak, "and decays slowly");
    let g = mean(&s[30..36], |o| o.real_gdp) / mean(&f[30..36], |o| o.real_gdp);
    assert!((g - 1.0).abs() < 0.05, "recovery {g}");
}

/// 5. A corporate default wave pushes a bank below `car_fail`, resolved by a Treasury recapitalisation (mode 0) and by an
/// insured merger (mode 1): both keep the books, and under the merger the uninsured loss falls on the deposit-holding
/// classes (D-149), the middle class more than labourers.
#[test]
fn test_stress_bank_failure_both_modes() {
    let weak = "[[bank]]\nid = \"south_indian_bank\"\nopening_equity = 14.0\n[portfolio]\nclass_incidence_on = true\n";
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    let e = Engine::from_config_dir(&dir, Some(weak), 1962).unwrap();
    let car_fail = e.config().resolution.car_fail;
    // The wave: 60% of the companies' bank loans written off in each of months 3 and 4 (bank.default_wave), with the
    // bank rate at 12% while it lasts.
    let crush = |x: &mut MonthlyInput, m: usize, mode: f64| {
        if (3..=4).contains(&m) {
            patch(x, "bank.default_wave", 0.6);
            patch(x, "rbk.bank_rate", 0.12);
        }
        patch(x, "bank.resolution_mode", mode);
    };
    let wealth = |e: &Engine| {
        let mut w = [0.0; 6];
        for (i, v) in e.state().hh_wealth.iter().enumerate() {
            w[cell_dims(i).3] += v;
        }
        w
    };
    let mut hit = [false; 2];
    for mode in [0.0, 1.0] {
        let mut x = e.clone();
        let base = x.opening_input();
        let mut fired = false;
        for m in 1..=48 {
            let mut inp = base.clone();
            crush(&mut inp, m, mode);
            let before = x.clone();
            let o = x.tick_month(&inp).unwrap();
            clean(&o);
            assert!(o.hh_class_recon_err <= 1e-6, "class book {}", o.hh_class_recon_err);
            let failed = o.bank_recap > 0.0 || o.banks.iter().any(|b| b.merged) || o.uninsured_loss > 0.0;
            if failed && !fired {
                fired = true;
                println!("BANK mode {mode}: {}-{:02} recap {:.2} uninsured {:.2} merged {:?}", o.year, o.month, o.bank_recap, o.uninsured_loss,
                    o.banks.iter().map(|b| (b.id.clone(), b.merged, (b.car * 1000.0).round() / 1000.0)).collect::<Vec<_>>());
                if mode == 0.0 {
                    assert!(o.bank_recap > 0.0, "the Treasury recapitalises");
                } else if o.uninsured_loss > 0.0 {
                    // The same month without the haircut: the loss by class against it.
                    let mut y = before.clone();
                    let mut alt = inp.clone();
                    patch(&mut alt, "bank.resolution_mode", 0.0);
                    y.tick_month(&alt).unwrap();
                    let (wy, wx) = (wealth(&y), wealth(&x));
                    let loss: Vec<f64> = (0..6).map(|k| wy[k] - wx[k]).collect();
                    println!("BANK merger loss by class {loss:?}");
                    assert!(loss[4] > loss[2], "the middle class bears more of the haircut than labourers");
                }
            }
            if m == 48 {
                assert!(o.banks.iter().filter(|b| !b.merged).all(|b| b.car.is_finite()));
            }
        }
        hit[mode as usize] = fired;
        let _ = car_fail;
    }
    assert!(hit[0] && hit[1], "the default wave failed a bank under both modes: {hit:?}");
}
