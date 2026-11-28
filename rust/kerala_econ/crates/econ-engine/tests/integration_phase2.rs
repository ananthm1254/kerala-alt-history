mod common;
use common::*;
use econ_engine::Engine;
use econ_types::*;

fn recipe(e: &Engine, name: &str) -> usize {
    e.config().recipe_id(name).unwrap()
}
fn good(e: &Engine, name: &str) -> usize {
    e.config().good_id(name).unwrap()
}
fn need(e: &Engine, name: &str) -> usize {
    e.config().need_id(name).unwrap()
}
fn total_output(outs: &[MonthlyOutput], r: usize) -> f64 {
    outs.iter().map(|o| o.recipe_output[r]).sum()
}

#[test]
fn test_60_month_closed_loop_stability() {
    let mut e = engine(None);
    let input = baseline(&e);
    // (saving, resources) by month. The bound is on the aggregate over the last 12 months (DEVIATIONS D-9):
    // the Onam pulse alone makes September's monthly rate negative.
    let mut flows: Vec<(f64, f64)> = Vec::new();
    for _ in 0..60 {
        let o = e.tick_month(&input).unwrap();
        let saved: f64 = o.cell_saving.iter().sum();
        flows.push((saved, saved + o.cell_consumption.iter().sum::<f64>()));
        let year = &flows[flows.len().saturating_sub(12)..];
        let rate = year.iter().map(|f| f.0).sum::<f64>() / year.iter().map(|f| f.1).sum::<f64>();
        let finite = [o.nominal_gdp, o.real_gdp, o.cpi, o.mean_sol, o.poverty_headcount, o.fiscal_balance, o.saving_rate]
            .into_iter()
            .chain(o.good_prices.iter().copied())
            .chain(o.recipe_output.iter().copied())
            .chain(o.cell_sol.iter().copied())
            .chain(o.cell_dsol.iter().copied())
            .all(f64::is_finite);
        assert!(finite, "non-finite value in month {}", o.month_idx);
        assert!(o.ledger_max_row_err <= 1e-9);
        assert!(o.hh_reconciliation_err <= 1e-9);
        assert!((-0.05..=0.30).contains(&rate), "month {} twelve-month saving rate {rate}", o.month_idx);
        assert!(o.real_gdp > 0.0);
    }
}

#[test]
fn test_hydro_power_squeeze_differential() {
    let mut base = engine(None);
    let input = baseline(&base);
    run(&mut base, 12, &input);
    let mut dry = base.clone();
    let normal = run(&mut base, 6, &input);
    let mut drought = input.clone();
    drought.rain_ratio = Some(0.30);
    let cut = run(&mut dry, 6, &drought);

    let al = recipe(&base, "aluminium_smelting");
    let elec = good(&base, "electricity_ind") as u16;
    assert_eq!(cut.last().unwrap().recipe_bottleneck_good[al], Some(elec));
    let drop = |name: &str| {
        let r = recipe(&base, name);
        let b = total_output(&normal, r);
        assert!(b > 0.0, "{name} produces nothing in the baseline");
        1.0 - total_output(&cut, r) / b
    };
    let (a, t, s) = (drop("aluminium_smelting"), drop("textile_mills"), drop("retail_services"));
    assert!(a > 0.05, "aluminium drop {a}");
    assert!(a >= 3.0 * t.max(0.0) && a >= 3.0 * s.max(0.0), "drops: aluminium {a}, textiles {t}, retail {s}");
}

#[test]
fn test_production_efficiency_lever() {
    let mut base = engine(None);
    let input = baseline(&base);
    run(&mut base, 12, &input);
    let mut eff = base.clone();
    let mut efficient = input.clone();
    patch(&mut efficient, "prod.eff.aluminium_power", 1.50);
    let al = recipe(&base, "aluminium_smelting");

    let b = base.clone().tick_month(&input).unwrap();
    let x = eff.clone().tick_month(&efficient).unwrap();
    assert!(b.recipe_output[al] > 0.0, "aluminium produces nothing in the baseline");
    let ratio = x.recipe_energy_intensity[al] / b.recipe_energy_intensity[al];
    assert!((ratio - 1.0 / 1.5).abs() < 1e-9, "energy ratio {ratio}");
    assert!(x.recipe_unit_cost[al] < b.recipe_unit_cost[al]);

    let (mut dry_in, mut dry_eff) = (input, efficient);
    dry_in.rain_ratio = Some(0.60);
    dry_eff.rain_ratio = Some(0.60);
    let b = run(&mut base, 6, &dry_in);
    let x = run(&mut eff, 6, &dry_eff);
    assert!(total_output(&x, al) > total_output(&b, al));
}

#[test]
fn test_sol_engel_curve_shift() {
    // Ample capacity: demand-led recipes may run well above their rating.
    let overlay: String = [
        "grid_industrial", "grid_domestic", "cochin_port_ops", "fuel_supply", "aluminium_smelting",
        "rubber_manufacturing", "textile_mills", "retail_services", "hydro_generation", "rubber_estates",
    ]
    .iter()
    .map(|id| {
        // Phase 4.5 (D-48): the lenders' coverage gate slows the power board's building in a boom, so the dams need
        // more headroom for capacity to stay ample.
        let umax = if *id == "hydro_generation" { 5.0 } else { 4.0 };
        format!("[[recipe]]\nid = \"{id}\"\numax = {umax:?}\n")
    })
    .collect();
    let mut poor = engine(Some(&overlay));
    let mut rich = poor.clone();
    let input = baseline(&poor);
    let mut boosted = input.clone();
    boosted.public_wage_bill = 3500.0;
    boosted.cell_remittances = remittances(&rich, 1500.0);
    let a = run(&mut poor, 36, &input).pop().unwrap();
    let b = run(&mut rich, 36, &boosted).pop().unwrap();
    assert!(b.mean_sol > 1.3 * a.mean_sol, "mean SoL {} -> {}", a.mean_sol, b.mean_sol);
    let share = |o: &MonthlyOutput, n: &str| o.need_spend_share[need(&poor, n)];
    assert!(share(&b, "staple_food") < share(&a, "staple_food"));
    assert!(share(&b, "durables") > share(&a, "durables"));
    assert!(share(&b, "services") > share(&a, "services"));
}

#[test]
fn test_ration_price_hike_incidence() {
    let mut base = engine(None);
    let input = baseline(&base);
    run(&mut base, 5, &input);
    let mut dear = base.clone();
    let mut hiked = input.clone();
    let price = base.config().levers[base.config().core.ration_price].default;
    patch(&mut hiked, "ration.issue_price", 2.0 * price);
    let a = base.tick_month(&input).unwrap();
    let b = dear.tick_month(&hiked).unwrap();

    let persons = &base.state().hh_persons;
    // Population-weighted fall of ln SoL and of dSoL for a set of classes.
    let fall = |classes: &[usize], x: &[f64], y: &[f64], log: bool| {
        let (mut s, mut n) = (0.0, 0.0);
        for i in (0..N_CELLS).filter(|&i| classes.contains(&cell_dims(i).3)) {
            let d = if log { (x[i] / y[i]).ln() } else { x[i] - y[i] };
            s += d * persons[i];
            n += persons[i];
        }
        s / n
    };
    let (poor_sol, rich_sol) =
        (fall(&[2, 3], &a.cell_sol, &b.cell_sol, true), fall(&[5], &a.cell_sol, &b.cell_sol, true));
    assert!(poor_sol > 0.0 && poor_sol > 1.5 * rich_sol, "SoL fall: poor {poor_sol}, business {rich_sol}");
    let (poor_d, rich_d) =
        (fall(&[2, 3], &a.cell_dsol, &b.cell_dsol, false), fall(&[5], &a.cell_dsol, &b.cell_dsol, false));
    assert!(poor_d > 1.5 * rich_d, "dSoL fall: poor {poor_d}, business {rich_d}");
    assert!(b.poverty_headcount > a.poverty_headcount);
}

const COIR: &str = r#"
[[good]]
id = "coir_yarn"
tier = 2
sector = 7
storable = true
sales_taxable = true
tradable_weight = 0.2
base_price = 1.0
init_inventory = 20.0
inv_target_months = 0.8
price_eta = 0.15
price_clamp = 0.04
cost_push_weight = 0.75

[[recipe]]
id = "coir_spinning"
output_good = "coir_yarn"
tier = 2
mode = "demand_led"
init_capacity = 40.0
umax = 1.1
markup = 0.2
wage_per_unit = 0.5
rain_elasticity = 0.0
tdl_base = 0.0
essential_inputs = [{ good = "electricity_ind", qty = 0.01 }]
substitutable_inputs = [
  { name = "process_fuel", sigma = 1.5, qty = 0.05, items = [{ good = "firewood_kerosene", alpha = 1.0 }] },
]
mat_eff_lever = "prod.eff.default"
en_eff_lever = "prod.eff.default"
tfp_lever = "prod.tfp.mfg"

[[need]]
id = "durables"
goods = [{ id = "coir_yarn", weight = 0.15, availability = 1.0 }]
"#;

#[test]
fn test_plug_and_play_zero_rust_change() {
    let mut e = engine(Some(COIR));
    assert_eq!(e.config().needs[need(&e, "durables")].goods.len(), 3);
    let coir = recipe(&e, "coir_spinning");
    let yarn = good(&e, "coir_yarn");
    let input = baseline(&e);
    for o in run(&mut e, 12, &input) {
        assert!(o.recipe_output[coir] > 0.0, "no coir output in month {}", o.month_idx);
        assert!(o.good_demand[yarn] > 0.0 && o.good_ration_ratio[yarn] > 0.0);
        assert!(o.ledger_max_row_err <= 1e-9);
    }
}
