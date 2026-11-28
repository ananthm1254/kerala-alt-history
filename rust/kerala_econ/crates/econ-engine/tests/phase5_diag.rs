//! Prints Milestone 5 trajectories on the starter fixture (not an assertion):
//! `cargo test --release -p econ-engine --test phase5_diag -- --ignored --nocapture`
mod common;
use common::*;

const LABOUR: &str = include_str!("fixtures/labour5.toml");
const WORKS: &str = include_str!("fixtures/works5.toml");

fn table(name: &str, overlay: &str, patches: &[(&str, f64)]) {
    let mut e = engine(Some(overlay));
    let mut input = baseline(&e);
    input.public_wage_bill = 0.0;
    for (k, v) in patches {
        patch(&mut input, k, *v);
    }
    println!("\n{name}");
    println!("month | real GDP | CPI | wage | u_all | u_gen | u_ed | TFP | invest | proj | stall | mat fill | housing | rent | FX");
    for t in 1..=180 {
        let o = e.tick_month(&input).unwrap();
        if [1, 6, 12, 24, 36, 60, 84, 120, 150, 180].contains(&t) {
            println!(
                "{t} | {:.0} | {:.3} | {:.3} | {:.3} | {:.3} | {:.3} | {:.3} | {:.0} | {} | {} | {:.2} | {:.3} | {:.3} | {:.0}",
                o.real_gdp, o.cpi, o.wage_index, o.unemp_total, o.unemp_gen, o.unemp_ed, o.tfp_mean, o.investment,
                o.projects_active, o.projects_stalled, o.construction_material_fill, o.housing_rel, o.rent_price,
                o.fx_reserves
            );
        }
    }
}

#[test]
#[ignore]
fn phase5_trajectories() {
    table("labour off", "", &[]);
    table("labour on", LABOUR, &[]);
    table("labour on, public posts grow 2%", LABOUR, &[("pub.employment_growth_annual", 0.02)]);
    table("pro-growth", LABOUR, &[("pub.employment_growth_annual", 0.02), ("fdi.ftz", 1.0), ("fdi.tax_holiday", 1.0), ("fdi.unrest", 0.0), ("invest.scale", 1.3), ("soe.capex_inject.kseb_power", 30.0)]);
    table("labour on, no population growth", LABOUR, &[("labour.pop_growth_annual", 0.0)]);
    table("labour on, no pop growth, no TFP", LABOUR, &[("labour.pop_growth_annual", 0.0), ("tfp.on", 0.0)]);
    let both = format!("{LABOUR}\n{WORKS}");
    table("labour + construction", &both, &[("construction.on", 1.0)]);
    table("labour + construction, posts grow", &both, &[("construction.on", 1.0), ("pub.employment_growth_annual", 0.02)]);
}

#[test]
#[ignore]
fn phase5_divisions() {
    let mut e = engine(Some(LABOUR));
    let mut input = baseline(&e);
    patch(&mut input, "labour.pop_growth_annual", 0.0);
    patch(&mut input, "tfp.on", 0.0);
    println!("{:?}", e.config().labour_groups);
    for t in 1..=40 {
        let o = e.tick_month(&input).unwrap();
        if t % 4 == 0 {
            let f = |v: &[f64]| v.iter().map(|x| format!("{x:.2}")).collect::<Vec<_>>().join(" ");
            println!("{t} cpi {:.3} | u {} | rho {} | w {}", o.cpi, f(&o.labour_unemp_rate), f(&o.labour_rho), f(&o.labour_wage));
            let caps: Vec<String> = o.recipe_skill_cap.iter().map(|x| format!("{x:.2}")).collect();
            println!("   caps {}", caps.join(" "));
        }
    }
}

#[test]
#[ignore]
fn phase5_works_goods() {
    let both = format!("{LABOUR}\n{WORKS}");
    let mut e = engine(Some(&both));
    let mut input = baseline(&e);
    input.public_wage_bill = 0.0;
    patch(&mut input, "construction.on", 1.0);
    let names = ["cement", "aluminium", "firewood_kerosene", "electricity_ind", "housing_rent"];
    let ids: Vec<usize> = names.iter().map(|n| e.config().good_id(n).unwrap()).collect();
    for t in 1..=48 {
        let o = e.tick_month(&input).unwrap();
        if t <= 6 || t % 6 == 0 {
            let r: Vec<String> = ids.iter().map(|&g| format!("{:.2}/{:.2}/{:.0}/{:.0}", o.good_ration_ratio[g], o.good_prices[g], o.good_supply[g], o.good_demand[g])).collect();
            println!("{t} fill {:.2} spend {:.0} stall {} | {}", o.construction_material_fill, o.construction_spend, o.projects_stalled, r.join(" | "));
        }
    }
}

#[test]
#[ignore]
fn phase5_boom() {
    let both = format!("{LABOUR}\n{WORKS}");
    for res in [1.0, 4.0] {
        let mut e = engine(Some(&both));
        let mut i = baseline(&e);
        i.public_wage_bill = 0.0;
        patch(&mut i, "construction.on", 1.0);
        patch(&mut i, "construction.res_scale", res);
        let out = run(&mut e, 60, &i);
        let ind = e.config().construction.archetypes.iter().position(|a| a.id == "ind_factory").unwrap();
        let st = e.state();
        let live: f64 = st.construction.projects.iter().filter(|p| p.archetype == ind).map(|p| p.real_spent).sum();
        let prog: f64 = mean(st.construction.projects.iter().filter(|p| p.archetype == ind).map(|p| p.progress / (p.stall_months as f64 + 1.0)));
        let fill: f64 = out[12..].iter().map(|o| o.construction_material_fill).sum::<f64>() / 48.0;
        println!("res {res}: ind completed {:.0} live {:.0} prog {:.3} fill {:.3} cement imports {:.0} stalled {}", out[59].construction_completed[ind], live, prog, fill,
            out[12..].iter().map(|o| o.good_imports[e.config().good_id("cement").unwrap()]).sum::<f64>(), out[59].projects_stalled);
    }
}
fn mean(v: impl Iterator<Item = f64>) -> f64 { let x: Vec<f64> = v.collect(); x.iter().sum::<f64>() / x.len().max(1) as f64 }
