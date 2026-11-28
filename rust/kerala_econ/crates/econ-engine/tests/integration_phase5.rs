//! Milestone 5A acceptance: the labour market, productivity and construction on the starter fixture.
//! Scenarios and thresholds are the builder's (D-55..). They test mechanisms, not calibrated outcomes.
mod common;
use common::*;
use econ_engine::Engine;
use econ_types::*;

const LABOUR: &str = include_str!("fixtures/labour5.toml");
const WORKS: &str = include_str!("fixtures/works5.toml");

fn base(e: &Engine) -> MonthlyInput {
    let mut i = baseline(e);
    // Indexed payroll (the fixed 250 shrinks public posts in real terms).
    i.public_wage_bill = 0.0;
    patch(&mut i, "pub.employment_growth_annual", 0.02);
    i
}

fn div(e: &Engine, id: &str) -> usize {
    e.config().labour_groups.iter().position(|x| x == id).unwrap()
}

fn mean(v: impl Iterator<Item = f64>) -> f64 {
    let x: Vec<f64> = v.collect();
    x.iter().sum::<f64>() / x.len().max(1) as f64
}

/// Runs `months`, applying `shock` (a working-age override) in month `at` only.
fn run_shock(e: &mut Engine, input: &MonthlyInput, months: usize, at: usize, shock: &dyn Fn(&Engine) -> Vec<f64>) -> Vec<MonthlyOutput> {
    (1..=months)
        .map(|t| {
            let mut i = input.clone();
            if t == at {
                i.labour = Some(LabourInput { working_age_by_div: shock(e), ..Default::default() });
            }
            e.tick_month(&i).unwrap()
        })
        .collect()
}

#[test]
fn test_labour_off_path_unchanged() {
    // The labour overlay with the market switched off reproduces the starter economy.
    let mut a = engine(None);
    let mut b = engine(Some(LABOUR));
    let ia = baseline(&a);
    let mut ib = baseline(&b);
    patch(&mut ib, "labour.on", 0.0);
    for _ in 0..60 {
        let (x, y) = (a.tick_month(&ia).unwrap(), b.tick_month(&ib).unwrap());
        assert_eq!(x.real_gdp, y.real_gdp);
        assert_eq!(x.cpi, y.cpi);
        assert!(y.labour_force.is_empty());
    }
}

#[test]
fn test_sustained_15_year_growth_and_policy_divergence() {
    let mut e = engine(Some(LABOUR));
    let input = base(&e);
    let out = run(&mut e, 180, &input);
    let mut off = engine(None);
    let off_in = baseline(&off);
    let off_out = run(&mut off, 180, &off_in);
    // Growth continues past year 5; the Phase 4.5 economy stalls.
    assert!(out[179].real_gdp >= 1.35 * out[0].real_gdp, "{} vs {}", out[179].real_gdp, out[0].real_gdp);
    assert!(out[179].real_gdp > out[59].real_gdp);
    assert!(off_out[179].real_gdp < 1.35 * off_out[0].real_gdp);
    // Unemployment is in the band through years 3-5; the educated queue is longer than the general one later on.
    let u35 = mean(out[24..60].iter().map(|o| o.unemp_total));
    assert!((0.07..=0.14).contains(&u35), "u years 3-5 {u35}");
    assert!(mean(out[60..].iter().map(|o| o.unemp_ed)) > mean(out[60..].iter().map(|o| o.unemp_gen)));
    for o in &out {
        assert!(o.ledger_max_row_err <= 1e-8 && o.hh_reconciliation_err <= 1e-8);
    }

    // Pro-growth policy: free trade zone, tax holiday, more investment, power capex.
    let mut p = engine(Some(LABOUR));
    let mut pi = base(&p);
    for (k, v) in [("fdi.ftz", 1.0), ("fdi.tax_holiday", 1.0), ("fdi.unrest", 0.0), ("invest.scale", 1.3), ("soe.capex_inject.kseb_power", 30.0)] {
        patch(&mut pi, k, v);
    }
    let pro = run(&mut p, 180, &pi);
    assert!(pro[179].real_gdp > out[179].real_gdp);
    assert!(pro[179].tfp_mean >= out[179].tfp_mean);
    assert!(pro.iter().skip(60).all(|o| o.unemp_ed >= 0.03));
}

#[test]
fn test_educated_queue_and_stem_bottleneck() {
    // +50% graduates at month 12, nothing else: the educated queue lengthens far more than the general pool's.
    let grads = |e: &Engine| {
        let k = div(e, "general_graduates_assoc");
        let mut p = e.state().labour.pop.clone();
        p[k] *= 1.5;
        p
    };
    let mut a = engine(Some(LABOUR));
    let input = base(&a);
    let mut b = engine(Some(LABOUR));
    let ra = run(&mut a, 24, &input);
    let rb = run_shock(&mut b, &input, 24, 12, &grads);
    let (ded, dgen) = (rb[23].unemp_ed - ra[23].unemp_ed, rb[23].unemp_gen - ra[23].unemp_gen);
    assert!(ded > 0.02 && ded > 4.0 * dgen.abs(), "u_ed +{ded}, u_gen +{dgen}");

    // -40% engineers at month 12: their wages outrun farm wages, smelting is skill-capped, and the training
    // pipelines relieve the cap over two years.
    let cut = |e: &Engine| {
        let k = div(e, "engineers_scientists_it");
        let mut p = e.state().labour.pop.clone();
        p[k] *= 0.6;
        p
    };
    let mut c = engine(Some(LABOUR));
    let rc = run_shock(&mut c, &input, 48, 12, &cut);
    let (eng, agri) = (div(&c, "engineers_scientists_it"), div(&c, "agri_fishery_workers"));
    let growth = |r: &[MonthlyOutput], k: usize| r[35].labour_wage[k] / r[11].labour_wage[k];
    assert!(growth(&rc, eng) > growth(&rc, agri) + 0.02, "eng {} agri {}", growth(&rc, eng), growth(&rc, agri));
    let smelt = c.config().recipe_id("aluminium_smelting").unwrap();
    let early = rc[13].recipe_skill_cap[smelt];
    assert!(early < 0.95, "cap after the cut {early}");
    assert!(rc[37].recipe_skill_cap[smelt] > early, "cap two years on {}", rc[37].recipe_skill_cap[smelt]);
    let edges = &c.config().labour.edges;
    let inflow: f64 = edges
        .iter()
        .zip(&c.state().labour.pipeline)
        .filter(|(e, _)| e.to == eng)
        .map(|(_, ring)| ring.iter().sum::<f64>())
        .sum();
    assert!(inflow > 0.0);
}

#[test]
fn test_lewis_turning_point_wages() {
    // Take 20% of the general pool away at month 24: u_gen falls through u_ltp and general wages accelerate.
    let cut = |e: &Engine| {
        let mut p = e.state().labour.pop.clone();
        for (k, d) in e.config().labour.divisions.iter().enumerate() {
            if !d.educated {
                p[k] *= 0.8;
            }
        }
        p
    };
    let mut a = engine(Some(LABOUR));
    let input = base(&a);
    let ra = run(&mut a, 48, &input);
    let mut b = engine(Some(LABOUR));
    let rb = run_shock(&mut b, &input, 48, 24, &cut);
    assert!(ra[30].unemp_gen > 0.055 && rb[30].unemp_gen < 0.055, "{} {}", ra[30].unemp_gen, rb[30].unemp_gen);
    let k = div(&b, "agri_fishery_workers");
    let real = |r: &[MonthlyOutput]| (r[47].labour_wage[k] / r[47].cpi) / (r[24].labour_wage[k] / r[24].cpi);
    assert!(real(&rb) > real(&ra) + 0.03, "surplus {} tight {}", real(&ra), real(&rb));
}

#[test]
fn test_construction_boom_crowding_and_rent_loop() {
    let both = format!("{LABOUR}\n{WORKS}");
    let go = |res: f64| {
        let mut e = engine(Some(&both));
        let mut i = base(&e);
        patch(&mut i, "construction.on", 1.0);
        patch(&mut i, "construction.res_scale", res);
        let out = run(&mut e, 60, &i);
        (e, out)
    };
    let (e, normal) = go(1.0);
    let (_, boom) = go(4.0);
    let (_, none) = go(0.0);
    let cement = e.config().good_id("cement").unwrap();
    let masons = div(&e, "construction_trades");
    let w = |r: &[MonthlyOutput]| mean(r[12..].iter().map(|o| o.labour_wage[masons]));
    let p = |r: &[MonthlyOutput]| mean(r[12..].iter().map(|o| o.good_prices[cement]));
    // A housing boom bids up cement and masons and slows the other projects.
    assert!(p(&boom) > p(&normal), "cement {} vs {}", p(&boom), p(&normal));
    assert!(w(&boom) > w(&normal), "masons {} vs {}", w(&boom), w(&normal));
    // The open economy relieves the squeeze with imports, paid from the reserves.
    let imports = |r: &[MonthlyOutput]| r[12..].iter().map(|o| o.good_imports[cement]).sum::<f64>();
    assert!(imports(&boom) > 1.5 * imports(&normal), "{} vs {}", imports(&boom), imports(&normal));
    // More houses, lower rents; no houses, the stock wears and rents rise.
    assert!(boom[59].housing_rel > normal[59].housing_rel && normal[59].housing_rel > none[59].housing_rel);
    let real_rent = |r: &[MonthlyOutput]| r[59].rent_price / r[59].cpi;
    assert!(real_rent(&none) > real_rent(&normal) && real_rent(&normal) > real_rent(&boom), "{} {} {}", real_rent(&none), real_rent(&normal), real_rent(&boom));
    // Projects finish and become plant and dwellings; books stay closed.
    assert!(normal[59].construction_completed.iter().sum::<f64>() > 0.0);
    for o in normal.iter().chain(&boom).chain(&none) {
        assert!(o.ledger_max_row_err.is_finite() && o.hh_reconciliation_err <= 1e-6);
    }
}

const TALUKS: &str = include_str!("fixtures/taluks5.toml");

#[test]
fn test_spatial_malabar_local_shock_and_commuting() {
    let overlay = format!("{LABOUR}\n{TALUKS}");
    let run_case = |shock: bool, upgrade: bool| {
        let mut e = engine(Some(&overlay));
        if upgrade {
            e.upgrade_link("kochi_kanayannur", "kozhikode", 3.0).unwrap();
        }
        let input = base(&e);
        let mut out = run(&mut e, 24, &input);
        let mut shocked = input.clone();
        if shock {
            shocked.taluk_capacity_mult = vec![("kozhikode".into(), 0.5), ("kasaragod".into(), 0.5)];
        }
        out.extend(run(&mut e, 6, &shocked));
        (e, out)
    };
    let (e, calm) = run_case(false, false);
    let (_, hit) = run_case(true, false);
    let z = |id: &str| e.config().spatial.taluks.iter().position(|t| t.id == id).unwrap();
    let (tvm, kochi, kzk, ksd) = (z("trivandrum"), z("kochi_kanayannur"), z("kozhikode"), z("kasaragod"));
    let drop = |k: usize| hit[29].taluk_output[k] / calm[29].taluk_output[k] - 1.0;
    // Malabar plant loses far more output than the south.
    assert!(drop(kzk) < -0.3 && drop(ksd) < -0.3, "{} {}", drop(kzk), drop(ksd));
    assert!(drop(tvm) > drop(kzk) + 0.25 && drop(kochi) > drop(kzk) + 0.25, "{} {}", drop(tvm), drop(kochi));
    // Malabar prices rise more than Trivandrum's and Kochi's.
    let rise = |k: usize| hit[29].taluk_cpi[k] / calm[29].taluk_cpi[k];
    assert!(rise(kzk) - 1.0 > 1.2 * (rise(tvm) - 1.0) && rise(ksd) - 1.0 > 1.2 * (rise(kochi) - 1.0), "{} {} {} {}", rise(kzk), rise(ksd), rise(tvm), rise(kochi));
    assert!(hit[29].taluk_local_fill[kzk] < calm[29].taluk_local_fill[kzk]);
    // A faster Kochi-Kozhikode road lets workers commute and narrows wage dispersion.
    let (_, road) = run_case(false, true);
    assert!(road[23].wage_dispersion < calm[23].wage_dispersion, "{} vs {}", road[23].wage_dispersion, calm[23].wage_dispersion);
    for o in calm.iter().chain(&hit).chain(&road) {
        assert!(o.taluk_cpi.iter().chain(&o.taluk_output).all(|x| x.is_finite()));
    }
}

#[test]
fn test_travel_times_are_shortest_paths() {
    let e = engine(Some(TALUKS));
    let tau = &e.state().spatial.tau;
    let n = e.config().spatial.taluks.len();
    // Trivandrum to Kasaragod: 4 + 2.5 + 6 + 5 hours along the chain.
    assert!((tau[n - 1] - 17.5).abs() < 1e-12 || (tau[(n - 1) * n] - 17.5).abs() < 1e-12);
    assert!(e.state().spatial.tau_port.iter().all(|t| t.is_finite()));
}
