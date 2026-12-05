//! Milestone 9A: external sovereign debt and aid (`ExtDebt`), interest on the RBK's government bonds with its profit
//! remitted, and the households' financial assets by class (`hh_class_assets`) with the class incidence of bank and
//! chitty failures.
use econ_config::CompiledConfig;
use econ_types::*;
use econ_world as world;

use crate::capital::Month;
use crate::external_flow;

const TINY: f64 = 1e-12;
use Institution::*;
use Instrument::*;

/// Aid in, then service on the external public debt, then the RBK's bond interest and (each January) its profit
/// remitted. Interest accrues in full (`m.gov_interest`); what usable reserves above the hard floor cannot pay is
/// capitalised (interest) or deferred (principal) and flags `ext_debt_arrears`.
pub(crate) fn sovereign(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64], m: &mut Month) {
    let l = &cfg.core;
    // Concessional aid: foreign exchange to the RBK, deposits to the Treasury; a loan adds to ExtDebt.
    let grant = levers[l.ext_grant].max(0.0) / 12.0;
    let loan = levers[l.ext_loan].max(0.0) / 12.0;
    if grant + loan > 0.0 {
        external_flow(st, Gov, grant + loan);
        st.ledger.issue(Row, Gov, ExtDebt, loan);
    }
    m.ext_grant = grant;
    m.ext_loan = loan;

    let debt = st.ledger.get(Row, ExtDebt).max(0.0);
    if debt > TINY {
        let interest = levers[l.ext_rate].max(0.0) / 12.0 * debt;
        let years = levers[l.ext_amort];
        let amort = if years > 0.0 { debt / (12.0 * years) } else { 0.0 };
        let usable = world::usable_reserves(cfg, &st.world, st.ledger.get(Rbk, Fx));
        // Milestone 9A.5B (D-159): with the waterfall, debt service waits behind tiers 1 and 2 (arrears, not hunger).
        let room = world::tier_headroom(cfg, &st.world, usable, 3);
        let paid_interest = interest.min(room);
        let paid_amort = amort.min((room - paid_interest).max(0.0));
        let paid = paid_interest + paid_amort;
        external_flow(st, Gov, -paid);
        st.ledger.issue(Row, Gov, ExtDebt, interest - paid_interest - paid_amort);
        m.gov_interest += interest;
        m.ext_interest = interest;
        m.ext_service_paid = paid;
        m.ext_arrears = paid + 1e-9 < interest + amort;
    }

    if levers[l.rbk_bond_interest] > 0.5 {
        let r = econ_finance::rates(cfg, levers);
        let rate = cfg.finance.wma_spread.map_or(r.bond, |s| (r.bank + s).max(0.0));
        let interest = rate / 12.0 * st.ledger.get(Rbk, GovBond).max(0.0);
        st.ledger.issue(Gov, Bank, Dep, -interest);
        st.ledger.issue(Bank, Rbk, Res, -interest);
        m.gov_interest += interest;
        m.rbk_interest = interest;
        let nw = st.ledger.net_worth(Rbk);
        let mark = *st.finance.rbk_nw_mark.get_or_insert(nw - interest);
        if st.month == 1 || cfg.finance.rbk_remit_monthly {
            let remit = levers[l.rbk_remit].clamp(0.0, 1.0) * (nw - mark).max(0.0);
            st.ledger.issue(Gov, Bank, Dep, remit);
            st.ledger.issue(Bank, Rbk, Res, remit);
            st.finance.rbk_nw_mark = Some(st.ledger.net_worth(Rbk));
            m.rbk_remit = remit;
        }
    }
}

/// Signed financial wealth of the cells by class.
fn class_sums(st: &EconState) -> [f64; N_CLASSES_HH] {
    let mut v = [0.0; N_CLASSES_HH];
    for (i, w) in st.hh_wealth.iter().enumerate() {
        v[cell_dims(i).3] += w;
    }
    v
}

pub(crate) const N_CLASSES_HH: usize = econ_finance::N_CLASSES;
const CUR: usize = 0;
const DEP: usize = 1;
const GOLD: usize = 4;

/// Opening holdings by class: each asset split over the classes by class wealth times the class's placeholder mix
/// (`portfolio.class_share0`), so every column sums to the ledger. The constant `hh_class_gap` makes each class's
/// deposits the residual of its cells' wealth thereafter.
pub(crate) fn class_open(cfg: &CompiledConfig, st: &mut EconState) {
    let w = class_sums(st);
    let h = econ_finance::holdings(&st.ledger, 0.0);
    let mut a = [[0.0; N_ASSETS]; N_CLASSES_HH];
    for j in 0..N_ASSETS {
        let total = if j == GOLD { st.finance.gold_qty } else { h[j] };
        let weights: Vec<f64> = (0..N_CLASSES_HH).map(|k| w[k].max(0.0) * cfg.portfolio.class_share0[k][j]).collect();
        let sum: f64 = weights.iter().sum();
        for k in 0..N_CLASSES_HH {
            a[k][j] = if sum > TINY { total * weights[k] / sum } else { total / N_CLASSES_HH as f64 };
        }
    }
    for k in 0..N_CLASSES_HH {
        st.hh_class_gap[k] = a[k][..GOLD].iter().sum::<f64>() - w[k];
    }
    st.hh_class_assets = a;
}

/// Each class's deposits: its cells' wealth plus its share of the opening gap, less its other financial assets.
pub(crate) fn class_settle(st: &mut EconState) {
    let w = class_sums(st);
    for k in 0..N_CLASSES_HH {
        let a = &mut st.hh_class_assets[k];
        a[DEP] = w[k] + st.hh_class_gap[k] - a[CUR] - a[2] - a[3];
    }
}

/// Largest gap between a column of `hh_class_assets` and the ledger's household holding (gold: the quantity).
pub(crate) fn class_recon(st: &EconState) -> f64 {
    let h = econ_finance::holdings(&st.ledger, 0.0);
    (0..N_ASSETS)
        .map(|j| {
            let sum: f64 = st.hh_class_assets.iter().map(|a| a[j]).sum();
            let book = if j == GOLD { st.finance.gold_qty } else { h[j] };
            (sum - book).abs()
        })
        .fold(0.0, |a: f64, b| if a.is_nan() || b.is_nan() { f64::NAN } else { a.max(b) })
}

/// Splits the portfolio's aggregate moves of currency, small savings and chitty claims (`delta`) over the classes, in
/// proportion to each class's own move towards its target mix (`rows`) in the same direction; gold by `gold_w`.
pub(crate) fn class_rebalance(st: &mut EconState, rows: &[[f64; N_ASSETS]], delta: [f64; N_ASSETS], gold_qty: f64, gold_w: &[f64; N_CLASSES_HH]) {
    let book = st.hh_class_assets;
    for j in [CUR, 2, 3] {
        let d = delta[j];
        if d == 0.0 {
            continue;
        }
        let wants: Vec<f64> = (0..N_CLASSES_HH)
            .map(|k| {
                let total: f64 = book[k][..GOLD].iter().sum::<f64>().max(0.0);
                let share = rows.get(k).map_or(0.0, |r| r[j] / (1.0 - r[GOLD]).max(TINY));
                (d.signum() * (share * total - book[k][j])).max(0.0)
            })
            .collect();
        let sum: f64 = wants.iter().sum();
        for k in 0..N_CLASSES_HH {
            let fallback = if d > 0.0 { book[k][DEP].max(0.0) } else { book[k][j].max(0.0) };
            let fb_sum: f64 = (0..N_CLASSES_HH).map(|c| if d > 0.0 { book[c][DEP].max(0.0) } else { book[c][j].max(0.0) }).sum();
            let s = if sum > TINY { wants[k] / sum } else if fb_sum > TINY { fallback / fb_sum } else { 1.0 / N_CLASSES_HH as f64 };
            st.hh_class_assets[k][j] += d * s;
        }
    }
    let gsum: f64 = gold_w.iter().sum();
    for k in 0..N_CLASSES_HH {
        st.hh_class_assets[k][GOLD] += gold_qty * if gsum > TINY { gold_w[k] / gsum } else { 1.0 / N_CLASSES_HH as f64 };
    }
}

/// A loss on one asset of the households (`asset`: deposits for a bank haircut, chitty claims for a chitty crash),
/// split over the classes by their holding of it and, inside a class, over its cells by positive wealth. Returns the
/// cuts by cell (they sum to `loss` unless no cell holds positive wealth, when it is spread by persons).
pub(crate) fn class_incidence(st: &EconState, asset: usize, loss: f64) -> Vec<f64> {
    let held: Vec<f64> = (0..N_CLASSES_HH).map(|k| st.hh_class_assets[k][asset].max(0.0)).collect();
    let total: f64 = held.iter().sum();
    let mut pos = [0.0; N_CLASSES_HH];
    for (i, w) in st.hh_wealth.iter().enumerate() {
        pos[cell_dims(i).3] += w.max(0.0);
    }
    let mut cuts = vec![0.0; st.hh_wealth.len()];
    for (i, w) in st.hh_wealth.iter().enumerate() {
        let k = cell_dims(i).3;
        let class_loss = if total > TINY { loss * held[k] / total } else { loss / N_CLASSES_HH as f64 };
        if pos[k] > TINY {
            cuts[i] = class_loss * w.max(0.0) / pos[k];
        }
    }
    let got: f64 = cuts.iter().sum();
    if (got - loss).abs() > 1e-12 * loss.abs().max(1.0) {
        // A class with no positive wealth: its share falls on everyone by persons.
        let people: f64 = st.hh_persons.iter().sum();
        for (c, p) in cuts.iter_mut().zip(&st.hh_persons) {
            *c += (loss - got) * p / people.max(TINY);
        }
    }
    cuts
}

/// `inf.claim_writeoff`: the month's share of households' chitty claims lost (a chitty crash), out of the cells'
/// wealth and by class (`portfolio.class_incidence_on`) or pro rata to wealth. Returns the loss.
pub(crate) fn chitty_writeoff(cfg: &CompiledConfig, st: &mut EconState, share: f64) -> f64 {
    let claims = st.ledger.get(Hh, InfClaim).max(0.0);
    let loss = share.clamp(0.0, 1.0) * claims;
    if loss <= TINY {
        return 0.0;
    }
    let cuts = if cfg.portfolio.class_incidence_on {
        class_incidence(st, 3, loss)
    } else {
        let pos: f64 = st.hh_wealth.iter().map(|w| w.max(0.0)).sum();
        st.hh_wealth.iter().map(|w| loss * w.max(0.0) / pos.max(TINY)).collect()
    };
    let loss: f64 = cuts.iter().sum();
    st.ledger.issue(Hh, Inf, InfClaim, -loss);
    st.hh_wealth.iter_mut().zip(&cuts).for_each(|(w, x)| *w -= x);
    // The class book loses the claims by class.
    let held: Vec<f64> = (0..N_CLASSES_HH).map(|k| st.hh_class_assets[k][3].max(0.0)).collect();
    let total: f64 = held.iter().sum();
    let mut by_class = [0.0; N_CLASSES_HH];
    for (i, c) in cuts.iter().enumerate() {
        by_class[cell_dims(i).3] += c;
    }
    for k in 0..N_CLASSES_HH {
        // The book's own split when it holds claims, so that the column stays equal to the ledger.
        let x = if total > TINY { loss * held[k] / total } else { by_class[k] };
        st.hh_class_assets[k][3] -= x;
    }
    loss
}
