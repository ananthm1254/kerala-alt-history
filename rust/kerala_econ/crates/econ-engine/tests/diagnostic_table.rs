//! The 180-month table of the starter fixture. Not a test of anything beyond the ledger limit:
//! cargo test --release -p econ-engine --test diagnostic_table -- --ignored --nocapture
mod common;
use common::*;

#[test]
#[ignore]
fn print_180_month_table() {
    let mut e = engine(None);
    let input = baseline(&e);
    let al = e.config().good_id("aluminium").unwrap();
    let out = run(&mut e, 180, &input);
    println!("| Month | Nom GDP | Real GDP | CPI | FX res | Debt/GDP | KSEB term | KSEB cover | KSEB lev | Alu cap | Alu fill 12m | Alu term | Min CAR | Invest | Max ledger err | Max HH-3 err |");
    println!("|{}", "---|".repeat(16));
    let (mut ledger, mut hh): (f64, f64) = (0.0, 0.0);
    for (i, o) in out.iter().enumerate() {
        ledger = ledger.max(o.ledger_max_row_err);
        hh = hh.max(o.hh_reconciliation_err);
        let m = i + 1;
        if ![1, 6, 12, 24, 36, 48, 60, 84, 96, 120, 144, 168, 180].contains(&m) {
            continue;
        }
        let c = |id: &str| o.companies.iter().find(|c| c.id == id).unwrap();
        let (k, a) = (c("kseb_power"), c("alupuram_smelter"));
        let window = &out[i.saturating_sub(11)..=i];
        let fill = window.iter().map(|x| x.good_ration_ratio[al]).sum::<f64>() / window.len() as f64;
        let plant: f64 = e.state().finance.companies.iter().find(|x| x.id == "kseb_power").unwrap().facilities.iter()
            .map(|f| book_per_unit(&e, f.recipe) * f.capacity).sum();
        let car = o.banks.iter().filter(|b| !b.merged).map(|b| b.car).fold(f64::INFINITY, f64::min);
        println!("| {m} | {:.0} | {:.0} | {:.3} | {:.0} | {:.2} | {:.0} | {:.2} | {:.2} | {:.1} | {:.2} | {:.0} | {:.2} | {:.0} | {:.1e} | {:.1e} |",
            o.nominal_gdp, o.real_gdp, o.cpi, o.fx_reserves, o.public_debt / (12.0 * o.nominal_gdp), k.term_loan,
            k.ebitda_ema / k.debt_service.max(1e-9), (k.term_loan + k.wc_loan) / plant, a.capacity, fill, a.term_loan, car,
            o.investment, ledger, hh);
    }
    let defaults: f64 = out.iter().flat_map(|o| &o.companies).map(|c| c.default_amount).sum();
    println!("defaults over the run: {defaults:.1}; bank stress months: {}", out.iter().filter(|o| o.halt_flags.bank_stress).count());
    assert!(ledger <= 1e-9 && hh <= 1e-9);
}

/// Book value of one unit a month of a recipe's capacity.
fn book_per_unit(e: &econ_engine::Engine, recipe: usize) -> f64 {
    let r = &e.config().recipes[recipe];
    r.icor * 12.0 * e.config().goods[r.output].base_price
}
