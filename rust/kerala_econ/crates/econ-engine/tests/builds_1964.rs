//! The 1964 builds, Rust track (collab/BUILDS-BEFORE-1964.md): A29 (D-257), A36 (D-258) and the cluster group (D-259 onward).
//! Each is neutral at its default.
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

fn engine() -> Engine {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    Engine::from_config_dir(&dir, None, 1962).unwrap()
}

fn run_with(months: usize, patches: &[(&str, f64)], lost: &dyn Fn(usize) -> f64) -> (Vec<MonthlyOutput>, Engine) {
    let mut e = engine();
    let mut p: Vec<LeverPatch> = patches.iter().map(|(k, v)| LeverPatch { key: k.to_string(), value: *v }).collect();
    p.sort_by(|a, b| a.key.cmp(&b.key));
    let mut out = Vec::new();
    for i in 0..months {
        let mut x = e.opening_input();
        x.lever_patches = p.clone();
        let l = lost(i);
        if l != 0.0 {
            x.sector_lost_days = vec![l / 13.0; 13];
        }
        out.push(e.tick_month(&x).unwrap());
    }
    (out, e)
}

fn run(months: usize, patches: &[(&str, f64)]) -> (Vec<MonthlyOutput>, Engine) {
    run_with(months, patches, &|_| 0.0)
}

// ---- A29: the strike reputation's calibrated reference
#[test]
fn a29_first_month_reference_blows_up_and_the_calibrated_one_does_not() {
    // Month 3 is the first with lost days (a tiny 1e-5 sum), the next months run at 2e-4: no strikes in any real sense.
    let lost = |i: usize| if i < 2 { 0.0 } else if i == 2 { 1e-5 } else { 2e-4 };
    let (old, _) = run_with(10, &[], &lost);
    let (new, _) = run_with(10, &[("fdi.strike_ref", 0.003)], &lost);
    let last = |o: &[MonthlyOutput]| o.last().unwrap().clone();
    println!("old intensity {:.2} rep {:.3}; new intensity {:.3} rep {:.3}", last(&old).strike_intensity, last(&old).fdi_strike_rep, last(&new).strike_intensity, last(&new).fdi_strike_rep);
    assert!(last(&old).strike_intensity > 10.0, "the old base should climb 10x or more");
    assert!(last(&old).fdi_strike_rep > 0.5);
    assert!(last(&new).strike_intensity < 1.25, "{}", last(&new).strike_intensity);
    assert_eq!(last(&new).fdi_strike_rep, 0.0, "no strikes: no cut to foreign investment's reputation");
}

#[test]
fn a29_a_real_strike_wave_still_counts_with_the_calibrated_reference() {
    let lost = |i: usize| if i < 3 { 0.0 } else { 0.012 };
    let (new, _) = run_with(10, &[("fdi.strike_ref", 0.003)], &lost);
    assert!(new.last().unwrap().strike_intensity > 3.9);
    assert!(new.last().unwrap().fdi_strike_rep > 0.5);
}

#[test]
fn a29_default_changes_nothing() {
    let (a, _) = run(6, &[]);
    let (b, _) = run(6, &[("fdi.strike_ref", 0.0)]);
    assert_eq!(a.iter().map(|x| x.real_gdp).collect::<Vec<_>>(), b.iter().map(|x| x.real_gdp).collect::<Vec<_>>());
}

// ---- A36: the economy by place
#[test]
fn a36_divisions_sum_to_the_state_and_taluks_to_divisions() {
    let (o, _) = run(3, &[("labour.on", 1.0)]);
    let x = o.last().unwrap();
    assert_eq!(x.division_names.len(), N_DIV);
    assert!(!x.taluk_output_nom.is_empty() && x.taluk_output_nom.len() == x.taluk_employment.len());
    let total: f64 = x.sector_output_nom.iter().sum();
    let (tz, dv): (f64, f64) = (x.taluk_output_nom.iter().sum(), x.division_output_nom.iter().sum());
    assert!((tz - total).abs() < 1e-6 * total, "taluks {tz} state {total}");
    assert!((dv - tz).abs() < 1e-9 * tz);
    let (je, jd) = (x.taluk_employment.iter().sum::<f64>(), x.division_employment.iter().sum::<f64>());
    assert!(je > 0.0 && (je - jd).abs() < 1e-9 * je);
    assert!(x.division_output_nom.iter().all(|v| *v > 0.0));
}

// ---- A17/A18: a company in a named taluk, funded in tranches; a recipe's location set by directive
fn bp(id: &str, recipe: &str, taluk: &str, own: &str) -> String {
    format!(
        "[[company]]\nid = \"{id}\"\nname = \"{id}\"\nkind = \"private_dom\"\nbank = \"federal_bank\"\nownership = {{ {own} }}\ndeposit_weight = 0.0\n\
         dividend_payout = 0.3\nmax_leverage = 3.0\ncan_expand_recipes = [\"{recipe}\"]\nfacilities = [{{ recipe = \"{recipe}\", capacity = 0.0, taluk = \"{taluk}\" }}]\n"
    )
}

fn taluk_idx(e: &Engine, id: &str) -> usize {
    e.config().spatial.taluks.iter().position(|t| t.id == id).unwrap()
}

#[test]
fn a17_spawned_company_stands_in_its_taluk_and_is_funded_by_equity_and_loan() {
    let mut e = engine();
    let z = taluk_idx(&e, "mangalore");
    let mut x = e.opening_input();
    x.lever_patches = vec![LeverPatch { key: "labour.on".into(), value: 1.0 }];
    x.directives = vec![
        Directive::UnlockRecipe { recipe_id: "pharma_formulation".into() },
        Directive::SpawnCompany { toml: bp("canara_pharma", "pharma_formulation", "mangalore", "dom_priv = 1.0") },
        Directive::FundCompany { company_id: "canara_pharma".into(), equity_lakh: 30.0, loan_lakh: 50.0 },
        Directive::AddFacilityProject { company_id: "canara_pharma".into(), recipe_id: "pharma_formulation".into(), capex_lakh: 70.0, build_months: 6, taluk_id: Some("mangalore".into()) },
    ];
    e.tick_month(&x).unwrap();
    let c = e.state().finance.companies.iter().find(|c| c.id == "canara_pharma").unwrap().clone();
    assert!(c.term_loan > 40.0 && c.term_loan <= 50.0, "development-bank loan {} (repaying)", c.term_loan);
    assert_eq!(c.facilities[0].taluk, Some(z as u16));
    let mut last = None;
    for _ in 0..14 {
        let mut y = e.opening_input();
        y.lever_patches = x.lever_patches.clone();
        last = Some(e.tick_month(&y).unwrap());
    }
    let r = e.config().recipe_id("pharma_formulation").unwrap();
    let share = e.state().spatial.recipe_taluk_share[r][z];
    assert!(share > 0.99, "the plant stands in mangalore: share {share}");
    let c = e.state().finance.companies.iter().find(|c| c.id == "canara_pharma").unwrap();
    assert!(c.facilities[0].capacity > 0.0, "the plant was built");
    let _ = last;
}

#[test]
fn a17_set_location_moves_the_base_share() {
    let mut e = engine();
    let mut x = e.opening_input();
    x.directives = vec![Directive::SetLocation { recipe_id: "walayar_cement_kiln".into(), shares: vec![("thrissur".into(), 3.0), ("aluva".into(), 1.0)] }];
    e.tick_month(&x).unwrap();
    let r = e.config().recipe_id("walayar_cement_kiln").unwrap();
    let (a, b) = (taluk_idx(&e, "thrissur"), taluk_idx(&e, "aluva"));
    let row = &e.state().spatial.recipe_base_share[r];
    assert!((row[a] - 0.75).abs() < 1e-9 && (row[b] - 0.25).abs() < 1e-9);
    let mut bad = e.opening_input();
    bad.directives = vec![Directive::SetLocation { recipe_id: "walayar_cement_kiln".into(), shares: vec![("nowhere".into(), 1.0)] }];
    assert!(e.tick_month(&bad).is_err());
}
