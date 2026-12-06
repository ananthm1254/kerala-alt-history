//! State action inside the tick: the debt rule, the indexed pay bill and the plan envelope, nationalisation with
//! compensation, and bank resolution.
use econ_config::CompiledConfig;
use econ_finance as fin;
use econ_firms as firms;
use econ_types::*;
use econ_world as world;

use crate::external_flow;

const TINY: f64 = 1e-12;
use Institution::*;
use Instrument::*;

/// Gross public debt the Treasury has issued: bonds, small savings and (Milestone 9A) external debt.
pub(crate) fn public_debt(st: &EconState) -> f64 {
    -(st.ledger.get(Gov, GovBond) + st.ledger.get(Gov, SmallSav) + st.ledger.get(Gov, ExtDebt))
}

/// A19 (D-227): gross public debt with the Provident Fund counted as a Government debt to households (`finance.pf_is_debt`). The debt
/// rule keeps to the marketable debt (`public_debt`): the Fund is a long-dated obligation, not a financing need.
pub(crate) fn public_debt_total(cfg: &CompiledConfig, st: &EconState, levers: &[f64]) -> f64 {
    public_debt(st) + if levers[cfg.core.pf_is_debt] > 0.5 { st.plan.pf_fund.max(0.0) } else { 0.0 }
}

/// The debt rule. Each January and July the tax multiplier steps up while debt is above its target share of
/// annual GDP, and steps back toward 1 once it is clearly below. The multiplier then scales the income, sales and
/// corporate tax levers of the month.
pub(crate) fn debt_rule(cfg: &CompiledConfig, st: &mut EconState, levers: &mut [f64]) {
    let l = &cfg.core;
    if levers[l.fiscal_on] < 0.5 {
        return;
    }
    let r = &cfg.fiscal;
    let target = if levers[l.debt_target] >= 0.0 { levers[l.debt_target] } else { r.debt_gdp_target };
    if (st.month == 1 || st.month == 7) && st.fiscal.nominal_gdp > 0.0 {
        let ratio = public_debt(st) / (12.0 * st.fiscal.nominal_gdp);
        let mult = &mut st.fiscal.tax_rule_mult;
        if ratio > target {
            *mult += r.step_max.min(r.step_gain * (ratio - target));
        } else if ratio < target - r.ratchet_band {
            *mult -= r.step_max.min(r.step_gain * (target - r.ratchet_band - ratio));
        }
        *mult = mult.clamp(1.0, r.mult_max);
    }
    for id in [l.pit_scale, l.sales_rate, l.corp_rate] {
        levers[id] *= st.fiscal.tax_rule_mult;
    }
}

/// 1963 builds W1 (D-218): the IMF stand-by's conditions, applied to this month's levers for `bop.imf_condition_months`: the
/// Bank Rate up `bop.imf_bank_rate_add` and the sales tax up `bop.imf_sales_add` (the deficit cut; the monetisation ceiling is
/// W2's `plan.monetise_cap_gdp`).
pub(crate) fn bop_conditions(cfg: &CompiledConfig, st: &mut EconState, levers: &mut [f64]) {
    let l = &cfg.core;
    let now = st.month_idx as i32;
    let b = &mut st.bop;
    b.imf_active = b.imf_start >= 0 && now < b.imf_end;
    if b.imf_active {
        levers[l.bank_rate] += levers[l.imf_rate_add];
        levers[l.sales_rate] += levers[l.imf_sales_add];
    }
}

/// This month's public pay bill: the caller's figure if it gives one, else the cutover payroll indexed to prices
/// and to public employment.
pub(crate) fn pay_bill(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64], given: f64, pi_year: f64) -> f64 {
    let l = &cfg.core;
    let monthly = pi_year.max(-0.5).ln_1p() / 12.0;
    st.fiscal.pay_index *= (levers[l.da_pass_through] * monthly).exp();
    st.fiscal.employment_index *= (1.0 + levers[l.pub_employment]).max(0.0).powf(1.0 / 12.0);
    if given > 0.0 {
        given
    } else if levers[l.pub_index_on] > 0.5 {
        cfg.cells.opening_public * st.fiscal.pay_index * st.fiscal.employment_index
    } else {
        0.0
    }
}

/// Discretionary purchases (Rs lakh) when the caller gives no budget: a floor share of GDP, rising with revenue
/// buoyancy and with the month's small-savings inflow.
pub(crate) fn plan_envelope(cfg: &CompiledConfig, st: &EconState, levers: &[f64]) -> f64 {
    let f = &st.fiscal;
    if levers[cfg.core.plan_on] < 0.5 || f.gdp0 <= 0.0 {
        return 0.0;
    }
    let r = &cfg.fiscal;
    // Milestone 8.5 (D-133): with the cutover anchor, the trailing twelve months against the first year's mean
    // (zero until the first year is in), so one month's seasonal or cutover revenue does not set the plan.
    let revenue = if cfg.fiscal.cutover_anchor && !f.rev_ring.is_empty() {
        f.rev_ring.iter().sum::<f64>() / f.rev_ring.len() as f64
    } else {
        f.revenue
    };
    let buoyancy = if f.revenue0 > TINY { revenue / f.revenue0 - 1.0 } else { 0.0 };
    let plan = r.min_share_gdp * f.gdp0 * (1.0 + r.rev_buoy * buoyancy) + r.ss_share * f.small_savings_inflow.max(0.0);
    // Milestone 9C: `plan.scale` (default 1) sizes the whole envelope.
    plan.max(r.min_share_gdp * f.nominal_gdp) * levers[cfg.core.plan_scale].max(0.0)
}

/// Carries out rises of the `own.state` lever: the state's share goes up for good, and the previous owners are
/// paid `own.comp_share` of the book equity taken. Households are paid in deposits, which add to the cells' wealth;
/// outside owners are paid abroad, as far as reserves allow. A fall of the share moves ownership without payment.
pub(crate) fn nationalise(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64]) -> f64 {
    let mut paid = 0.0;
    for k in 0..st.finance.companies.len() {
        let c = &st.finance.companies[k];
        let share = firms::company_levers(cfg, c, levers)[3];
        if share < 0.0 || (share.min(1.0) - c.ownership[0]).abs() <= 1e-9 {
            continue;
        }
        let old = c.ownership;
        let new = firms::with_state_share(old, share);
        let taken = new[0] - old[0];
        st.finance.companies[k].ownership = new;
        if taken <= 0.0 {
            continue;
        }
        let c = &st.finance.companies[k];
        let equity =
            (firms::capital_value(cfg, c) * st.cpi + c.deposits - c.wc_loan - c.term_loan).max(0.0);
        let due = levers[cfg.core.comp_share].max(0.0) * taken * equity;
        let private: f64 = old[1..].iter().sum();
        let home = due * old[1] / private.max(TINY);
        let outside = (due * (old[2] + old[3]) / private.max(TINY))
            .min(world::tier_headroom(cfg, &st.world, world::usable_reserves(cfg, &st.world, st.ledger.get(Rbk, Fx)), 4));
        st.ledger.transfer(Gov, Hh, Dep, home);
        for (wealth, share) in st.hh_wealth.iter_mut().zip(&cfg.cells.income_shares) {
            *wealth += home * share[1];
        }
        external_flow(st, Gov, -outside);
        paid += home + outside;
    }
    paid
}

#[derive(Default)]
pub(crate) struct Resolved {
    pub recap: Vec<f64>,
    pub merged: Vec<bool>,
    pub total_recap: f64,
    pub uninsured_loss: f64,
}

/// Takes a share out of every positive holding, so that the cuts add up to `amount` exactly.
fn pro_rata(values: impl Iterator<Item = f64> + Clone, amount: f64) -> Vec<f64> {
    let total: f64 = values.clone().map(|v| v.max(0.0)).sum();
    values.map(|v| if total > TINY { amount * v.max(0.0) / total } else { 0.0 }).collect()
}

/// Banks below the failing capital ratio. Mode 0: the Treasury recapitalises them with bonds. Mode 1: insured
/// deposits are kept whole, uninsured depositors absorb the capital shortfall (the Treasury covers what they
/// cannot), and the bank is merged into the largest sound bank.
pub(crate) fn resolve_banks(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64]) -> Resolved {
    let nb = st.finance.banks.len();
    let mut out = Resolved { recap: vec![0.0; nb], merged: vec![false; nb], ..Default::default() };
    let r = &cfg.resolution;
    if !r.on {
        return out;
    }
    for b in 0..nb {
        let loans = fin::bank_loans(&st.finance, b);
        let bank = &st.finance.banks[b];
        if bank.merged || bank.equity >= r.car_fail * loans - 1e-9 {
            continue;
        }
        // Enough capital to meet the target ratio.
        let shortfall = r.car_target * loans - bank.equity;
        let acquirer = (0..nb)
            .filter(|&a| {
                let x = &st.finance.banks[a];
                a != b && !x.merged && x.equity >= r.car_fail * fin::bank_loans(&st.finance, a)
            })
            .max_by(|&x, &y| st.finance.banks[x].equity.total_cmp(&st.finance.banks[y].equity));
        let insured_merger = levers[cfg.core.resolution_mode].round() as i64 == 1;
        let (true, Some(a)) = (insured_merger, acquirer) else {
            st.ledger.issue(Bank, Gov, GovBond, shortfall);
            st.finance.banks[b].equity += shortfall;
            out.recap[b] = shortfall;
            out.total_recap += shortfall;
            continue;
        };
        let households = st.ledger.get(Hh, Dep).max(0.0);
        let firms_dep = st.ledger.get(Firm, Dep).max(0.0);
        let depositors = households + firms_dep;
        let uninsured = (1.0 - r.insured_share) * st.finance.banks[b].deposit_share * depositors;
        let lost = shortfall.min(uninsured).max(0.0);
        let hh_loss = lost * households / depositors.max(TINY);
        // Households: out of deposits and out of cell wealth, pro rata (Milestone 9A: by the classes' deposits first).
        let cuts = if cfg.portfolio.class_incidence_on {
            crate::external::class_incidence(st, 1, hh_loss)
        } else {
            pro_rata(st.hh_wealth.iter().copied(), hh_loss)
        };
        let hh_loss: f64 = cuts.iter().sum();
        st.ledger.issue(Hh, Bank, Dep, -hh_loss);
        st.hh_wealth.iter_mut().zip(&cuts).for_each(|(w, x)| *w -= x);
        let cuts = pro_rata(st.finance.companies.iter().map(|c| c.deposits), lost - hh_loss);
        let firm_loss: f64 = cuts.iter().sum();
        st.ledger.issue(Firm, Bank, Dep, -firm_loss);
        st.finance.companies.iter_mut().zip(&cuts).for_each(|(c, x)| c.deposits -= x);
        let absorbed = hh_loss + firm_loss;
        let treasury = (shortfall - absorbed).max(0.0);
        st.ledger.issue(Bank, Gov, GovBond, treasury);
        out.recap[b] = treasury;
        out.total_recap += treasury;
        out.uninsured_loss += absorbed;
        out.merged[b] = true;

        let failed = st.finance.banks[b].clone();
        let into = &mut st.finance.banks[a];
        into.equity += failed.equity + absorbed + treasury;
        into.deposit_share += failed.deposit_share;
        into.bad_loans += failed.bad_loans;
        into.profit += failed.profit;
        let gone = &mut st.finance.banks[b];
        gone.equity = 0.0;
        gone.deposit_share = 0.0;
        gone.bad_loans = 0.0;
        gone.profit = 0.0;
        gone.merged = true;
        for c in &mut st.finance.companies {
            if c.bank == b {
                c.bank = a;
            }
            // Syndicated shares the failed bank held pass to the acquirer (D-108).
            if let Some(s) = c.synd.get(b).copied().filter(|s| *s > 0.0) {
                c.synd[b] = 0.0;
                if c.bank != a {
                    c.synd[a] += s;
                }
            }
            c.facilities.iter_mut().filter(|f| f.creditor_bank == b).for_each(|f| f.creditor_bank = a);
        }
    }
    out
}
