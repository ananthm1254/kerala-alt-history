//! The money side of the tick: interest, debt service and defaults, payouts, investment, bank and company telemetry.
use econ_config::CompiledConfig;
use econ_finance as fin;
use econ_firms as firms;
use econ_types::*;

use crate::external_flow;

const TINY: f64 = 1e-12;
use Institution::*;
use Instrument::*;

#[derive(Default)]
pub(crate) struct Month {
    pub companies: Vec<CompanyOut>,
    pub banks: Vec<BankOut>,
    /// Interest, domestic-owner and bank dividends paid to households this month.
    pub property_income: f64,
    pub construction_wages: f64,
    pub gov_interest: f64,
    pub corp_tax: f64,
    pub soe_dividends: f64,
    pub gov_grants: f64,
    pub investment: f64,
    pub fdi_commit: f64,
    pub fdi_disbursed: f64,
}

/// A bank lends to a company (negative: is repaid). `term` picks the loan book.
fn lend(st: &mut EconState, k: usize, amount: f64, term: bool) {
    let book = if term { TermLoan } else { WcLoan };
    st.ledger.issue(Bank, Firm, book, amount);
    st.ledger.issue(Firm, Bank, Dep, amount);
    let c = &mut st.finance.companies[k];
    c.deposits += amount;
    if term {
        c.term_loan += amount;
    } else {
        c.wc_loan += amount;
    }
}

/// Writes a share of a company's loans off against its bank's equity.
fn write_off(st: &mut EconState, k: usize, share: f64) -> f64 {
    let (wc, term) = {
        let c = &st.finance.companies[k];
        (share * c.wc_loan, share * c.term_loan)
    };
    st.ledger.issue(Bank, Firm, WcLoan, -wc);
    st.ledger.issue(Bank, Firm, TermLoan, -term);
    let c = &mut st.finance.companies[k];
    c.wc_loan -= wc;
    c.term_loan -= term;
    let bank = &mut st.finance.banks[c.bank];
    bank.equity -= wc + term;
    bank.bad_loans += wc + term;
    wc + term
}

/// Interest on public debt and deposits, company debt service (with the working-capital bridge, arrears and
/// default), corporate tax and dividends, and bank dividends.
pub(crate) fn settle(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64], m: &mut Month, bank_new_wc: &mut [f64]) {
    let r = fin::rates(cfg, levers);
    let nb = st.finance.banks.len();
    for b in &mut st.finance.banks {
        b.bad_loans *= cfg.finance.npl_decay;
    }
    // Bank dividends out of last month's profit.
    for b in 0..nb {
        let pay = cfg.finance.bank_payout * st.finance.banks[b].profit.max(0.0);
        let pay = pay.min(st.finance.banks[b].equity.max(0.0));
        st.ledger.transfer(Bank, Hh, Dep, pay);
        st.finance.banks[b].equity -= pay;
        st.finance.banks[b].profit = 0.0;
        m.property_income += pay;
    }
    let earn = |st: &mut EconState, b: usize, x: f64| {
        st.finance.banks[b].equity += x;
        st.finance.banks[b].profit += x;
    };

    let bond_interest = r.bond / 12.0 * st.ledger.get(Bank, GovBond).max(0.0);
    let small_interest = r.small_savings / 12.0 * st.ledger.get(Hh, SmallSav).max(0.0);
    st.ledger.transfer(Gov, Bank, Dep, bond_interest);
    st.ledger.transfer(Gov, Hh, Dep, small_interest);
    m.gov_interest = bond_interest + small_interest;
    let hh_deposit_interest = r.deposit / 12.0 * st.ledger.get(Hh, Dep).max(0.0);
    st.ledger.transfer(Bank, Hh, Dep, hh_deposit_interest);
    m.property_income += small_interest + hh_deposit_interest;
    for b in 0..nb {
        let share = st.finance.banks[b].deposit_share;
        earn(st, b, share * (bond_interest - hh_deposit_interest));
    }

    let mut room = fin::credit_room(cfg, &st.ledger, &st.finance, levers);
    for k in 0..st.finance.companies.len() {
        let b = st.finance.companies[k].bank;
        let own_interest = r.deposit / 12.0 * st.finance.companies[k].deposits.max(0.0);
        st.ledger.transfer(Bank, Firm, Dep, own_interest);
        st.finance.companies[k].deposits += own_interest;
        earn(st, b, -own_interest);

        let (wc_rate, term_rate) = fin::lending_rates(cfg, levers, fin::npl_ratio(&st.finance, b));
        let c = &st.finance.companies[k];
        let interest = (c.wc_loan * wc_rate + c.term_loan * term_rate) / 12.0;
        let amort = c.term_loan / cfg.firms.amort_months.max(1.0);
        let mut short = interest + amort - c.deposits.max(0.0);
        if short > TINY {
            // Working capital has first claim on the bank's room.
            let top_up = short.min(room[b]);
            lend(st, k, top_up, false);
            room[b] -= top_up;
            bank_new_wc[b] += top_up;
            short -= top_up;
        }
        let missed = short > 1e-9;
        let have = st.finance.companies[k].deposits.max(0.0);
        let paid_interest = interest.min(have);
        st.ledger.transfer(Firm, Bank, Dep, paid_interest);
        st.finance.companies[k].deposits -= paid_interest;
        earn(st, b, paid_interest);
        let repaid = amort.min(st.finance.companies[k].deposits.max(0.0));
        lend(st, k, -repaid, true);

        let mut default_amount = 0.0;
        {
            let c = &mut st.finance.companies[k];
            if missed {
                c.arrears_months += 1;
                c.util_cap = (c.util_cap - 0.2).max(0.4);
            } else {
                c.arrears_months = 0;
                c.util_cap = (c.util_cap + 0.1).min(1.0);
            }
        }
        if st.finance.companies[k].arrears_months >= cfg.firms.insolvency_months {
            if st.finance.companies[k].kind == 0 && levers[cfg.core.bailout] > 0.5 {
                let c = &st.finance.companies[k];
                let grant = interest + amort + c.wc_loan;
                st.ledger.transfer(Gov, Firm, Dep, grant);
                st.finance.companies[k].deposits += grant;
                m.gov_grants += grant;
            } else {
                let share = cfg.firms.default_share.clamp(0.0, 1.0);
                default_amount = write_off(st, k, share);
                // The defaulted share of the plant is mothballed.
                let c = &mut st.finance.companies[k];
                c.capacity.iter_mut().for_each(|x| *x *= 1.0 - share);
            }
            st.finance.companies[k].arrears_months = 0;
        }

        let p = firms::profit_payout(cfg, &st.finance.companies[k], levers, paid_interest, 0.0);
        st.ledger.transfer(Firm, Gov, Dep, p.tax + p.gov);
        st.ledger.transfer(Firm, Hh, Dep, p.hh);
        external_flow(st, Firm, -p.abroad);
        st.finance.companies[k].deposits -= p.tax + p.gov + p.hh + p.abroad;
        m.property_income += p.hh;
        m.corp_tax += p.tax;
        m.soe_dividends += p.gov;
        let c = &st.finance.companies[k];
        m.companies.push(CompanyOut {
            id: c.id.clone(),
            interest: paid_interest,
            corp_tax: p.tax,
            dividends_gov: p.gov,
            dividends_hh: p.hh,
            repatriated: p.abroad,
            default_amount,
            ..Default::default()
        });
    }
}

/// Spends on a project: imported machinery goes abroad, the construction wage to households (paid with this month's
/// wages), the rest to supplying firms in the pool company.
fn build(cfg: &CompiledConfig, st: &mut EconState, m: &mut Month, k: usize, recipe: usize, spend: f64) {
    let imported = spend * cfg.recipes[recipe].fx_capex_share;
    external_flow(st, Firm, -imported);
    let wages = (spend - imported) * cfg.firms.capex_wage_share;
    st.ledger.transfer(Firm, Hh, Dep, wages);
    m.construction_wages += wages;
    let supplies = spend - imported - wages;
    let pool = st.finance.companies.iter().position(|c| c.id == cfg.firms.pool_company).unwrap_or(0);
    st.finance.companies[k].deposits -= spend;
    st.finance.companies[pool].deposits += supplies;
    let real = spend / st.cpi.max(TINY);
    firms::push_project(cfg, &mut st.finance.companies[k], recipe, real);
    m.investment += spend;
    m.companies[k].capex += spend;
}

/// Capital spending: wishes, SOE grants, bank term credit by directed weight, and the machinery-licence gate.
pub(crate) fn invest(
    cfg: &CompiledConfig,
    st: &mut EconState,
    levers: &[f64],
    m: &mut Month,
    pi_e: f64,
    bank_new_term: &mut [f64],
) {
    let nr = cfg.recipes.len();
    let margin: Vec<f64> = (0..nr).map(|i| st.good_price[cfg.recipes[i].output] - st.rec_unit_cost[i]).collect();
    // No cost data before the first month's production.
    let margin: Vec<f64> =
        (0..nr).map(|i| if st.rec_unit_cost[i] > 0.0 { margin[i] } else { 0.0 }).collect();
    let (_, term_rate) = fin::lending_rates(cfg, levers, 0.0);
    let wishes =
        firms::desired(cfg, &st.finance.companies, &st.finance.util_ema, &margin, levers, term_rate - pi_e);
    let nc = st.finance.companies.len();
    let price = st.cpi.max(TINY);
    let (mut wanted, mut weight, mut inject) = (vec![0.0; nc], vec![1.0; nc], vec![0.0; nc]);
    let mut target = vec![None; nc];
    for w in &wishes {
        wanted[w.company] += (w.replacement + w.expansion) * price;
        if w.expansion > 0.0 {
            target[w.company] = Some(w.recipe);
        }
    }
    for k in 0..nc {
        let c = &st.finance.companies[k];
        let main = target[k].or_else(|| c.can_expand.first().copied());
        if let Some(i) = main {
            weight[k] = levers[cfg.directed[cfg.goods[cfg.recipes[i].output].sector]].max(0.0);
        }
        if let (Some(l), Some(_)) = (cfg.company_levers.get(&c.id), main) {
            inject[k] = levers[l.capex_inject].max(0.0);
        }
        if inject[k] > 0.0 {
            st.ledger.transfer(Gov, Firm, Dep, inject[k]);
            st.finance.companies[k].deposits += inject[k];
            m.gov_grants += inject[k];
        }
    }
    // Term-loan requests share what room working capital left, by directed weight.
    let room = fin::credit_room(cfg, &st.ledger, &st.finance, levers);
    let own: Vec<f64> =
        (0..nc).map(|k| firms::own_funds(cfg, &st.finance.companies[k], term_rate).max(inject[k])).collect();
    let request: Vec<f64> = (0..nc)
        .map(|k| (wanted[k] - own[k]).max(0.0).min(firms::leverage_room(cfg, &st.finance.companies[k])))
        .collect();
    let mut grant = vec![0.0; nc];
    for b in 0..st.finance.banks.len() {
        let mine: Vec<usize> = (0..nc).filter(|&k| st.finance.companies[k].bank == b).collect();
        let asked: f64 = mine.iter().map(|&k| request[k]).sum();
        if asked <= room[b] {
            mine.iter().for_each(|&k| grant[k] = request[k]);
        } else {
            let scaled: f64 = mine.iter().map(|&k| request[k] * weight[k]).sum();
            mine.iter().for_each(|&k| grant[k] = (room[b] * request[k] * weight[k] / scaled.max(TINY)).min(request[k]));
        }
    }
    let licence = st.world.licence[2].min(levers[cfg.core.capital_cap]);
    for k in 0..nc {
        // A Treasury grant is spent on the company's main project on top of what it wanted.
        let total = wanted[k] + inject[k];
        if total <= TINY {
            continue;
        }
        let funds = own[k] + grant[k] + inject[k];
        let funded = (funds / total).min(1.0);
        let mut plan: Vec<(usize, f64)> = wishes
            .iter()
            .filter(|w| w.company == k)
            .map(|w| (w.recipe, (w.replacement + w.expansion) * price))
            .collect();
        if inject[k] > 0.0 {
            // A grant goes to the first recipe the company lists as expandable.
            if let Some(i) = st.finance.companies[k].can_expand.first().copied() {
                plan.push((i, inject[k]));
            }
        }
        let spend: Vec<(usize, f64)> = plan
            .into_iter()
            .map(|(i, x)| (i, x * funded * firms::licence_scale(cfg.recipes[i].fx_capex_share, licence)))
            .collect();
        let bill: f64 = spend.iter().map(|x| x.1).sum();
        let draw = grant[k].min((bill - own[k].max(inject[k])).max(0.0));
        lend(st, k, draw, true);
        bank_new_term[st.finance.companies[k].bank] += draw;
        m.companies[k].new_term_loan = draw;
        for (i, x) in spend {
            if x > 0.0 {
                build(cfg, st, m, k, i, x);
            }
        }
    }
}

/// Foreign direct investment: the site choice, the backlog, the money coming in and the plant it orders.
pub(crate) fn foreign_investment(
    cfg: &CompiledConfig,
    st: &mut EconState,
    levers: &[f64],
    m: &mut Month,
    infra: f64,
) {
    if levers[cfg.core.fdi_on] < 0.5 {
        return;
    }
    let world_level = (1.0 + cfg.world.fx.world_inflation_annual).powf(st.month_idx as f64 / 12.0);
    let unit_cost = st.wage_index / (st.world.fx_rate * world_level).max(TINY);
    let share = firms::fdi_share(cfg, levers, unit_cost, st.world.fx_rate, st.cpi, infra);
    m.fdi_commit = share * cfg.fdi.global_pool;
    st.finance.fdi_backlog += m.fdi_commit;
    let paid = st.finance.fdi_backlog * cfg.fdi.disburse_rate;
    st.finance.fdi_backlog -= paid;
    m.fdi_disbursed = paid;
    let Some(k) = st.finance.companies.iter().position(|c| c.id == cfg.fdi.company) else { return };
    external_flow(st, Firm, paid);
    st.finance.companies[k].deposits += paid;
    let licence = st.world.licence[2].min(levers[cfg.core.capital_cap]);
    let each = paid / cfg.fdi_recipes.len().max(1) as f64;
    for &i in &cfg.fdi_recipes {
        let x = each * firms::licence_scale(cfg.recipes[i].fx_capex_share, licence);
        if x > 0.0 {
            build(cfg, st, m, k, i, x);
        }
    }
}

/// Covers any company the month left overdrawn with working capital, whatever its bank's room.
pub(crate) fn bridge(st: &mut EconState, bank_new_wc: &mut [f64]) {
    for k in 0..st.finance.companies.len() {
        let short = -st.finance.companies[k].deposits;
        if short > 0.0 {
            lend(st, k, short, false);
            bank_new_wc[st.finance.companies[k].bank] += short;
        }
    }
}

/// Month-end bank and company figures.
pub(crate) fn report(
    cfg: &CompiledConfig,
    st: &EconState,
    levers: &[f64],
    m: &mut Month,
    revenue: &[f64],
    new_wc: &[f64],
    new_term: &[f64],
) {
    let room = fin::credit_room(cfg, &st.ledger, &st.finance, levers);
    let total = fin::deposits(&st.ledger);
    m.banks = st
        .finance
        .banks
        .iter()
        .enumerate()
        .map(|(b, bank)| {
            let loans = fin::bank_loans(&st.finance, b);
            let npl = fin::npl_ratio(&st.finance, b);
            let (wc_rate, term_rate) = fin::lending_rates(cfg, levers, npl);
            BankOut {
                id: bank.id.clone(),
                equity: bank.equity,
                deposits: bank.deposit_share * total,
                loans,
                npl_ratio: npl,
                car: if loans > TINY { bank.equity / loans } else { 1.0 },
                credit_room: room[b],
                wc_rate,
                term_rate,
                new_wc: new_wc[b],
                new_term: new_term[b],
            }
        })
        .collect();
    for (k, c) in st.finance.companies.iter().enumerate() {
        let out = &mut m.companies[k];
        out.deposits = c.deposits;
        out.wc_loan = c.wc_loan;
        out.term_loan = c.term_loan;
        out.capacity = c.capacity.iter().sum();
        out.wip = firms::pipeline_units(c);
        out.output_value = revenue[k];
        out.op_cash = c.op_cash;
        out.arrears_months = c.arrears_months;
    }
}
