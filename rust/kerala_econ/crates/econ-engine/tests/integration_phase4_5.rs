//! Phase 4.5 hardening: the five acceptance tests of `docs/new_engine/phase_4_5_5_6.md` section 4.
mod common;
use common::*;
use econ_engine::Engine;
use econ_types::*;

fn clean(outs: &[MonthlyOutput]) {
    for o in outs {
        assert!(
            o.ledger_max_row_err <= 1e-9 && o.hh_reconciliation_err <= 1e-9,
            "month {}: ledger {:e}, households {:e}",
            o.month_idx,
            o.ledger_max_row_err,
            o.hh_reconciliation_err
        );
    }
}
fn company<'a>(o: &'a MonthlyOutput, id: &str) -> &'a CompanyOut {
    o.companies.iter().find(|c| c.id == id).unwrap_or_else(|| panic!("no company {id}"))
}
fn bank<'a>(o: &'a MonthlyOutput, id: &str) -> &'a BankOut {
    o.banks.iter().find(|c| c.id == id).unwrap_or_else(|| panic!("no bank {id}"))
}
fn sum(outs: &[MonthlyOutput], f: impl Fn(&MonthlyOutput) -> f64) -> f64 {
    outs.iter().map(f).sum()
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

#[test]
fn test_dscr_gate_prevents_debt_spiral_and_aluminium_survives() {
    let e = engine(None);
    let input = baseline(&e);
    let out = go(&e, 180, &input);
    let max_leverage = |id: &str| e.state().finance.companies.iter().find(|c| c.id == id).unwrap().max_leverage;

    // Every term loan the market approved met the coverage floor and the leverage cap.
    let mut loans = 0;
    for m in &out {
        for c in &m.companies {
            if c.new_term_loan > 1e-9 {
                loans += 1;
                assert!(c.new_loan_dscr >= 1.25 - 1e-6, "month {} {}: coverage {}", m.month_idx, c.id, c.new_loan_dscr);
                assert!(
                    c.lending_leverage <= max_leverage(&c.id) + 1e-9,
                    "month {} {}: leverage {}",
                    m.month_idx,
                    c.id,
                    c.lending_leverage
                );
            }
        }
    }
    assert!(loans > 100, "the gate stopped lending altogether: {loans} loans");

    // The power board's debt levels off: no spiral (it ran from 120 to 6,677 and still rising in Phase 4).
    let debt: Vec<f64> = out.iter().map(|m| company(m, "kseb_power").term_loan).collect();
    let peak = debt.iter().cloned().fold(0.0, f64::max);
    assert!(peak < 5500.0, "power board debt peaked at {peak}");
    assert!(debt[179] <= 1.15 * debt[59], "still rising: {} at month 60, {} at month 180", debt[59], debt[179]);
    assert!(out.iter().all(|m| company(m, "kseb_power").arrears_months == 0));

    // Aluminium survives the spec's first way: the smelter stays solvent under the lenders' discipline. It never
    // misses a payment, defaults or shuts plant.
    for m in &out {
        let c = company(m, "alupuram_smelter");
        assert!(c.arrears_months == 0 && c.default_amount == 0.0 && c.mothballed_capacity <= 1e-9, "month {}", m.month_idx);
    }
    // At least 60% of household demand for aluminium is met over the 180 months. It is not met in every year: the
    // worst twelve months give 57.8% and the September Onam pulse takes one month to 38% (D-49). The second bound
    // only guards against that getting worse.
    let al = e.config().good_id("aluminium").unwrap();
    let recipe = e.config().recipe_id("aluminium_smelting").unwrap();
    let monthly: Vec<f64> = out.iter().map(|m| m.good_ration_ratio[al]).collect();
    let mean = monthly.iter().sum::<f64>() / monthly.len() as f64;
    let worst_year = monthly.windows(12).map(|w| w.iter().sum::<f64>() / 12.0).fold(1.0, f64::min);
    assert!(mean >= 0.60, "mean aluminium fill {mean}");
    assert!(worst_year >= 0.55, "worst twelve months {worst_year}");
    let last = company(&out[179], "alupuram_smelter");
    assert!(last.capacity > 0.50 * 140.0, "smelter capacity {}", last.capacity);
    assert!(out[168..].iter().all(|m| m.recipe_output[recipe] > 0.0));
    assert!(out.iter().all(|m| !m.halt_flags.bank_stress), "bank stress on the baseline");

    // The gate is what keeps it: with the gate off the smelter borrows, defaults and loses its plant.
    let ungated = go(&engine(Some("[underwriting]
on = false
")), 180, &input);
    let gone = company(&ungated[179], "alupuram_smelter").capacity;
    assert!(gone < 0.5 * last.capacity, "ungated smelter capacity {gone} against {}", last.capacity);
}

/// The smelter's lender has little capital, and the smelter's price is held far below cost.
const WEAK_BANK: &str = "[[bank]]\nid = \"south_indian_bank\"\nopening_equity = 14.0\n";

#[test]
fn test_bank_resolution_recap_and_insured_merger() {
    let (e, input) = warmed(Some(WEAK_BANK), 3);
    let crush = [("soe.price_cap_rel.alupuram_smelter", 0.25), ("rbk.bank_rate", 0.12)];
    let car_target = e.config().resolution.car_target;

    // Mode 0: the Treasury recapitalises with bonds.
    let recap = go(&e, 36, &with(&input, &[crush[0], crush[1], ("bank.resolution_mode", 0.0)]));
    let hit = recap.iter().position(|m| m.bank_recap > 0.0).expect("the bank never failed");
    let b = bank(&recap[hit], "south_indian_bank");
    assert!(b.recapitalised > 0.0 && !b.merged);
    assert!(b.car >= car_target - 1e-9, "capital ratio {} after recapitalisation", b.car);
    assert!(recap[hit].halt_flags.bank_stress);
    assert_eq!(recap[hit].uninsured_loss, 0.0, "depositors lost money under a recapitalisation");
    // The bonds are new public debt: more than in the same months with resolution switched off.
    let (off, _) = warmed(Some(&format!("{WEAK_BANK}[resolution]\non = false\n")), 3);
    let left = go(&off, hit + 1, &with(&input, &crush));
    assert!(recap[hit].bond_stock > left[hit].bond_stock + 0.9 * recap[hit].bank_recap);

    // Mode 1: insured deposits kept whole, the uninsured take the loss, the bank is merged away.
    let mut x = e.clone();
    let merge_input = with(&input, &[crush[0], crush[1], ("bank.resolution_mode", 1.0)]);
    let mut merged = Vec::new();
    for _ in 0..36 {
        let deposits_before = x.state().ledger.get(Institution::Hh, Instrument::Dep)
            + x.state().ledger.get(Institution::Firm, Instrument::Dep);
        let share = x.state().finance.banks.iter().find(|b| b.id == "south_indian_bank").unwrap().deposit_share;
        let o = x.tick_month(&merge_input).unwrap();
        let failed = o.banks.iter().any(|b| b.merged && b.id == "south_indian_bank");
        merged.push(o);
        if failed {
            // Only the uninsured 30% of that bank's deposits can be touched (with room for the month's flows).
            let lost = merged.last().unwrap().uninsured_loss;
            assert!(lost > 0.0, "nobody uninsured lost anything");
            assert!(lost <= 0.30 * share * deposits_before * 1.05, "loss {lost} reaches insured deposits");
            break;
        }
    }
    let last = merged.last().unwrap();
    assert!(bank(last, "south_indian_bank").merged, "never merged");
    merged.extend(run(&mut x, 12, &merge_input));
    clean(&merged);
    let st = x.state();
    let gone = st.finance.banks.iter().position(|b| b.id == "south_indian_bank").unwrap();
    assert!(st.finance.banks[gone].deposit_share == 0.0 && st.finance.banks[gone].equity == 0.0);
    assert!(st.finance.companies.iter().all(|c| c.bank != gone), "a company still banks with the failed bank");
    let shares: f64 = st.finance.banks.iter().map(|b| b.deposit_share).sum();
    assert!((shares - 1.0).abs() < 1e-12);
    let equity: f64 = st.finance.banks.iter().map(|b| b.equity).sum();
    assert!((equity - st.ledger.net_worth(Institution::Bank)).abs() < 1e-6);
}

fn capex_overlay() -> String {
    std::fs::read_to_string(config_dir().join("../crates/econ-engine/tests/fixtures/capex_goods.toml")).unwrap()
}

#[test]
fn test_capex_creates_construction_and_machinery_demand() {
    let overlay = capex_overlay();
    let (e, input) = warmed(Some(&overlay), 12);
    let good = |n: &str| e.config().good_id(n).unwrap();
    let (c, mach) = (good("construction"), good("capital_machinery"));
    let build = e.config().recipe_id("building_trades").unwrap();
    let base = go(&e, 6, &input);
    let push = go(&e, 6, &with(&input, &[("soe.capex_inject.kseb_power", 300.0)]));
    // In the first month the extra spending is already demand for both capital goods and output of builders.
    assert!(push[0].capex_orders > base[0].capex_orders + 40.0);
    assert!(push[0].good_demand[c] > base[0].good_demand[c] + 20.0);
    assert!(push[0].good_demand[mach] > base[0].good_demand[mach] + 8.0);
    assert!(sum(&push, |m| m.recipe_output[build]) > 1.02 * sum(&base, |m| m.recipe_output[build]));
    assert!(sum(&push, |m| m.good_supply[c]) > sum(&base, |m| m.good_supply[c]));

    // Starve the builders: only what they can deliver is paid for and only that much plant is started.
    let mut starved = e.clone();
    let mut free = e.clone();
    let small = format!("{overlay}\n[levers.\"prod.tfp.test_builders\"]\ndefault = 1.0\n");
    assert!(Engine::from_config_dir(&config_dir(), Some(&small), 1962).is_ok());
    let mut slow = with(&input, &[("soe.capex_inject.kseb_power", 300.0)]);
    slow.sector_lost_days[8] = 0.8; // the construction-and-utilities sector loses most of the month
    let a = run(&mut free, 1, &with(&input, &[("soe.capex_inject.kseb_power", 300.0)])).remove(0);
    let b = run(&mut starved, 1, &slow).remove(0);
    clean(&[a.clone(), b.clone()]);
    assert!(b.capex_fill < 0.8 && b.capex_fill < a.capex_fill - 0.1, "fill {} against {}", b.capex_fill, a.capex_fill);
    let (kseb_a, kseb_b) = (company(&a, "kseb_power"), company(&b, "kseb_power"));
    assert!(kseb_b.capex < 0.85 * kseb_a.capex, "paid {} against {}", kseb_b.capex, kseb_a.capex);
    // The unspent money is still in the investor's account (the engine checks every account against the ledger).
    assert!(kseb_b.deposits > kseb_a.deposits, "unspent cash {} against {}", kseb_b.deposits, kseb_a.deposits);
    // Plant started falls with what was delivered. Maturing replacement is the same in both runs.
    let pipeline = |x: &Engine| -> f64 {
        let co = x.state().finance.companies.iter().find(|c| c.id == "kseb_power").unwrap();
        co.facilities.iter().map(|f| f.wip.iter().sum::<f64>()).sum()
    };
    let maturing: f64 = {
        let co = e.state().finance.companies.iter().find(|c| c.id == "kseb_power").unwrap();
        co.facilities.iter().map(|f| f.wip[0]).sum()
    };
    let added = |x: &Engine| pipeline(x) - (pipeline(&e) - maturing);
    assert!(added(&starved) < 0.85 * added(&free), "pipeline {} against {}", added(&starved), added(&free));
}

#[test]
fn test_non_saturating_shortage_price_and_fx_hard_floor() {
    // A 20% and a 75% failure of the dams' month: power is unstorable and the recipe supply-led.
    let (e, input) = warmed(None, 12);
    let g = e.config().good_id("hydro_power_raw").unwrap();
    let rise = |lost: f64| {
        let mut x = input.clone();
        x.sector_lost_days = vec![0.0; 13];
        x.sector_lost_days[8] = lost;
        let mut a = e.clone();
        let mut b = e.clone();
        let hit = a.tick_month(&x).unwrap().good_prices[g];
        let calm = b.tick_month(&input).unwrap().good_prices[g];
        hit / calm - 1.0
    };
    let (mild, severe) = (rise(0.20), rise(0.75));
    assert!(mild > 0.0 && severe > mild + 1e-4, "price rises: 20% cut {mild}, 75% cut {severe}");

    // From about three months' cover, a month whose import bill is many times the reserves.
    let (mut e, input) = warmed(Some("[opening]\nfx_reserves = 1500.0\n"), 1);
    let cover = e.tick_month(&input).unwrap().reserve_cover_months;
    let reserves = e.state().ledger.get(Institution::Rbk, Instrument::Fx);
    // Scale reserves' meaning, not the ledger: the bill is shocked until it dwarfs them.
    let mut shock = with(&input, &[("world.price_shock.rice", 12.0), ("world.price_shock.aluminium", 12.0),
        ("world.price_shock.textiles", 12.0), ("world.price_shock.firewood_kerosene", 12.0)]);
    shock.cell_remittances = Vec::new();
    for g in e.config().goods.iter().filter(|g| g.exportable) {
        patch(&mut shock, &format!("trade.export_quota.{}", g.id), 0.0);
    }
    let mut unguarded = Engine::from_config_dir(
        &config_dir(), Some("[opening]\nfx_reserves = 1500.0\n[fx]\nhard_floor_on = false\n"), 1962).unwrap();
    run(&mut unguarded, 2, &input);
    let out = run(&mut e, 18, &shock);
    let wild = run(&mut unguarded, 18, &shock);
    clean(&out);
    let floor = e.config().world.fx.fx_hard_floor;
    let low = out.iter().map(|m| m.fx_reserves).fold(f64::INFINITY, f64::min);
    assert!(low >= floor - 1e-9, "reserves {low} went through the floor (cover {cover}, reserves {reserves})");
    assert!(wild.iter().any(|m| m.fx_reserves < floor), "the shock is too small to test the floor");
    assert!(out.iter().any(|m| m.fx_floor_binding && m.halt_flags.fx_cover_crisis));
}

#[test]
fn test_fiscal_rule_stabilises_public_debt_and_chitty_pays() {
    let e = engine(None);
    let mut input = baseline(&e);
    input.public_wage_bill *= 2.0;
    let inf0 = e.state().ledger.net_worth(Institution::Inf);
    // 240 months: at the spec's step sizes (at most 0.08 each half-year) the rule has barely bitten by month 120.
    let run_rule = |on: f64| {
        let mut x = e.clone();
        let o = run(&mut x, 240, &with(&input, &[("fiscal.rule_on", on)]));
        clean(&o);
        (x, o)
    };
    let (ruled_engine, ruled) = run_rule(1.0);
    let (_, free) = run_rule(0.0);
    let ratio = |m: &MonthlyOutput| m.public_debt / (12.0 * m.nominal_gdp);
    let yearly = |o: &[MonthlyOutput]| -> Vec<f64> {
        o.chunks(12).map(|y| y.iter().map(ratio).sum::<f64>() / 12.0).collect()
    };
    let (a, b) = (yearly(&ruled), yearly(&free));
    let target = e.config().fiscal.debt_gdp_target;
    let peak = a.iter().cloned().fold(0.0, f64::max);
    assert!(ruled.iter().any(|m| m.tax_rule_mult > 1.1), "the rule never raised taxes");
    assert!(free.iter().all(|m| m.tax_rule_mult == 1.0));
    assert!(peak < target + 0.20, "debt peaked at {peak} of GDP with the rule, target {target}");
    assert!(a[19] < peak - 0.01, "debt not turning down: peak {peak}, year 20 {}", a[19]);
    assert!(b[19] > 1.0 && b[19] > b[14] + 0.15, "unruled debt {} then {}", b[14], b[19]);
    assert!(b[19] > a[19] + 0.35, "debt {} without the rule, {} with it", b[19], a[19]);

    // Chitty savers are paid every month, out of borrowers' interest: the pool keeps no money and loses none.
    assert!(ruled.iter().all(|m| m.chitty_paid > 0.0));
    let inf = ruled_engine.state().ledger.net_worth(Institution::Inf);
    assert!((inf - inf0).abs() < 1e-6, "informal pool net worth {inf0} -> {inf}");
}
