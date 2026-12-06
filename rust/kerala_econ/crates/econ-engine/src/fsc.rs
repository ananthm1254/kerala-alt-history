//! 1962 builds R1 (V3-292, D-215): the Food Security Corporation (Core v3's Act 20 of 1961, which takes the ration over on 1 April 1962).
//!
//! The Corporation is a set of memo accounts inside the Government row of the 7x10 ledger, so every ledger identity holds as before:
//! the issue payments and the procurement it buys at cost are its flows, not the Treasury's (the engine reports the Treasury net of
//! them); its balance is reserved from the Treasury's deposits, so the Treasury's deficit financing never spends it; a loss it cannot
//! meet from its balance is borrowed as bonds, from the banks (`fsc.borrow_source` 0, to their bond room, the rest from the Reserve
//! Bank as in the Treasury's own financing) or from the Reserve Bank (1), and bears the bond rate; a surplus first retires its debt.
//! Opening capital is the equalisation account (`fsc.opening_capital_lakh`), the Treasury may grant it money (`fsc.grant_lakh`, a
//! month) or take its debt over (`fsc.debt_takeover_lakh`, the month's amount). With `fsc.on` 0 nothing here runs and the state
//! stays at its default (bit-identical to the engine without it).
use econ_config::CompiledConfig;
use econ_finance as fin;
use econ_firms as firms;
use econ_types::*;

use Institution::*;
use Instrument::*;

#[derive(Clone, Copy, Debug, Default)]
pub(crate) struct Month {
    pub on: bool,
    pub result: f64,
    pub interest: f64,
    pub borrowed: f64,
    pub repaid: f64,
    pub grant: f64,
    pub takeover: f64,
}

pub(crate) fn step(
    cfg: &CompiledConfig,
    st: &mut EconState,
    levers: &[f64],
    ration_paid: f64,
    procurement: f64,
    card_subsidy: f64,
    bond_rate: f64,
) -> Month {
    if levers[cfg.core.fsc_on] < 0.5 {
        return Month::default();
    }
    if !st.fsc.started {
        st.fsc.started = true;
        st.fsc.capital0 = levers[cfg.core.fsc_capital].max(0.0);
        st.fsc.cash = st.fsc.capital0;
    }
    if levers[cfg.core.fsc_spv] > 0.5 {
        return spv_step(cfg, st, levers, ration_paid - procurement - card_subsidy);
    }
    let takeover = levers[cfg.core.fsc_takeover].max(0.0).min(st.fsc.debt);
    st.fsc.debt -= takeover;
    let interest = st.fsc.debt * bond_rate / 12.0;
    let grant = levers[cfg.core.fsc_grant].max(0.0);
    // A1 (1963 builds): the Corporation also pays the card's subsidy on wheat and kerosene (user 2026-12-07: the ration is its
    // responsibility).
    let result = ration_paid - procurement - card_subsidy - interest;
    st.fsc.cash += result + grant;
    st.fsc.cum_surplus += result;
    st.fsc.cum_interest += interest;
    let from_rbk_only = levers[cfg.core.fsc_source].round() as i64 == 1;
    let (mut borrowed, mut repaid) = (0.0, 0.0);
    if st.fsc.cash < 0.0 {
        let need = -st.fsc.cash;
        let from_banks = if from_rbk_only { 0.0 } else { need.min(fin::bond_room(cfg, &st.ledger, &st.finance, levers)) };
        st.ledger.issue(Bank, Gov, GovBond, from_banks);
        st.ledger.issue(Gov, Bank, Dep, from_banks);
        let residual = need - from_banks;
        st.ledger.issue(Rbk, Gov, GovBond, residual);
        st.ledger.issue(Gov, Bank, Dep, residual);
        st.ledger.issue(Bank, Rbk, Res, residual);
        st.finance.borrowed += need;
        st.finance.monetised += residual;
        st.fsc.cash = 0.0;
        st.fsc.debt += need;
        borrowed = need;
    } else if st.fsc.cash > 0.0 && st.fsc.debt > 0.0 {
        let x = st.fsc.cash.min(st.fsc.debt);
        if from_rbk_only {
            st.ledger.issue(Rbk, Gov, GovBond, -x);
            st.ledger.issue(Gov, Bank, Dep, -x);
            st.ledger.issue(Bank, Rbk, Res, -x);
        } else {
            st.ledger.issue(Bank, Gov, GovBond, -x);
            st.ledger.issue(Gov, Bank, Dep, -x);
        }
        st.fsc.cash -= x;
        st.fsc.debt -= x;
        repaid = x;
    }
    Month { on: true, result, interest, borrowed, repaid, grant, takeover }
}

/// A1b (user 2026-12-07): the Corporation as a special-purpose company (kind `spv`), created from this blueprint at switch-on.
pub(crate) const SPV_ID: &str = "food_security_corp";
const SPV_BLUEPRINT: &str = r#"
id = "food_security_corp"
name = "Kerala Food Security Corporation"
kind = "spv"
bank = "travancore_bank"
ownership = { state = 1.0 }
dividend_payout = 0.0
max_leverage = 6.0
can_expand_recipes = ["warehousing_ops"]
facilities = [{ recipe = "warehousing_ops", capacity = 0.0 }]
"#;

/// The Corporation's company, if it has been created.
pub(crate) fn spv_index(st: &EconState) -> Option<usize> {
    st.finance.companies.iter().position(|c| c.kind == 4 && c.id == SPV_ID)
}

/// Creates the company from the memo account: its cash becomes the company's deposits (the Treasury pays it over), the memo account's
/// bonds stay with the Treasury (a takeover), and its depots and godowns get the capacity this month's handling needs at 80% use.
fn spv_create(cfg: &CompiledConfig, st: &mut EconState, handling: f64) -> Option<usize> {
    let raw: econ_config::RawCompany = toml::from_str(SPV_BLUEPRINT).ok()?;
    let mut c = firms::from_raw(cfg, &raw).ok()?;
    if let Some(f) = c.facilities.first_mut() {
        f.capacity = handling / 0.8;
        firms::preload_pipeline(cfg, f);
    }
    let cash = st.fsc.cash.max(0.0);
    st.ledger.transfer(Gov, Firm, Dep, cash);
    c.deposits = cash;
    st.fsc.cash = 0.0;
    st.fsc.debt = 0.0;
    st.finance.companies.push(c);
    st.rec_capacity = firms::recipe_capacity(&st.finance.companies, cfg.recipes.len());
    spv_index(st)
}

/// A1b: the depots' and godowns' work this month, in units of the warehousing service: `fsc.handling` of the value of the rice the
/// card issues. Creates the company on its first month. Returns (good, units).
pub(crate) fn handling_units(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64], ration_units: f64) -> Option<(usize, f64)> {
    if levers[cfg.core.fsc_on] < 0.5 || levers[cfg.core.fsc_spv] <= 0.5 {
        return None;
    }
    let g = cfg.good_id("svc_warehousing")?;
    let value = ration_units * cfg.ration_good.map_or(0.0, |r| st.good_price[r]);
    let units = levers[cfg.core.fsc_handling].max(0.0) * value / st.good_price[g].max(1e-12);
    if spv_index(st).is_none() {
        spv_create(cfg, st, units)?;
    }
    (units > 0.0).then_some((g, units))
}

/// A1b: the Corporation pays its depots' work (its own plant's sale, absorbed by the merchant pool, which is made whole).
pub(crate) fn charge_handling(cfg: &CompiledConfig, st: &mut EconState, value: f64) {
    let Some(k) = spv_index(st) else { return };
    if value <= 0.0 {
        return;
    }
    let c = &mut st.finance.companies[k];
    c.deposits -= value;
    c.op_cash -= value;
    c.ebitda -= value;
    c.running_cost += value;
    let pool = firms::pool_index(cfg, &st.finance.companies);
    let p = &mut st.finance.companies[pool];
    p.deposits += value;
    p.op_cash += value;
    p.merchant_cash += value;
}

/// A1b: the Corporation's month as a company. The ration's flows pass through the Government row as before; their net (`result`:
/// issue payments less procurement and the card's subsidy) and any Treasury grant are paid over to the company. A shortfall is
/// borrowed from its bank as a Treasury-guaranteed term loan; interest and repayment run through the companies' debt service.
fn spv_step(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64], result: f64) -> Month {
    let Some(k) = spv_index(st) else { return Month { on: true, result, ..Default::default() } };
    let grant = levers[cfg.core.fsc_grant].max(0.0);
    st.ledger.transfer(Gov, Firm, Dep, result + grant);
    {
        let c = &mut st.finance.companies[k];
        c.deposits += result + grant;
        c.op_cash += result;
        c.ebitda += result;
    }
    st.fsc.cum_surplus += result;
    let short = -st.finance.companies[k].deposits;
    let borrowed = if short > 0.0 {
        crate::capital::lend(st, k, short, true);
        short
    } else {
        0.0
    };
    Month { on: true, result, interest: 0.0, borrowed, repaid: 0.0, grant, takeover: 0.0 }
}
