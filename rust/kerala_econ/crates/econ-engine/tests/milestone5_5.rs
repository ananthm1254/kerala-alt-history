//! Milestone 5.5 mechanisms on the starter fixture, each against its off path: the value-added ICOR basis, soft
//! inputs, the project lifecycle and the spatial feedback to cells. Scenarios and thresholds are the builder's.
mod common;
use common::*;
use econ_engine::Engine;
use econ_types::*;

const LABOUR: &str = include_str!("fixtures/labour5.toml");
const WORKS: &str = include_str!("fixtures/works5.toml");
const TALUKS: &str = include_str!("fixtures/taluks5.toml");

fn base(e: &Engine) -> MonthlyInput {
    let mut i = baseline(e);
    i.cell_persons = e.config().cells.persons.clone();
    i
}

fn clean(out: &[MonthlyOutput]) {
    for o in out {
        assert!(o.ledger_max_row_err <= 1e-9 && o.hh_reconciliation_err <= 1e-9, "{} {}", o.ledger_max_row_err, o.hh_reconciliation_err);
        assert!(o.real_gdp.is_finite() && o.cpi.is_finite());
    }
}

#[test]
fn test_icor_value_added_basis() {
    let gross = engine(None);
    let va = engine(Some("[firms]\nicor_basis = \"value_added\""));
    let (cg, cv) = (gross.config(), va.config());
    for r in 0..cg.recipes.len() {
        let share = econ_firms::va_share(cv, r);
        assert!((0.15..=1.0).contains(&share));
        let util = match cv.recipes[r].mode {
            econ_config::Mode::SupplyLed => 1.0,
            econ_config::Mode::DemandLed => cv.engine.init_utilisation,
        };
        let ratio = econ_firms::capital_per_unit(cv, r) / econ_firms::capital_per_unit(cg, r);
        assert!((ratio - share * util).abs() < 1e-12, "recipe {r}: {ratio} vs {}", share * util);
    }
    // Opening books follow (same capacities), and the run stays closed.
    let book = |e: &Engine| e.state().finance.companies.iter().map(|c| econ_firms::capital_value(e.config(), c)).sum::<f64>();
    assert!(book(&va) < book(&gross));
    let mut e = va;
    let input = baseline(&e);
    clean(&run(&mut e, 24, &input));
}

#[test]
fn test_soft_inputs_wear_instead_of_capping() {
    // Textile mills get a small soft input of aluminium they cannot have: the smelter is cut to a sliver.
    let soft = "[[recipe]]\nid = \"textile_mills\"\nsoft_inputs = [{ good = \"aluminium\", qty = 0.02 }]\n\
                [[recipe]]\nid = \"aluminium_smelting\"\ninit_capacity = 0.5";
    let go = |overlay: &str| {
        let mut e = engine(Some(overlay));
        let input = baseline(&e);
        let out = run(&mut e, 12, &input);
        (e, out)
    };
    let (e, on) = go(soft);
    let (_, off) = go(&format!("{soft}\n[firms]\nsoft_inputs_on = false"));
    let (_, none) = go("[[recipe]]\nid = \"aluminium_smelting\"\ninit_capacity = 0.5");
    let tm = e.config().recipe_id("textile_mills").unwrap();
    assert_eq!(e.config().recipes[tm].soft, vec![e.config().good_id("aluminium").unwrap()]);
    let q = |r: &[MonthlyOutput]| r[11].recipe_output[tm];
    // Soft: output is not capped (near the run without the input); hard: the aluminium shortage caps it.
    assert!(q(&on) > 0.9 * q(&none), "{} vs {}", q(&on), q(&none));
    assert!(q(&off) < 0.7 * q(&on), "{} vs {}", q(&off), q(&on));
    // The shortfall wears the mills instead.
    let cond = |e: &Engine| e.state().finance.companies.iter().flat_map(|c| &c.facilities).filter(|f| f.recipe == tm)
        .map(|f| f.condition).fold(1.0, f64::min);
    assert!(cond(&e) < 0.99, "{}", cond(&e));
    clean(&on);
    clean(&off);
}

#[test]
fn test_project_lifecycle_mothball_and_scrap() {
    // A stall threshold no project can meet and a restart fill no market gives: every project stalls, mothballs
    // after three months and is scrapped twelve months later. Off, the old rule keeps them stalled.
    let both = format!("{LABOUR}\n{WORKS}");
    let go = |lifecycle: bool| {
        let keys = format!(
            "[construction]\nstall_threshold = 0.999\nlifecycle_on = {lifecycle}\nrestart_fill = 1.5\nmothball_after_stall = 3\nscrap_after_mothball = 12\n"
        );
        let overlay = both.replacen("[construction]\n", &keys, 1);
        let mut e = engine(Some(&overlay));
        let mut i = base(&e);
        patch(&mut i, "construction.on", 1.0);
        let out = run(&mut e, 30, &i);
        (e, out)
    };
    let (e, on) = go(true);
    let (_, off) = go(false);
    let scrapped: usize = on.iter().map(|o| o.projects_scrapped).sum();
    let written: f64 = on.iter().map(|o| o.scrapped_value).sum();
    assert!(scrapped > 0 && written > 0.0, "{scrapped} {written}");
    assert!(on.iter().any(|o| o.projects_mothballed > 0));
    assert_eq!(off.iter().map(|o| o.projects_scrapped).sum::<usize>(), 0);
    // Nothing is left committed to a scrapped project.
    let committed: f64 = e.state().finance.companies.iter().map(|c| c.committed).sum();
    let owed: f64 = e.state().construction.projects.iter().filter(|p| p.owner == 0).map(|p| (p.value - p.spent).max(0.0)).sum();
    assert!((committed - owed).abs() < 1e-6, "{committed} vs {owed}");
    clean(&on);
    clean(&off);
}

#[test]
fn test_spatial_cell_feedback() {
    let overlay = format!("{LABOUR}\n{TALUKS}");
    let go = |on: bool| {
        let mut e = engine(Some(&format!("{overlay}\n[spatial]\ncell_feedback_on = {on}")));
        let input = base(&e);
        let mut out = run(&mut e, 18, &input);
        let mut shocked = input.clone();
        shocked.taluk_capacity_mult = vec![("kozhikode".into(), 0.5), ("kasaragod".into(), 0.5)];
        out.extend(run(&mut e, 6, &shocked));
        out
    };
    let on = go(true);
    let off = go(false);
    // The first month is identical (feedback reads last month's taluks); off reports nothing.
    assert_eq!(on[0].cell_p_eff, off[0].cell_p_eff);
    assert!(off[23].division_wage_premium.is_empty());
    let o = &on[23];
    assert_eq!(o.division_wage_premium.len(), N_DIV);
    assert!(o.division_price_rel.iter().all(|x| x.is_finite() && *x > 0.5 && *x < 2.0));
    // Malabar's local shock reaches its cells' prices through the division price level.
    let div_mean = |r: &MonthlyOutput, d: usize| {
        let v: Vec<f64> = (0..N_CELLS).filter(|&i| cell_dims(i).0 == d).map(|i| r.cell_p_eff[i]).collect();
        v.iter().sum::<f64>() / v.len() as f64
    };
    let gap = |r: &MonthlyOutput| div_mean(r, 3) / div_mean(r, 0);
    assert!(gap(&on[23]) > gap(&off[23]), "{} vs {}", gap(&on[23]), gap(&off[23]));
    clean(&on);
    clean(&off);
}
