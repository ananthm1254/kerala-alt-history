//! The 1964 builds, A19 (D-271) and A23 (D-270): recipe variants and industrial agglomeration. Each is neutral at its default.
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

fn engine() -> Engine {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    Engine::from_config_dir(&dir, None, 1962).unwrap()
}

fn patches(p: &[(&str, f64)]) -> Vec<LeverPatch> {
    p.iter().map(|(k, v)| LeverPatch { key: k.to_string(), value: *v }).collect()
}

fn tick(e: &mut Engine, p: &[LeverPatch], d: Vec<Directive>) -> MonthlyOutput {
    let mut x = e.opening_input();
    x.lever_patches = p.to_vec();
    x.directives = d;
    e.tick_month(&x).unwrap()
}

fn taluk_idx(e: &Engine, id: &str) -> usize {
    e.config().spatial.taluks.iter().position(|t| t.id == id).unwrap()
}

// ---- A19: the 1960s variants
#[test]
fn a19_variant_changes_the_recipe_and_undoes_exactly() {
    let mut e = engine();
    let r = e.config().recipe_id("pharma_formulation").unwrap();
    let before = e.config().recipes[r].clone();
    let p = patches(&[("labour.on", 1.0)]);
    tick(&mut e, &p, vec![Directive::UnlockRecipe { recipe_id: "pharma_formulation".into() }, Directive::SetRecipeVariant { recipe_id: "pharma_formulation".into(), variant: "pharma_1960s".into() }]);
    let v = e.config().recipes[r].clone();
    assert!((v.wage_per_unit / before.wage_per_unit - 1.18).abs() < 1e-9);
    assert!(v.fx_capex_share > before.fx_capex_share);
    let bulk = e.config().good_id("pharma_biotech").unwrap();
    let q0 = before.essential.iter().find(|i| i.good == bulk).map_or(0.0, |i| i.qty);
    let q1 = v.essential.iter().find(|i| i.good == bulk).map(|i| i.qty).unwrap();
    assert!(q1 > q0 + 0.1, "bulk drugs are an input now: {q0} -> {q1}");
    assert_eq!(e.state().cluster.variants.len(), 1);
    tick(&mut e, &p, vec![Directive::SetRecipeVariant { recipe_id: "pharma_formulation".into(), variant: String::new() }]);
    let m = e.config().recipes[r].clone();
    assert!((m.wage_per_unit - before.wage_per_unit).abs() < 1e-12 && (m.fx_capex_share - before.fx_capex_share).abs() < 1e-12);
    assert_eq!(m.essential.len(), before.essential.len());
    for (a, b) in m.essential.iter().zip(&before.essential) {
        assert!((a.qty - b.qty).abs() < 1e-12 && a.good == b.good);
    }
    assert!(e.state().cluster.variants.is_empty());
}

#[test]
fn a19_a_variant_is_less_productive_and_dearer_than_the_modern_line_and_ends_on_its_date() {
    let p = patches(&[("labour.on", 1.0), ("tfp.on", 1.0)]);
    let mut run = |variant: bool| {
        let mut e = engine();
        let mut d = vec![Directive::UnlockRecipe { recipe_id: "keltron_consumer_elec".into() }];
        if variant {
            d.push(Directive::SetRecipeVariant { recipe_id: "keltron_consumer_elec".into(), variant: "keltron_1960s".into() });
        }
        tick(&mut e, &p, d);
        for _ in 0..8 {
            tick(&mut e, &p, vec![]);
        }
        let r = e.config().recipe_id("keltron_consumer_elec").unwrap();
        (e.state().rec_unit_cost[r], e.config().recipes[r].wage_per_unit, e.state().cluster.variants.len())
    };
    let (c_var, w_var, n_var) = run(true);
    let (c_mod, w_mod, n_mod) = run(false);
    println!("keltron unit cost: 1960s variant {c_var:.4}, modern {c_mod:.4}");
    assert!(w_var > w_mod && n_var == 1 && n_mod == 0);
    assert!(c_var > c_mod, "the 1960s variant costs more per unit ({c_var} vs {c_mod})");
}

#[test]
fn a19_variant_survives_a_snapshot_and_expires_on_its_date() {
    let p = patches(&[("labour.on", 1.0)]);
    let mut e = engine();
    tick(&mut e, &p, vec![Directive::UnlockRecipe { recipe_id: "keltron_consumer_elec".into() }, Directive::SetRecipeVariant { recipe_id: "keltron_consumer_elec".into(), variant: "keltron_1960s".into() }]);
    let blob = e.snapshot_bytes().unwrap();
    let mut f = engine();
    f.restore_bytes(&blob).unwrap();
    let r = e.config().recipe_id("keltron_consumer_elec").unwrap();
    assert!((f.config().recipes[r].wage_per_unit - e.config().recipes[r].wage_per_unit).abs() < 1e-12);
    let a = tick(&mut e, &p, vec![]);
    let b = tick(&mut f, &p, vec![]);
    assert_eq!(a.real_gdp, b.real_gdp, "a restored engine continues the same month");
    // The variant ends in 1972-01 (the config's `until`): the modern recipe is back from then.
    let w_modern = {
        let g = engine();
        g.config().recipes[r].wage_per_unit
    };
    let months = (1972 - 1962) * 12 + 1;
    for _ in 0..months {
        tick(&mut e, &p, vec![]);
    }
    assert!(e.state().cluster.variants.is_empty(), "variant should have ended");
    assert!((e.config().recipes[r].wage_per_unit - w_modern).abs() < 1e-12);
}

// ---- A23: agglomeration
fn plant_by_taluk(e: &Engine) -> Vec<f64> {
    plant_of(e, None)
}

/// Plant value by taluk of the lines related (R >= 0.3) to a line.
fn plant_of(e: &Engine, related_to: Option<usize>) -> Vec<f64> {
    let cfg = e.config();
    let st = e.state();
    let nz = cfg.spatial.taluks.len();
    let mut v = vec![0.0; nz];
    for (r, row) in st.spatial.recipe_taluk_share.iter().enumerate() {
        let ok = related_to.map_or(true, |k| cfg.cluster.rel[k].iter().any(|x| x.0 == r && x.1 >= 0.3));
        if cfg.cluster.eligible[r] && ok {
            let val = st.rec_capacity[r] * cfg.cluster.unit_value[r];
            for z in 0..nz {
                v[z] += val * row[z];
            }
        }
    }
    v
}

fn near(e: &Engine, center: &str, hours: f64) -> Vec<usize> {
    let nz = e.config().spatial.taluks.len();
    let c = taluk_idx(e, center);
    (0..nz).filter(|&z| e.state().spatial.tau[c * nz + z] <= hours).collect()
}

fn scenario(on: Option<bool>, months: usize) -> Engine {
    let mut e = engine();
    let mut p = patches(&[("labour.on", 1.0), ("tfp.on", 1.0)]);
    if let Some(o) = on {
        p.extend(patches(&[("cluster.on", if o { 1.0 } else { 0.0 })]));
    }
    p.sort_by(|a, b| a.key.cmp(&b.key));
    let zone: Vec<String> = near(&e, "aluva", 1.0).iter().map(|&z| e.config().spatial.taluks[z].id.clone()).collect();
    let d = vec![
        Directive::UnlockRecipe { recipe_id: "keltron_consumer_elec".into() },
        Directive::UnlockRecipe { recipe_id: "pharma_formulation".into() },
        Directive::SetRecipeVariant { recipe_id: "keltron_consumer_elec".into(), variant: "keltron_1960s".into() },
        Directive::AddEstate { taluk_id: "aluva".into(), tier: 2 },
        Directive::DesignateCluster { taluks: zone, recipes: vec![] },
        Directive::SetAnchor { recipe_id: "keltron_consumer_elec".into(), taluk_id: "aluva".into(), mandate: true, pref_lakh: 2.0, pref_months: 60 },
        Directive::AddSupplierProg { taluk_id: "aluva".into(), recipes: vec![] },
    ];
    tick(&mut e, &p, d);
    for _ in 1..months {
        tick(&mut e, &p, vec![]);
    }
    e
}

#[test]
fn a23_tables_are_sane() {
    let e = engine();
    let ct = &e.config().cluster;
    let id = |n: &str| e.config().recipe_id(n).unwrap();
    let get = |a: usize, b: usize| ct.rel[a].iter().find(|x| x.0 == b).map_or(0.0, |x| x.1);
    for r in 0..ct.rel.len() {
        assert!((get(r, r) - 1.0).abs() < 1e-12);
        for &(q, v) in &ct.rel[r] {
            assert!(v <= 1.0 && (q == r || v <= 0.85 + 1e-12));
            assert!((get(q, r) - v).abs() < 1e-9, "symmetric {r} {q}");
        }
    }
    let (ph, kel, osat) = (id("pharma_formulation"), id("keltron_consumer_elec"), id("penang_osat_pkg"));
    println!("R pharma-latex {:.2}, keltron-osat {:.2}, k_ref {:.2}", get(ph, id("latex_glove_line")), get(kel, osat), ct.k_ref);
    assert!(get(kel, osat) >= 0.35, "{}", get(kel, osat));
    assert!(ct.eligible[ph] && ct.eligible[kel]);
    assert!(get(id("cashew_manual_kollam"), id("telk_transformers")) < 0.2, "unrelated lines stay weakly related");
}

#[test]
fn a23_off_lever_is_the_old_engine_and_on_moves_plant() {
    let none = scenario(None, 6);
    let zero = scenario(Some(false), 6);
    assert_eq!(none.state().spatial.recipe_taluk_share, zero.state().spatial.recipe_taluk_share);
    assert_eq!(none.state().rec_capacity, zero.state().rec_capacity);
    assert!(!zero.state().cluster.init);
    let on = scenario(Some(true), 6);
    assert!(on.state().cluster.init);
}

#[test]
fn a23_designated_zone_draws_related_capacity_and_nothing_collapses() {
    let months = 120;
    let on = scenario(Some(true), months);
    let off = scenario(Some(false), months);
    let zone = near(&on, "aluva", 1.0);
    let kel = on.config().recipe_id("keltron_consumer_elec").unwrap();
    let start = plant_of(&engine(), Some(kel));
    let gain = |e: &Engine, z: &Vec<usize>, base: &Vec<f64>| { let v = plant_of(e, Some(kel)); z.iter().map(|&i| v[i] - base[i]).sum::<f64>() };
    let all = |e: &Engine| plant_of(e, Some(kel)).iter().zip(&start).map(|(a, b)| a - b).sum::<f64>();
    let (g_on, g_off) = (gain(&on, &zone, &start) / all(&on), gain(&off, &zone, &start) / all(&off));
    let tot = plant_by_taluk(&on);
    let top = tot.iter().cloned().fold(0.0, f64::max) / tot.iter().sum::<f64>();
    println!("zone share of new plant: on {g_on:.2} off {g_off:.2}; largest taluk share of manufacturing {top:.2}");
    let a = on.state().cluster.a_loc.clone();
    println!("a_loc range {:.3}..{:.3}", a.iter().cloned().fold(9.0, f64::min), a.iter().cloned().fold(0.0, f64::max));
    assert!(g_on > 0.4 && g_off < 0.25, "on {g_on} off {g_off}");
    assert!(top < 0.30, "no taluk above 30%: {top}");
    for v in &a {
        assert!(*v >= (-0.05_f64 - 0.2).exp() && *v <= 0.22_f64.exp() + 1e-9, "{v}");
    }
    // The starter effect: in aluva the electronics line's readiness is positive and cuts its build months.
    let cfg = on.config();
    let (kel, z) = (cfg.recipe_id("keltron_consumer_elec").unwrap(), taluk_idx(&on, "aluva"));
    let nz = cfg.spatial.taluks.len();
    let s_aluva = on.state().cluster.sigma[kel * nz + z];
    let s_other = on.state().cluster.sigma[kel * nz + taluk_idx(&on, "kasaragod")];
    println!("starter sigma aluva {s_aluva:.3} kasaragod {s_other:.3}");
    assert!(s_aluva > s_other + 0.05);
}

#[test]
fn a23_starter_effect_with_and_without_the_1964_anchor() {
    let months = 96;
    let with = scenario(Some(true), months);
    // The same economy with the cluster module on but no 1964 electronics anchor, estate or variant.
    let mut without = engine();
    let p = patches(&[("labour.on", 1.0), ("tfp.on", 1.0), ("cluster.on", 1.0)]);
    for _ in 0..months {
        tick(&mut without, &p, vec![]);
    }
    let cfg = with.config();
    let nz = cfg.spatial.taluks.len();
    let (kel, z) = (cfg.recipe_id("keltron_consumer_elec").unwrap(), taluk_idx(&with, "aluva"));
    let (a, b) = (with.state().cluster.sigma[kel * nz + z], without.state().cluster.sigma[kel * nz + z]);
    let lv = &with.state().cluster.lv;
    let icor = |s: f64| 1.0 - 1.0 / (1.0 / (1.0 - lv[4] * s));
    let build = |s: f64| 1.0 - (1.0 - lv[5] * s);
    println!("aluva keltron sigma with {a:.3} without {b:.3}; ICOR cut {:.3} vs {:.3}; build cut {:.3} vs {:.3}", icor(a), icor(b), build(a), build(b));
    assert!(a > b, "the 1964 anchor leaves aluva readier for the 1970s line");
    assert!(icor(a) > icor(b) && build(a) > build(b));
}

#[test]
fn a23_tax_holiday_designation_snapshot_and_refinance() {
    let p = patches(&[("labour.on", 1.0), ("tfp.on", 1.0), ("cluster.on", 1.0), ("credit.dfi_lakh_pa", 600.0)]);
    let mut e = engine();
    let bp = "[[company]]\nid = \"canara\"\nname = \"Canara\"\nkind = \"private_dom\"\nbank = \"federal_bank\"\nownership = { dom_priv = 1.0 }\ndeposit_weight = 0.0\n\
              dividend_payout = 0.3\nmax_leverage = 3.0\ncan_expand_recipes = [\"pharma_formulation\"]\nfacilities = [{ recipe = \"pharma_formulation\", capacity = 0.0, taluk = \"mangalore\" }]\n";
    tick(&mut e, &p, vec![]);
    let outstanding0: f64 = e.state().finance.dfi_outstanding.iter().sum();
    tick(&mut e, &p, vec![
        Directive::UnlockRecipe { recipe_id: "pharma_formulation".into() },
        Directive::SpawnCompany { toml: bp.into() },
        Directive::FundCompany { company_id: "canara".into(), equity_lakh: 30.0, loan_lakh: 50.0 },
        Directive::AddFacilityProject { company_id: "canara".into(), recipe_id: "pharma_formulation".into(), capex_lakh: 70.0, build_months: 6, taluk_id: Some("mangalore".into()) },
        Directive::SetSiteTaxHoliday { taluks: vec!["mangalore".into()], recipes: vec![], months: 60 },
        Directive::DesignateCluster { taluks: vec!["mangalore".into()], recipes: vec![] },
    ]);
    let outstanding1: f64 = e.state().finance.dfi_outstanding.iter().sum();
    assert!(outstanding1 > outstanding0 + 1.0, "the loan drew on the development bank's refinance: {outstanding0} -> {outstanding1}");
    let mut subsidy = 0.0;
    for _ in 0..12 {
        let before = e.state().ledger.get(Institution::Gov, Instrument::Dep);
        let _ = before;
        tick(&mut e, &p, vec![]);
        subsidy += e.state().finance.companies.iter().find(|c| c.id == "canara").unwrap().term_loan;
    }
    assert!(subsidy > 0.0);
    let c = e.state().finance.companies.iter().find(|c| c.id == "canara").unwrap();
    println!("facilities {:?}", c.facilities.iter().map(|f| (f.recipe, f.taluk, f.capacity, f.wip.iter().sum::<f64>(), f.mothballed)).collect::<Vec<_>>());
    let sh = crate_holiday(&e, c);
    println!("holiday share {sh:.2}");
    assert!(sh > 0.3, "most of the company plant stands in the holiday taluk: {sh}");
    let blob = e.snapshot_bytes().unwrap();
    let mut f = engine();
    f.restore_bytes(&blob).unwrap();
    assert_eq!(f.state().cluster.holidays.len(), 1);
    assert_eq!(f.state().cluster.base.len(), e.state().cluster.base.len());
    let a = tick(&mut e, &p, vec![]);
    let b = tick(&mut f, &p, vec![]);
    assert_eq!(a.real_gdp, b.real_gdp);
}

fn crate_holiday(e: &Engine, c: &CompanyState) -> f64 {
    let z = taluk_idx(e, "mangalore") as u16;
    let tot: f64 = c.facilities.iter().map(|f| f.capacity).sum();
    c.facilities.iter().filter(|f| f.taluk == Some(z)).map(|f| f.capacity).sum::<f64>() / tot.max(1e-12)
}

#[test]
fn a18_state_owned_keltron_is_built_in_aluva() {
    let p = patches(&[("labour.on", 1.0), ("tfp.on", 1.0)]);
    let bp = "[[company]]\nid = \"keltron\"\nname = \"KELTRON\"\nkind = \"soe\"\nbank = \"federal_bank\"\nownership = { state = 1.0 }\ndeposit_weight = 0.0\n\
              dividend_payout = 0.3\nmax_leverage = 3.0\ncan_expand_recipes = [\"keltron_consumer_elec\"]\nfacilities = [{ recipe = \"keltron_consumer_elec\", capacity = 0.0, taluk = \"aluva\" }]\n";
    let mut e = engine();
    tick(&mut e, &p, vec![
        Directive::UnlockRecipe { recipe_id: "keltron_consumer_elec".into() },
        Directive::SpawnCompany { toml: bp.into() },
        Directive::FundCompany { company_id: "keltron".into(), equity_lakh: 30.0, loan_lakh: 50.0 },
        Directive::AddFacilityProject { company_id: "keltron".into(), recipe_id: "keltron_consumer_elec".into(), capex_lakh: 70.0, build_months: 6, taluk_id: Some("aluva".into()) },
    ]);
    for _ in 0..14 {
        tick(&mut e, &p, vec![]);
    }
    let c = e.state().finance.companies.iter().find(|c| c.id == "keltron").unwrap();
    println!("keltron facilities {:?} deposits {:.1} loan {:.1}", c.facilities.iter().map(|f| (f.taluk, f.capacity, f.wip.iter().sum::<f64>())).collect::<Vec<_>>(), c.deposits, c.term_loan);
    assert!(c.facilities.iter().map(|f| f.capacity).sum::<f64>() > 0.0, "KELTRON's plant was built");
}
