//! D48 (D-233): the export-led manufacturing road. `export.fund_gap`, `export.book_wide` and `credit.export_rate`, each off by default.
use std::path::PathBuf;

use econ_engine::Engine;
use econ_types::*;

const NO_SEED: &str = "[firms]\nunlock_seed_capex = 0.0\n";

fn engine(overlay: Option<&str>) -> Engine {
    let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config/kerala_full");
    Engine::from_config_dir(&dir, overlay, 1962).unwrap()
}

fn good_of(e: &Engine, recipe: &str) -> String {
    let c = e.config();
    c.goods[c.recipes[c.recipe_id(recipe).unwrap()].output].id.clone()
}

/// One line's month-end figures.
#[derive(Clone, Debug)]
struct Snap {
    k: f64,
    k0: f64,
    access: f64,
    kx: f64,
    profit_x: f64,
    pull: f64,
    orders: f64,
}

struct Run {
    out: Vec<MonthlyOutput>,
    line: Vec<Snap>,
}

/// Runs the engine `months` with the book on, `recipes` unlocked in month 0 and `patches` (names with `{good}` replaced by the first
/// recipe's output good) set throughout; `line` is the first recipe's figures.
fn run(months: usize, overlay: Option<&str>, recipes: &[&str], patches: &[(&str, f64)]) -> Run {
    let mut e = engine(overlay);
    let r = e.config().recipe_id(recipes[0]).unwrap();
    let good = good_of(&e, recipes[0]);
    let mut p: Vec<LeverPatch> = vec![("trade.eo_book_on", 1.0), ("plan.ledger_on", 0.0)]
        .into_iter()
        .chain(patches.iter().copied())
        .map(|(k, v)| LeverPatch { key: k.replace("{good}", &good), value: v })
        .collect();
    p.sort_by(|a, b| a.key.cmp(&b.key));
    let (mut out, mut line) = (Vec::new(), Vec::new());
    for m in 0..months {
        let mut x = e.opening_input();
        x.lever_patches = p.clone();
        if m == 0 {
            for id in recipes {
                x.directives.push(Directive::UnlockRecipe { recipe_id: id.to_string() });
            }
        }
        let o = e.tick_month(&x).unwrap();
        let st = e.state();
        let g = |v: &Vec<f64>| v.get(r).copied().unwrap_or(0.0);
        line.push(Snap {
            k: st.rec_capacity[r],
            k0: st.book.cap0.get(r).copied().unwrap_or(0.0),
            access: g(&st.xinv.access),
            kx: g(&st.xinv.kx),
            profit_x: g(&st.xinv.profit_x),
            pull: g(&st.xinv.pull),
            orders: o.export_book_orders,
        });
        out.push(o);
    }
    Run { out, line }
}

const GARMENT: &str = "garment_ftz_export";
const GLOVES: &str = "latex_glove_line";

#[test]
fn d48_off_by_default_changes_nothing() {
    let p = [("export.inv_on", 1.0), ("world.price_shock.{good}", 1.5)];
    let a = run(24, None, &[GARMENT], &p);
    let mut q = p.to_vec();
    q.extend([("export.fund_gap", 0.0), ("export.book_wide", 0.0), ("credit.export_rate", -1.0)]);
    let b = run(24, None, &[GARMENT], &q);
    assert_eq!(a.out, b.out);
}

#[test]
fn d48_fund_gap_lets_a_small_line_order_its_whole_gap() {
    let p = [("export.inv_on", 1.0), ("world.price_shock.{good}", 1.5)];
    let plain = run(48, None, &[GARMENT], &p);
    let mut q = p.to_vec();
    q.push(("export.fund_gap", 1.0));
    let fund = run(48, None, &[GARMENT], &q);
    assert!(fund.line[47].k > plain.line[47].k * 1.2, "{} vs {}", fund.line[47].k, plain.line[47].k);
    assert!(fund.out.iter().map(|o| o.export_pull_capex).sum::<f64>() > plain.out.iter().map(|o| o.export_pull_capex).sum::<f64>());
    assert!(fund.out.iter().all(|o| o.ledger_max_row_err <= 1e-9));
}

#[test]
fn d48_book_wide_brings_a_new_industry_into_the_export_book() {
    let p = [("export.inv_on", 1.0), ("world.price_shock.{good}", 1.5), ("export.fund_gap", 1.0)];
    let narrow = run(48, Some(NO_SEED), &[GLOVES], &p);
    let mut q = p.to_vec();
    q.push(("export.book_wide", 1.0));
    let wide = run(48, Some(NO_SEED), &[GLOVES], &q);
    assert!(narrow.line.iter().all(|s| s.access == 0.0 && s.kx == 0.0), "not a book row without the lever");
    assert!(wide.out.iter().map(|o| o.export_pioneers).sum::<f64>() >= 1.0, "a pioneer for gloves");
    assert!(wide.line[47].k > 0.0);
}

#[test]
fn d48_export_credit_lowers_the_hurdle_and_the_treasury_pays_for_it() {
    let p = [("export.inv_on", 1.0), ("world.price_shock.{good}", 1.3), ("export.fund_gap", 1.0)];
    let dear = run(48, None, &[GARMENT], &p);
    let mut q = p.to_vec();
    q.push(("credit.export_rate", 0.0));
    let cheap = run(48, None, &[GARMENT], &q);
    assert!(cheap.line[47].pull > dear.line[47].pull);
    assert!(cheap.line[47].kx >= dear.line[47].kx);
    let paid: f64 = cheap.out.iter().map(|o| o.export_subsidy_paid).sum();
    assert!(paid > 0.0, "the interest subsidy is paid");
    assert!(dear.out.iter().all(|o| o.export_subsidy_paid == 0.0));
    assert!(cheap.out.iter().all(|o| o.ledger_max_row_err <= 1e-9));
}
