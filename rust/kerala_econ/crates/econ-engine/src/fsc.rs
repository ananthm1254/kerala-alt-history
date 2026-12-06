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
