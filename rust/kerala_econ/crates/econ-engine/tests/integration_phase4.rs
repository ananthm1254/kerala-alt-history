mod common;
use common::*;
use econ_engine::Engine;
use econ_types::*;

fn company<'a>(o: &'a MonthlyOutput, id: &str) -> &'a CompanyOut {
    o.companies.iter().find(|c| c.id == id).unwrap_or_else(|| panic!("no company {id}"))
}
fn sum(outs: &[MonthlyOutput], f: impl Fn(&MonthlyOutput) -> f64) -> f64 {
    outs.iter().map(f).sum()
}
fn clean(outs: &[MonthlyOutput]) {
    assert!(outs.iter().all(|o| o.ledger_max_row_err <= 1e-9 && o.hh_reconciliation_err <= 1e-9));
}
fn warmed(overlay: Option<&str>, months: usize) -> (Engine, MonthlyInput) {
    let mut e = engine(overlay);
    let input = baseline(&e);
    run(&mut e, months, &input);
    (e, input)
}
fn with(input: &MonthlyInput, patches: &[(&str, f64)]) -> MonthlyInput {
    let mut x = input.clone();
    for (k, v) in patches {
        patch(&mut x, k, *v);
    }
    x
}
fn go(e: &Engine, months: usize, input: &MonthlyInput) -> Vec<MonthlyOutput> {
    let mut x = e.clone();
    let o = run(&mut x, months, input);
    clean(&o);
    o
}
fn capacity(e: &Engine, recipe: &str) -> f64 {
    e.state().rec_capacity[e.config().recipe_id(recipe).unwrap()]
}

#[test]
fn test_capacity_growth_and_gestation_lag() {
    let mut invest = engine(None);
    let mut frozen = invest.clone();
    let input = baseline(&invest);
    let start = capacity(&invest, "retail_services");
    let build = invest.config().recipes[invest.config().recipe_id("retail_services").unwrap()].build_months;
    // Nothing ordered can stand before the build time is over: only the replacement already in the pipeline.
    for m in 1..build {
        invest.tick_month(&input).unwrap();
        let k = capacity(&invest, "retail_services");
        assert!((k / start - 1.0).abs() < 0.002, "capacity moved to {k} from {start} in month {m}");
    }
    let mut a = run(&mut invest, 60 - (build - 1), &input);
    let b = run(&mut frozen, 60, &with(&input, &[("invest.scale", 0.0)]));
    clean(&a);
    assert!(capacity(&invest, "retail_services") > 1.05 * start);
    assert!(capacity(&invest, "retail_services") > 1.05 * capacity(&frozen, "retail_services"));
    let last = a.pop().unwrap();
    let flat = b.last().unwrap();
    assert!(last.real_gdp > flat.real_gdp, "real GDP {} against {}", last.real_gdp, flat.real_gdp);
    let g = invest.config().good_id("services_retail").unwrap();
    assert!(last.good_ration_ratio[g] > flat.good_ration_ratio[g]);
}

const TITANIUM_GOOD: &str = r#"
[[good]]
id = "titanium_pigment"
sector = 7
storable = true
sales_taxable = true
tradable_weight = 0.0
base_price = 1.0
init_inventory = 5.0
inv_target_months = 0.8
price_eta = 0.15
price_clamp = 0.04
cost_push_weight = 0.75

[[recipe]]
id = "titanium_works"
output_good = "titanium_pigment"
mode = "demand_led"
init_capacity = 0.0
umax = 1.1
markup = 0.3
wage_per_unit = 0.3
rain_elasticity = 0.0
tdl_base = 0.0
essential_inputs = [{ good = "electricity_ind", qty = 0.05 }]
substitutable_inputs = []
mat_eff_lever = "prod.eff.default"
en_eff_lever = "prod.eff.default"
tfp_lever = "prod.tfp.mfg"

[[need]]
id = "durables"
goods = [{ id = "titanium_pigment", weight = 0.15, availability = 1.0 }]
"#;

const TITANIUM_COMPANY: &str = r#"
[[company]]
id = "travancore_titanium"
kind = "private_dom"
bank = "travancore_bank"
ownership = { dom_priv = 0.5, foreign_fdi = 0.5 }
init_deposits = 60.0
init_term_loan = 40.0
dividend_payout = 0.6
max_leverage = 2.0
can_expand_recipes = ["titanium_works"]
facilities = [{ recipe = "titanium_works", capacity = 40.0 }]
"#;

#[test]
fn test_plug_and_play_company_spawn_and_soe_mandate() {
    let (mut e, input) = warmed(Some(TITANIUM_GOOD), 6);
    let reserves = e.state().ledger.get(Institution::Rbk, Instrument::Fx);
    e.spawn_company_toml(TITANIUM_COMPANY).unwrap();
    // The foreign half of the capital came in through the reserves.
    assert!((e.state().ledger.get(Institution::Rbk, Instrument::Fx) - reserves - 30.0).abs() < 1e-9);
    assert!(e.spawn_company_toml(TITANIUM_COMPANY).is_err(), "a second company of one id");
    let recipe = e.config().recipe_id("titanium_works").unwrap();
    let out = go(&e, 18, &input);
    assert!(sum(&out, |m| m.recipe_output[recipe]) > 0.0);
    let t = |f: fn(&CompanyOut) -> f64| sum(&out, |m| f(company(m, "travancore_titanium")));
    assert!(t(|c| c.corp_tax) > 0.0, "no corporate tax");
    assert!(t(|c| c.repatriated) > 0.0, "no profit sent abroad");

    // The state holds the board's domestic power price down and pays for new dams.
    let (e, input) = warmed(None, 6);
    let g = e.config().good_id("electricity_dom").unwrap();
    let cap = 0.90;
    let held = go(&e, 48, &with(&input, &[("soe.price_cap_rel.kseb_power", cap), ("soe.capex_inject.kseb_power", 80.0), ("soe.bailout_on", 1.0)]));
    let free = go(&e, 48, &input);
    let base = e.config().goods[g].base_price;
    assert!(held.iter().all(|m| m.good_prices[g] <= cap * base + 1e-12));
    let wip = |o: &[MonthlyOutput]| company(&o[23], "kseb_power").wip;
    assert!(wip(&held) > 1.2 * wip(&free), "pipeline {} against {}", wip(&held), wip(&free));
    // The new dams come on stream after their 36 months.
    let hydro = e.config().recipe_id("hydro_generation").unwrap();
    let built = |patches: &[(&str, f64)]| {
        let mut x = e.clone();
        run(&mut x, 48, &with(&input, patches));
        x.state().rec_capacity[hydro]
    };
    let (paid, unpaid) = (built(&[("soe.price_cap_rel.kseb_power", cap), ("soe.capex_inject.kseb_power", 80.0), ("soe.bailout_on", 1.0)]), built(&[]));
    assert!(paid > unpaid + 5.0, "hydro capacity {unpaid} against {paid}");
}

/// Banks with little capital, so that credit is rationed.
const THIN_BANKS: &str = r#"
[[bank]]
id = "travancore_bank"
opening_equity = 40.0
[[bank]]
id = "federal_bank"
opening_equity = 20.0
[[bank]]
id = "south_indian_bank"
opening_equity = 20.0
[[bank]]
id = "other_banks"
opening_equity = 330.0
"#;

#[test]
fn test_bank_car_slr_credit_rationing_and_directed_credit() {
    let (e, input) = warmed(None, 6);
    let easy = go(&e, 24, &input);
    let tight = go(&e, 24, &with(&input, &[("rbk.crr", 0.30), ("rbk.bank_rate", 0.12)]));
    let at = |o: &[MonthlyOutput], f: fn(&BankOut) -> f64| o[1].banks.iter().map(f).sum::<f64>();
    assert!(at(&tight, |b| b.term_rate) > at(&easy, |b| b.term_rate));
    assert!(at(&tight, |b| b.credit_room) < at(&easy, |b| b.credit_room));
    assert!(sum(&tight, |m| m.investment) < sum(&easy, |m| m.investment));
    // Working capital is not what gets cut: no company is left in arrears for want of a payroll bridge.
    assert!(tight.iter().all(|m| m.companies.iter().all(|c| c.deposits >= -1e-9)));

    // The pool company and the factories' lender: send rationed term credit to manufacturing.
    // Phase 4.5 (D-48): directed weights only matter when bank capital is what binds. The smelter's lender is made
    // thinner, and the coverage gate (tested in integration_phase4_5.rs) is off, or it would refuse the smelter first.
    let overlay = format!(
        "{}\n[[company]]\nid = \"alupuram_smelter\"\nbank = \"other_banks\"\n[underwriting]\non = false\n",
        THIN_BANKS.replace("opening_equity = 330.0", "opening_equity = 210.0")
    );
    let (e, input) = warmed(Some(&overlay), 6);
    let share = |o: &[MonthlyOutput]| {
        let all = sum(o, |m| m.companies.iter().map(|c| c.new_term_loan).sum());
        sum(o, |m| company(m, "alupuram_smelter").new_term_loan) / all.max(1e-12)
    };
    let neutral = go(&e, 24, &input);
    let tilted = go(&e, 24, &with(&input, &[("bank.directed_weight.modern_mfg", 6.0)]));
    assert!(share(&tilted) > share(&neutral), "manufacturing share {} -> {}", share(&neutral), share(&tilted));
}

#[test]
fn test_firm_insolvency_npl_and_bank_equity_hit() {
    let (e, input) = warmed(None, 6);
    // A power price shock on a leveraged smelter whose own price is held down.
    let squeezed = go(
        &e,
        36,
        &with(&input, &[("soe.price_cap_rel.alupuram_smelter", 0.25), ("rbk.bank_rate", 0.12)]),
    );
    let free = go(&e, 36, &with(&input, &[("rbk.bank_rate", 0.12)]));
    assert!(squeezed.iter().any(|m| company(m, "alupuram_smelter").arrears_months > 0), "never in arrears");
    let hit = squeezed
        .iter()
        .position(|m| company(m, "alupuram_smelter").default_amount > 0.0)
        .expect("no default");
    let bank = |m: &MonthlyOutput| m.banks.iter().find(|b| b.id == "south_indian_bank").unwrap().clone();
    let (a, b) = (bank(&squeezed[hit]), bank(&free[hit]));
    assert!(a.equity < b.equity, "equity {} against {}", a.equity, b.equity);
    assert!(a.npl_ratio > b.npl_ratio);
    assert!(a.term_rate > b.term_rate, "credit did not get dearer");
}

#[test]
fn test_sovereign_debt_service_and_monetisation_flag() {
    let (e, input) = warmed(None, 6);
    let mut big = input.clone();
    // Phase 4.5 (D-48): tripled (was doubled). With company borrowing gated, the banks absorb more of a deficit.
    big.public_wage_bill *= 3.0;
    let a = go(&e, 60, &input);
    let b = go(&e, 60, &big);
    let (x, y) = (a.last().unwrap(), b.last().unwrap());
    assert!(y.bond_stock > b[0].bond_stock && y.bond_stock > x.bond_stock);
    assert!(y.gov_interest > b[0].gov_interest && y.gov_interest > x.gov_interest);
    assert!(sum(&b, |m| m.monetised_this_month) > 0.0, "the banks never ran out of appetite");
    assert!(b.iter().any(|m| m.halt_flags.fiscal_monetisation));
    assert!(y.cpi > x.cpi && y.wage_index > x.wage_index, "cpi {} against {}", y.cpi, x.cpi);
}

#[test]
fn test_fdi_logit_pipeline_and_fx_machinery_gate() {
    let (e, input) = warmed(None, 6);
    let closed = go(&e, 48, &input);
    let open = go(&e, 48, &with(&input, &[("fdi.ftz", 1.0), ("tax.corp_rate", 0.05)]));
    assert!(open[0].fdi_commitments > closed[0].fdi_commitments);
    assert!(sum(&open, |m| m.fdi_disbursed) > sum(&closed, |m| m.fdi_disbursed));
    let plant = |o: &[MonthlyOutput]| company(o.last().unwrap(), "fdi_sector").capacity;
    // A factory takes a year: from a standing start, nothing foreign is on line before then.
    let fresh = engine(None);
    let first_year = go(&fresh, 11, &baseline(&fresh));
    assert!(first_year.iter().all(|m| company(m, "fdi_sector").capacity == 0.0), "plant before it could be built");
    assert!(plant(&open) > plant(&closed) && plant(&closed) >= 0.0);

    // Short of capital-goods licences, imported-machinery projects stall; local building goes on.
    let gated = go(&e, 12, &with(&input, &[("fx.capital_licence_cap", 0.1)]));
    let normal = go(&e, 12, &input);
    let kept = |id: &str| sum(&gated, |m| company(m, id).capex) / sum(&normal, |m| company(m, id).capex);
    let (heavy, local) = (kept("alupuram_smelter"), kept("sme_pool"));
    assert!(heavy < 0.75 && local > heavy + 0.15, "smelter kept {heavy}, local firms {local}");
}

#[test]
fn test_household_softmax_portfolio_and_inf_chitty() {
    // [currency, deposits, small savings, chitty, gold]
    let (e, input) = warmed(None, 6);
    let calm = go(&e, 24, &with(&input, &[("finance.pi_e_override", 0.0), ("finance.bank_trust_override", 1.0)]));
    let dear = go(
        &e,
        24,
        &with(&input, &[("finance.pi_e_override", 0.0), ("finance.bank_trust_override", 1.0), ("rbk.bank_rate", 0.14)]),
    );
    let (a, b) = (calm.last().unwrap().portfolio, dear.last().unwrap().portfolio);
    assert!(b[1] > a[1] && b[0] < a[0], "deposits {} -> {}, currency {} -> {}", a[1], b[1], a[0], b[0]);
    let scare = [("finance.pi_e_override", 0.15), ("finance.bank_trust_override", 0.3)];
    let fled = go(&e, 24, &with(&input, &scare));
    let c = fled.last().unwrap().portfolio;
    assert!(c[4] > a[4] && c[0] > a[0] && c[1] < a[1], "{a:?} -> {c:?}");
    let rationed = go(&e, 24, &with(&input, &[scare[0], scare[1], ("fx.gold_licence_cap", 0.0)]));
    assert!(rationed.last().unwrap().gold_qty <= e.state().finance.gold_qty + 1e-9);
    assert!(fled.last().unwrap().gold_qty > e.state().finance.gold_qty);
}

#[test]
fn old_snapshots_are_refused_and_spawned_companies_survive_a_restore() {
    let (mut e, input) = warmed(Some(TITANIUM_GOOD), 3);
    e.spawn_company_toml(TITANIUM_COMPANY).unwrap();
    let blob = e.snapshot_bytes().unwrap();
    let mut other = engine(Some(TITANIUM_GOOD));
    other.restore_bytes(&blob).unwrap();
    assert_eq!(run(&mut e, 12, &input), run(&mut other, 12, &input));
    assert!(other.restore_bytes(&blob[4..]).is_err());
}
