//! The 1965 builds, wave 3: A5 (D-300) the strict credit ceiling, A2 (D-301) the D47 export-book rows on appended recipes, A3 (D-302)
//! the import-absorption target, A1 (D-303) the growth-ceiling guards; wave 4, A1 (D-304) the construction core. Every lever is off at
//! its default.
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

fn engine() -> Engine {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    Engine::from_config_dir(&dir, None, 1962).unwrap()
}

fn run(months: usize, p: &[(&str, f64)]) -> Vec<MonthlyOutput> {
    let mut e = engine();
    let mut out = Vec::new();
    for _ in 0..months {
        let mut patches: Vec<LeverPatch> = p.iter().map(|(k, v)| LeverPatch { key: k.to_string(), value: *v }).collect();
        patches.sort_by(|a, b| a.key.cmp(&b.key));
        let mut x = e.opening_input();
        x.lever_patches = patches;
        out.push(e.tick_month(&x).unwrap());
    }
    out
}

const ZEROS: [(&str, f64); 14] = [
    ("construction.mason_flow", 0.0),
    ("construction.mob_advance", 0.0),
    ("construction.overtime_markup", 0.0),
    ("construction.trade_build_months", 0.0),
    ("construction.trade_icor", 0.0),
    ("construction.util_ceiling", 0.0),
    ("credit.cap_dfi_in", 0.0),
    ("credit.cap_strict", 0.0),
    ("credit.mutual_guar", 0.0),
    ("export.book_d47", 0.0),
    ("fx.absorb_credit", 0.0),
    ("fx.import_target_share", 0.0),
    ("labour.wage_guard", 0.0),
    ("prod.keff_primary", 0.0),
];

#[test]
fn w3_levers_off_are_the_old_engine() {
    let a = run(12, &[]);
    let b = run(12, &ZEROS);
    assert_eq!(a.iter().map(|x| x.real_gdp).collect::<Vec<_>>(), b.iter().map(|x| x.real_gdp).collect::<Vec<_>>());
}

#[test]
fn a2_d47_recipes_are_appended_after_the_sorted_recipes() {
    let e = engine();
    let cfg = e.config();
    let n = cfg.recipes.len();
    let first = cfg.recipes.iter().position(|r| r.appended).expect("appended recipes");
    assert!(cfg.recipes[first..].iter().all(|r| r.appended), "appended recipes come last");
    assert_eq!(n - first, 5);
    for id in ["rubber_footwear", "spice_oleoresin_oils", "wig_hair_goods", "plastic_moulded_goods", "fish_freezing_canning"] {
        let i = cfg.recipe_id(id).unwrap_or_else(|| panic!("{id}"));
        assert!(i >= first, "{id} at {i}");
    }
    // The sorted prefix is still found by binary search.
    assert_eq!(cfg.recipe_id(&cfg.recipes[0].id), Some(0));
}

/// On the starter book the deposit floor of the growth room (`credit_growth_floor`, so a bank with few loans can start) is above 18%
/// of the book, so both counts sit on the floor here and the test only checks the strict count lends no more; the 1965-68 look-ahead from the approved 1964 book is the
/// check against the ceiling itself (+17.8, +14.8, +14.7, +16.7% against 18%).
#[test]
fn a5_strict_ceiling_never_lends_more_than_the_old_count() {
    let g = 0.18;
    let base = [("credit.cap_all", 1.0), ("credit.max_growth", g)];
    let old = run(36, &base);
    let mut p = base.to_vec();
    p.extend([("credit.cap_dfi_in", 1.0), ("credit.cap_strict", 1.0)]);
    let new = run(36, &p);
    let growth = |o: &[MonthlyOutput], y: usize| {
        let book = |m: usize| *o[m].credit_routes.last().expect("credit routes");
        book(12 * y + 11) / book(12 * y - 1) - 1.0
    };
    for y in 1..3 {
        let (a, b) = (growth(&old, y), growth(&new, y));
        println!("year {}: old {a:.4} strict {b:.4}", y + 1);
        assert!(b <= a + 0.005, "year {}: strict {b} old {a}", y + 1);
    }
}

#[test]
fn a1_a3_guards_on_run_clean() {
    let o = run(
        24,
        &[
            ("construction.util_ceiling", 1.35),
            ("credit.mutual_guar", 0.3),
            ("fx.absorb_credit", 0.08),
            ("fx.absorb_on", 1.0),
            ("fx.import_target_share", 0.28),
            ("labour.wage_guard", 0.02),
            ("prod.keff_primary", 1.08),
        ],
    );
    assert!(o.iter().all(|x| x.real_gdp.is_finite() && x.real_gdp > 0.0 && x.wage_index.is_finite()));
}

/// D-304: the construction core on. The advances are paid and worked off inside the Firm sector's books (companies' deposits still sum to
/// the ledger's), the outstanding stock survives a snapshot, and the building trade's plant takes the lever ICOR.
#[test]
fn a1_construction_core_runs_and_keeps_the_books() {
    let p = [
        ("construction.mason_flow", 0.025),
        ("construction.mob_advance", 0.2),
        ("construction.overtime_markup", 0.3),
        ("construction.trade_build_months", 4.0),
        ("construction.trade_icor", 0.85),
        ("construction.util_ceiling", 1.35),
    ];
    let mut e = engine();
    let mut stock = Vec::new();
    for _ in 0..24 {
        let mut x = e.opening_input();
        x.lever_patches = p.iter().map(|(k, v)| LeverPatch { key: k.to_string(), value: *v }).collect();
        let o = e.tick_month(&x).unwrap();
        assert!(o.real_gdp.is_finite() && o.real_gdp > 0.0);
        let st = e.state();
        let firm: f64 = st.finance.companies.iter().map(|c| c.deposits).sum();
        let led = st.ledger.get(Institution::Firm, Instrument::Dep);
        assert!((firm - led).abs() <= 1e-6 * led.abs().max(1.0), "companies {firm} ledger {led}");
        stock.push(st.b65.cons_advance);
    }
    println!("advances outstanding {:?}", stock.iter().step_by(3).map(|x| x.round()).collect::<Vec<_>>());
    assert!(stock.iter().any(|x| *x > 0.0), "advances paid");
    let cfg = e.config();
    let tr = cfg.recipe_id("const_civil_heavy").unwrap();
    assert_eq!((cfg.recipes[tr].icor, cfg.recipes[tr].build_months), (0.85, 4));
    let snap = e.snapshot_bytes().unwrap();
    let mut f = engine();
    f.restore_bytes(&snap).unwrap();
    assert_eq!(f.state().b65.cons_advance, e.state().b65.cons_advance);
}
