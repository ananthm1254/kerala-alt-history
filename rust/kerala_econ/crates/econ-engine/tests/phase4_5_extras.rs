//! The Phase 4.5 items the five acceptance tests do not reach.
mod common;
use common::*;
use econ_types::*;

fn clean(o: &MonthlyOutput) {
    assert!(o.ledger_max_row_err <= 1e-9 && o.hh_reconciliation_err <= 1e-9, "month {}", o.month_idx);
}
fn company<'a>(o: &'a MonthlyOutput, id: &str) -> &'a CompanyOut {
    o.companies.iter().find(|c| c.id == id).unwrap()
}

const SPAWNED: &str = r#"
[[company]]
id = "new_mills"
kind = "private_dom"
bank = "travancore_bank"
ownership = { dom_priv = 0.5, foreign_fdi = 0.5 }
init_deposits = 80.0
dividend_payout = 0.5
max_leverage = 2.0
can_expand_recipes = ["textile_mills"]
facilities = [{ recipe = "textile_mills", capacity = 30.0 }]
"#;

#[test]
fn spawned_company_levers_projects_and_compensated_nationalisation() {
    let mut e = engine(None);
    let mut input = baseline(&e);
    run(&mut e, 3, &input);
    e.spawn_company_toml(SPAWNED).unwrap();
    assert!(e.add_facility_project("nobody", "textile_mills", 10.0, 6).is_err());
    e.add_facility_project("new_mills", "retail_services", 30.0, 6).unwrap();
    let recipe = e.config().recipe_id("retail_services").unwrap();
    let o = e.tick_month(&input).unwrap();
    clean(&o);
    assert!(company(&o, "new_mills").capex > 20.0);
    let find = |e: &econ_engine::Engine| {
        let c = e.state().finance.companies.iter().find(|c| c.id == "new_mills").unwrap();
        c.capacity_of(recipe)
    };
    assert_eq!(find(&e), 0.0);
    for _ in 0..6 {
        clean(&e.tick_month(&input).unwrap());
    }
    assert!(find(&e) > 0.0, "the project never came on stream");

    // A lever of the spawned company is set by one patch and stays set.
    patch(&mut input, "soe.capex_inject.new_mills", 5.0);
    clean(&e.tick_month(&input).unwrap());
    input.lever_patches.clear();
    let o = e.tick_month(&input).unwrap();
    assert!(o.fiscal_expenditure > 0.0);
    let stored = e.state().finance.companies.iter().find(|c| c.id == "new_mills").unwrap().dynamic_levers.unwrap();
    assert_eq!(stored[2], 5.0);

    // The state takes 60% and pays 80% of the book equity taken.
    patch(&mut input, "own.state.new_mills", 0.6);
    patch(&mut input, "own.comp_share", 0.8);
    let reserves = e.state().ledger.get(Institution::Rbk, Instrument::Fx);
    let o = e.tick_month(&input).unwrap();
    clean(&o);
    assert!(o.nationalisation_comp > 0.0);
    assert!((company(&o, "new_mills").state_share - 0.6).abs() < 1e-12);
    assert!(o.fx_reserves != reserves);
    input.lever_patches.clear();
    let o = e.tick_month(&input).unwrap();
    assert_eq!(o.nationalisation_comp, 0.0, "paid twice");
    assert!((company(&o, "new_mills").state_share - 0.6).abs() < 1e-12);
}

#[test]
fn sector_and_labour_registries_are_dynamic() {
    let base = engine(None);
    let names = &base.config().engine.sector_names;
    let mut overlay = String::new();
    for (i, n) in names.iter().enumerate() {
        overlay += &format!("[[sector]]\nid = \"{n}\"\nlegacy_13_sector = {i}\n");
    }
    overlay += "[[sector]]\nid = \"C2420\"\nlegacy_13_sector = 7\n";
    overlay += "[[labour_division]]\nid = \"hands\"\n[[labour_division]]\nid = \"engineers\"\n";
    for g in &base.config().goods {
        let sector = if g.id == "aluminium" { "C2420" } else { &names[g.sector.ix()] };
        overlay += &format!("[[good]]\nid = \"{}\"\nsector = \"{sector}\"\n", g.id);
    }
    overlay += "[[recipe]]\nid = \"aluminium_smelting\"\nlabour_mix = { hands = 0.75, engineers = 0.25 }\n";
    for r in base.config().recipes.iter().filter(|r| r.id != "aluminium_smelting") {
        overlay += &format!("[[recipe]]\nid = \"{}\"\nlabour_mix = {{ hands = 1.0 }}\n", r.id);
    }
    let mut e = engine(Some(&overlay));
    assert_eq!(e.config().sectors.len(), 14);
    let mut input = baseline(&e);
    let first = e.tick_month(&input).unwrap();
    assert_eq!(first.labour_wage_bill.len(), 2);
    assert!(first.labour_wage_bill.iter().all(|x| *x > 0.0));
    // The rollup is still by the 13 legacy sectors, and the registry changes nothing else.
    let plain = engine(None).tick_month(&input).unwrap();
    assert_eq!(first.sector_output_real, plain.sector_output_real);

    // Lost days by registry sector (14 values) reach only that sector; 13 values still go by legacy sector.
    let al = e.config().recipe_id("aluminium_smelting").unwrap();
    let rubber = e.config().recipe_id("rubber_manufacturing").unwrap();
    let id = e.config().sectors.iter().position(|s| s.id == "C2420").unwrap();
    input.sector_lost_days = vec![0.0; 14];
    input.sector_lost_days[id] = 0.8;
    let mut calm = e.clone();
    let hit = e.tick_month(&input).unwrap();
    let ok = calm.tick_month(&baseline(&calm)).unwrap();
    assert!(hit.recipe_output[al] < 0.5 * ok.recipe_output[al]);
    assert!((hit.recipe_output[rubber] - ok.recipe_output[rubber]).abs() < 1e-9);
    input.sector_lost_days = vec![0.0; 5];
    assert!(e.tick_month(&input).is_err());
}
