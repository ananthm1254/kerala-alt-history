//! The money side of the tick: interest, debt service and distress, payouts, investment behind the lenders' gates,
//! capital orders cleared against real goods, auctions of shut plant, and bank and company telemetry.
use econ_config::CompiledConfig;
use econ_finance as fin;
use econ_firms as firms;
use econ_types::*;
use econ_world as world;

use crate::external_flow;

const TINY: f64 = 1e-12;
use Institution::*;
use Instrument::*;

/// A capital project waiting for this month's goods market: what it wants from home industry and from abroad.
pub(crate) struct Order {
    company: usize,
    recipe: usize,
    taluk: Option<u16>,
    domestic: f64,
    imported: f64,
    build_months: usize,
    /// Units of the construction and machinery goods asked for.
    units: [f64; 2],
    /// D46 (D-231): the share of the project that is export-pulled plant (it exports at `export.chi_inc`).
    xfrac: f64,
    /// A23 (D-270): the starter capability's cut in the capital cost per unit (capacity bought per rupee, 1 = none).
    cap_mult: f64,
}

#[derive(Default)]
pub(crate) struct Month {
    /// A14 (`credit.cap_all`): each bank's book at the start of the month (empty: the ceiling counts from the book as it stands).
    pub book0: Vec<f64>,
    /// A5 (`credit.cap_strict`): `book0` was taken at the start of the month and working capital shares its room.
    pub strict: bool,
    /// A5: the month's change in the banks' loan books by step (settle, sovereign to auto-infrastructure, invest, foreign investment,
    /// projects to the books' close, the overdraft bridge, the rest), then term repayments, refinance outstanding and the book.
    pub credit_routes: Vec<f64>,
    /// Milestone 9D: the ensemble's financial stress hazard this month, a share of company bank loans written off (0 off).
    pub hazard_wave: f64,
    /// D-243: chitty lending this month and chitty debt service paid (Rs lakh).
    pub chitty_lent: f64,
    pub chitty_paid: f64,
    pub companies: Vec<CompanyOut>,
    pub banks: Vec<BankOut>,
    /// Interest, domestic-owner and bank dividends paid to households this month.
    pub property_income: f64,
    pub construction_wages: f64,
    /// Design fees construction projects paid this month (value added of professional services; D-110).
    pub construction_fees: f64,
    pub gov_interest: f64,
    /// Milestone 9C: loans written off by `bank.default_wave` this month.
    pub default_wave: f64,
    pub corp_tax: f64,
    pub soe_dividends: f64,
    pub gov_grants: f64,
    pub plan_project_grants: f64,
    pub plan_effective: f64,
    /// A19 (D-226): the Plan classes' capital-goods import share by recipe (0 = the recipe's own `fx_capex_share`), set at the month's start.
    pub fx_over: Vec<f64>,
    pub pf_contrib: f64,
    pub pf_withdrawn: f64,
    pub plan_fx_import: f64,
    pub ext_prepaid_short: f64,
    pub ext_prepaid_conc: f64,
    pub investment: f64,
    pub fdi_commit: f64,
    pub fdi_disbursed: f64,
    /// Term repayments received by each bank.
    pub repaid: Vec<f64>,
    pub orders: Vec<Order>,
    pub capex_orders: f64,
    pub capex_fill: f64,
    pub fx_bound: bool,
    /// Capital spending becomes construction projects (`construction.on`).
    pub works_on: bool,
    /// Milestone 8: term credit lent under development-bank refinance, and infrastructure projects queued.
    pub dfi_disbursed: f64,
    /// Milestone 8.5 (D-138): this month's strike intensity (1 = normal).
    pub strike_intensity: f64,
    pub auto_infra_starts: f64,
    pub auto_infra_capex: f64,
    /// Milestone 9A (`external::sovereign`).
    pub ext_grant: f64,
    pub ext_loan: f64,
    pub ext_interest: f64,
    pub ext_service_paid: f64,
    pub ext_prepaid: f64,
    pub ext_arrears: bool,
    pub rbk_interest: f64,
    pub rbk_remit: f64,
}

/// A bank lends to a company (negative: is repaid). `term` picks the loan book.
pub(crate) fn lend(st: &mut EconState, k: usize, amount: f64, term: bool) {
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
    // Syndicated holders bear their shares of the term loss (D-108).
    let synd = c.synd.clone();
    let own = c.bank;
    let mut lead = wc + term;
    for (b, s) in synd.iter().enumerate() {
        let x = s * term;
        if x > 0.0 && b != own {
            st.finance.banks[b].equity -= x;
            st.finance.banks[b].bad_loans += x;
            lead -= x;
        }
    }
    let bank = &mut st.finance.banks[own];
    bank.equity -= lead;
    bank.bad_loans += lead;
    wc + term
}

/// A company that has missed payments for too long. A viable one keeps its plant and has part of its debt forgiven;
/// an unviable one has most of it written off and its plant shut until a buyer comes. The pool company stands for
/// thousands of farms and shops and is only ever restructured, and so is a state company (D-120).
fn resolve_distress(cfg: &CompiledConfig, st: &mut EconState, k: usize, out: &mut CompanyOut) {
    if !cfg.distress.on {
        // The Phase 4 rule: write off and scrap the same share of loans and plant.
        let share = cfg.firms.default_share.clamp(0.0, 1.0);
        out.default_amount = write_off(st, k, share);
        st.finance.companies[k].facilities.iter_mut().for_each(|f| f.capacity *= 1.0 - share);
        return;
    }
    let d = &cfg.distress;
    let c = &st.finance.companies[k];
    // Milestone 7.5 (D-120, engine fault): a state company is restructured too, never shut. Shutting it mothballed
    // every plant of a sole public supplier (KSEB's grid in Gate B, month 157) and stopped the port and the economy.
    let viable = c.ebitda_ema > 0.0 || c.kind == 3 || c.kind == 0 || c.kind == 4 || k == firms::pool_index(cfg, &st.finance.companies);
    if viable {
        out.default_amount = write_off(st, k, d.restruct_haircut.clamp(0.0, 1.0));
        let c = &mut st.finance.companies[k];
        c.dividend_freeze = d.dividend_freeze_months;
        c.util_cap = 1.0;
        out.restructured = true;
    } else {
        out.default_amount = write_off(st, k, d.auction_haircut.clamp(0.0, 1.0));
        let c = &mut st.finance.companies[k];
        let bank = c.bank;
        for f in c.facilities.iter_mut().filter(|f| !f.mothballed) {
            f.mothballed = true;
            f.mothball_months = d.auction_lag_months;
            f.creditor_bank = bank;
        }
    }
}

/// Shut plant past its waiting time is sold when home demand for its good goes unmet and it would earn a margin.
/// The buyer is the soundest other domestic company: it pays a share of book value, borrowing what it lacks from the
/// creditor bank. The money first repays the old owner's remaining loans; the rest is the bank's recovery.
pub(crate) fn auctions(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64], m: &mut Month) {
    if !cfg.distress.on {
        return;
    }
    let d = &cfg.distress;
    for k in 0..st.finance.companies.len() {
        let mut j = 0;
        while j < st.finance.companies[k].facilities.len() {
            let f = &mut st.finance.companies[k].facilities[j];
            if !f.mothballed || f.mothball_months > 0 {
                f.mothball_months = f.mothball_months.saturating_sub(1);
                j += 1;
                continue;
            }
            let (recipe, capacity, creditor) = (f.recipe, f.capacity, f.creditor_bank);
            let good = cfg.recipes[recipe].output;
            let wanted = st.good_unmet[good] > d.entry_unmet_thresh;
            let pays = st.rec_unit_cost[recipe] > 0.0 && st.good_price[good] > st.rec_unit_cost[recipe];
            let buyer = (0..st.finance.companies.len())
                .filter(|&b| {
                    let c = &st.finance.companies[b];
                    b != k && c.kind != 2 && c.arrears_months == 0 && c.facilities.iter().all(|f| !f.mothballed)
                })
                .max_by(|&a, &b| st.finance.companies[a].deposits.total_cmp(&st.finance.companies[b].deposits));
            let (true, true, Some(b)) = (wanted, pays, buyer) else {
                j += 1;
                continue;
            };
            let price = d.auction_discount * capacity * firms::capital_per_unit(cfg, recipe);
            let short = (price - st.finance.companies[b].deposits.max(0.0)).max(0.0);
            // Milestone 8.5 (D-136): the acquisition loan is underwritten at the replacement floor, with the plant's
            // margin at the opening utilisation counted in the buyer's earnings.
            if cfg.underwriting.auction_dscr_on && !auction_loan_covered(cfg, st, levers, b, short, capacity, recipe) {
                j += 1;
                continue;
            }
            // Acquisition credit comes from the buyer's own bank.
            lend(st, b, short, true);
            // Repay what the old owner still owes the creditor, then book the rest as recovery.
            let seller_bank = st.finance.companies[k].bank;
            st.finance.companies[b].deposits -= price;
            let mut rest = price;
            if seller_bank == creditor {
                for term in [false, true] {
                    let owed = if term { st.finance.companies[k].term_loan } else { st.finance.companies[k].wc_loan };
                    let pay = owed.min(rest);
                    let book = if term { TermLoan } else { WcLoan };
                    // The buyer's deposit extinguishes the seller's loan.
                    st.ledger.issue(Bank, Firm, book, -pay);
                    st.ledger.issue(Firm, Bank, Dep, -pay);
                    let c = &mut st.finance.companies[k];
                    if term {
                        c.term_loan -= pay;
                    } else {
                        c.wc_loan -= pay;
                    }
                    rest -= pay;
                }
            }
            st.ledger.transfer(Firm, Bank, Dep, rest);
            st.finance.banks[creditor].equity += rest;
            st.finance.banks[creditor].profit += rest;
            let mut plant = st.finance.companies[k].facilities.remove(j);
            plant.mothballed = false;
            let buyer = &mut st.finance.companies[b];
            if !buyer.can_expand.contains(&recipe) {
                buyer.can_expand.push(recipe);
            }
            buyer.facilities.push(plant);
            m.companies[b].acquired_capacity += capacity;
        }
    }
}

/// Milestone 8.5 (D-136): whether a buyer can borrow `short` for plant of `capacity` units of `recipe`: its forward
/// coverage, with the plant's margin at the opening utilisation in its earnings and the new loan's service in its
/// debt service, stays at `underwriting.dscr_replace_min` (or `dscr_min`).
pub(crate) fn auction_loan_covered(
    cfg: &CompiledConfig,
    st: &EconState,
    levers: &[f64],
    b: usize,
    short: f64,
    capacity: f64,
    recipe: usize,
) -> bool {
    if short <= TINY {
        return true;
    }
    let c = &st.finance.companies[b];
    let good = cfg.recipes[recipe].output;
    let (wc_rate, term_rate) = fin::lending_rates(cfg, levers, fin::npl_ratio(&st.finance, c.bank));
    let amort = cfg.firms.amort_months.max(1.0);
    let service = (c.wc_loan * wc_rate + c.term_loan * term_rate) / 12.0 + c.term_loan / amort;
    let margin = capacity * cfg.engine.init_utilisation * (st.good_price[good] - st.rec_unit_cost[recipe]);
    let due = term_rate / 12.0 + 1.0 / amort;
    let min = cfg.underwriting.dscr_replace_min.unwrap_or(cfg.underwriting.dscr_min);
    firms::covered_loan(c.ebitda_ema + margin, service, 0.0, due, min) >= short
}

/// Interest on public debt and deposits, company debt service (with the working-capital bridge, arrears and
/// distress), corporate tax and dividends, and bank dividends.
pub(crate) fn settle(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64], m: &mut Month, bank_new_wc: &mut [f64]) {
    let r = fin::rates(cfg, levers);
    let nb = st.finance.banks.len();
    m.repaid = vec![0.0; nb];
    for b in &mut st.finance.banks {
        b.bad_loans *= cfg.finance.npl_decay;
    }
    // Milestone 9C: a corporate default wave (`bank.default_wave`), written off before the banks' books are read.
    let wave = (levers[cfg.core.default_wave].clamp(0.0, 1.0) + m.hazard_wave).min(1.0);
    if wave > 0.0 {
        let pool = firms::pool_index(cfg, &st.finance.companies);
        for k in 0..st.finance.companies.len() {
            if k != pool && st.finance.companies[k].kind != 3 {
                m.default_wave += write_off(st, k, wave);
            }
        }
    }
    // Bank dividends out of last month's profit; none under corrective action.
    for b in 0..nb {
        let loans = fin::bank_loans(&st.finance, b);
        let weak = cfg.resolution.on && st.finance.banks[b].equity < cfg.resolution.car_warn * loans;
        // Milestone 8: under `finance.car_retain_thresh` of capital over loans the bank keeps its whole profit.
        let retain = st.finance.banks[b].equity < cfg.finance.car_retain_thresh * loans;
        let pay = if weak || retain { 0.0 } else { cfg.finance.bank_payout * st.finance.banks[b].profit.max(0.0) };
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
    // Milestone 8: the banks repay their development-bank refinance and pay the bank rate on it, out of reserves.
    if st.finance.dfi_outstanding.len() == nb {
        let rate = levers[cfg.core.bank_rate].max(0.0) / 12.0;
        for b in 0..nb {
            let owed = st.finance.dfi_outstanding[b];
            if owed <= 0.0 {
                continue;
            }
            let repay = owed * cfg.finance.dfi_amort_monthly.clamp(0.0, 1.0);
            st.ledger.issue(Rbk, Bank, TermLoan, -repay);
            st.ledger.issue(Bank, Rbk, Res, -repay);
            st.finance.dfi_outstanding[b] -= repay;
            let interest = owed * rate;
            st.ledger.issue(Bank, Rbk, Res, -interest);
            earn(st, b, -interest);
        }
    }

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

    let mut room = if m.strict {
        fin::credit_room_book(cfg, &st.ledger, &st.finance, levers, None, false, Some(&m.book0))
    } else {
        fin::credit_room(cfg, &st.ledger, &st.finance, levers)
    };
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
            // Working capital has first claim on the bank's room (Milestone 8.5: within the company's cap).
            let top_up = short.min(room[b]).min(wc_allowance(cfg, &st.finance.companies[k]));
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
        // Syndicated holders earn their shares of the term interest (D-108).
        let mut lead = paid_interest;
        if !st.finance.companies[k].synd.is_empty() && interest > TINY {
            let c = &st.finance.companies[k];
            let term_part = paid_interest * c.term_loan * term_rate / 12.0 / interest;
            let parts: Vec<(usize, f64)> =
                c.synd.iter().enumerate().filter(|(j, s)| **s > 0.0 && *j != b).map(|(j, s)| (j, s * term_part)).collect();
            for (j, x) in parts {
                earn(st, j, x);
                lead -= x;
            }
        }
        earn(st, b, lead);
        let repaid = amort.min(st.finance.companies[k].deposits.max(0.0));
        lend(st, k, -repaid, true);
        m.repaid[b] += repaid;

        let mut out = CompanyOut {
            id: st.finance.companies[k].id.clone(),
            interest: paid_interest,
            debt_service: interest + amort,
            ..Default::default()
        };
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
            // A special-purpose vehicle (kind 4) is guaranteed by the Treasury whatever the bailout lever.
            let kind = st.finance.companies[k].kind;
            if (kind == 0 && levers[cfg.core.bailout] > 0.5) || kind == 4 {
                let c = &st.finance.companies[k];
                let grant = interest + amort + c.wc_loan;
                st.ledger.transfer(Gov, Firm, Dep, grant);
                st.finance.companies[k].deposits += grant;
                m.gov_grants += grant;
            } else {
                resolve_distress(cfg, st, k, &mut out);
            }
            st.finance.companies[k].arrears_months = 0;
        }

        let mut p = firms::profit_payout(cfg, &st.finance.companies[k], levers, paid_interest, 0.0);
        // A23 (D-270): a site tax holiday leaves the tax on the plant it covers with the company.
        let holiday = crate::cluster::holiday_share(cfg, st, &st.finance.companies[k]);
        if holiday > 0.0 {
            p.tax *= 1.0 - holiday;
        }
        // DSCR lock-up: while forward coverage is under the floor, profit after tax stays in the company.
        if cfg.firms.dividend_lockup_on
            && firms::coverage(st.finance.companies[k].ebitda_ema, interest + amort) < cfg.underwriting.dscr_min
        {
            out.dividend_locked = true;
            p.gov = 0.0;
            p.hh = 0.0;
            p.abroad = 0.0;
        }
        // Profit that cannot be converted stays in the company.
        // Milestone 9A.5B (D-159): repatriation ranks in the waterfall's tier 4.
        let headroom = world::tier_headroom(cfg, &st.world, world::usable_reserves(cfg, &st.world, st.ledger.get(Rbk, Fx)), 4);
        if p.abroad > headroom {
            p.abroad = headroom;
            m.fx_bound = true;
        }
        st.ledger.transfer(Firm, Gov, Dep, p.tax + p.gov);
        st.ledger.transfer(Firm, Hh, Dep, p.hh);
        external_flow(st, Firm, -p.abroad);
        let c = &mut st.finance.companies[k];
        c.deposits -= p.tax + p.gov + p.hh + p.abroad;
        c.dividend_freeze = c.dividend_freeze.saturating_sub(1);
        m.property_income += p.hh;
        m.corp_tax += p.tax;
        m.soe_dividends += p.gov;
        out.corp_tax = p.tax;
        out.dividends_gov = p.gov;
        out.dividends_hh = p.hh;
        out.repatriated = p.abroad;
        m.companies.push(out);
    }
}

/// Spends on a project. With capital goods in the catalogue the home part becomes an order for construction and
/// machinery that the month's goods market fills. Without them it is paid at once: imported machinery abroad, a
/// construction wage to households, the rest to the pool company's suppliers.
fn build(cfg: &CompiledConfig, st: &mut EconState, m: &mut Month, k: usize, recipe: usize, spend: f64, months: usize) {
    build_at(cfg, st, m, k, recipe, spend, months, None, 0.0)
}

/// `build` for a plant in a taluk (Milestone 8; None = with the recipe's other plant).
#[allow(clippy::too_many_arguments)]
fn build_at(
    cfg: &CompiledConfig,
    st: &mut EconState,
    m: &mut Month,
    k: usize,
    recipe: usize,
    spend: f64,
    months: usize,
    taluk: Option<u16>,
    xfrac: f64,
) {
    // A23 (`cluster.on`): a project with no fixed taluk goes where the location logit puts it; the starter capability cuts its cost and months.
    let (mut taluk, mut months, mut cap_mult) = (taluk, months, 1.0);
    if st.cluster.active {
        if taluk.is_none() {
            taluk = crate::cluster::choose_taluk(cfg, st, recipe);
        }
        if let Some(z) = taluk {
            (cap_mult, months) = crate::cluster::starter(cfg, st, recipe, z as usize, months);
        }
    }
    if m.works_on {
        // Housing services are built by the housing loop, not by their landlords' plant.
        if cfg.construction.rent_good == Some(cfg.recipes[recipe].output) {
            return;
        }
        if let Some(a) = cfg.construction.recipe_archetype[recipe] {
            crate::xinv::note_start(st, recipe, spend / st.cpi.max(TINY), xfrac);
            crate::works::open_at(cfg, st, a, 0, k, Some(recipe), spend, months, taluk);
            return;
        }
    }
    let share = cfg.recipes[recipe].fx_capex_share.max(m.fx_over.get(recipe).copied().unwrap_or(0.0));
    if let Some((c, mach)) = cfg.capex_goods {
        let domestic = spend * (1.0 - share);
        let const_share = cfg.firms.capex_const_share;
        let units = [domestic * const_share / st.good_price[c], domestic * (1.0 - const_share) / st.good_price[mach]];
        m.capex_orders += domestic;
        m.orders.push(Order { company: k, recipe, taluk, domestic, imported: spend * share, build_months: months, units, xfrac, cap_mult });
        return;
    }
    // Machinery imports leave this month's food bill in reserve (with the waterfall, D-159: tiers 1 and 2).
    let headroom = if cfg.world.fx.waterfall_on {
        world::tier_headroom(cfg, &st.world, world::usable_reserves(cfg, &st.world, st.ledger.get(Rbk, Fx)), 3)
    } else {
        (world::fx_headroom(cfg, world::usable_reserves(cfg, &st.world, st.ledger.get(Rbk, Fx))) - st.food_import_bill).max(0.0)
    };
    let kept = if spend * share > headroom {
        m.fx_bound = true;
        headroom / (spend * share)
    } else {
        1.0
    };
    let spend = spend * kept;
    let imported = spend * share;
    external_flow(st, Firm, -imported);
    let wages = (spend - imported) * cfg.firms.capex_wage_share;
    st.ledger.transfer(Firm, Hh, Dep, wages);
    m.construction_wages += wages;
    let supplies = spend - imported - wages;
    let pool = firms::pool_index(cfg, &st.finance.companies);
    st.finance.companies[k].deposits -= spend;
    st.finance.companies[pool].deposits += supplies;
    let real = spend / st.cpi.max(TINY) * cap_mult;
    firms::push_project_at(cfg, &mut st.finance.companies[k], recipe, real, months, taluk);
    if xfrac > 0.0 {
        crate::xinv::note_units(st, recipe, real / firms::capital_per_unit(cfg, recipe).max(TINY) * xfrac, months);
    }
    m.investment += spend;
    m.companies[k].capex += spend;
}

/// Adds the month's capital orders to final demand.
pub(crate) fn order_demand(cfg: &CompiledConfig, m: &Month, final_demand: &mut [f64]) {
    if let Some((c, mach)) = cfg.capex_goods {
        for o in &m.orders {
            final_demand[c] += o.units[0];
            final_demand[mach] += o.units[1];
        }
    }
}

/// Settles the orders at the cleared market. A project goes ahead in the proportion the scarcer capital good was
/// delivered: both goods are paid for in that proportion, anything over is left in stock, and the unspent money
/// stays in the investor's account. Returns what home industry was paid.
pub(crate) fn settle_orders(
    cfg: &CompiledConfig,
    st: &mut EconState,
    m: &mut Month,
    ratio: &[f64],
) -> f64 {
    m.capex_fill = 1.0;
    let Some((c, mach)) = cfg.capex_goods else { return 0.0 };
    let goods = [c, mach];
    let ordered: [f64; 2] = [0, 1].map(|j| m.orders.iter().map(|o| o.units[j]).sum());
    let fill = [0, 1]
        .iter()
        .filter(|&&j| ordered[j] > TINY)
        .map(|&j| ratio[goods[j]])
        .fold(1.0_f64, f64::min)
        .clamp(0.0, 1.0);
    m.capex_fill = fill;
    for j in 0..2 {
        let g = goods[j];
        if cfg.goods[g].storable {
            st.good_inventory[g] += (ratio[g] - fill).max(0.0) * ordered[j] * (1.0 - cfg.goods[g].spoilage_rate);
        }
    }
    let abroad: f64 = m.orders.iter().map(|o| o.imported * fill).sum();
    let headroom = world::fx_headroom(cfg, world::usable_reserves(cfg, &st.world, st.ledger.get(Rbk, Fx)));
    let convertible = if abroad > headroom {
        m.fx_bound = true;
        headroom / abroad
    } else {
        1.0
    };
    let mut home = 0.0;
    for o in std::mem::take(&mut m.orders) {
        let paid_home = fill * (o.units[0] * st.good_price[c] + o.units[1] * st.good_price[mach]);
        let imported = o.imported * fill * convertible;
        external_flow(st, Firm, -imported);
        st.finance.companies[o.company].deposits -= paid_home + imported;
        home += paid_home;
        // The plant that comes of it: the planned project, scaled by what was delivered.
        let done = if o.imported > 0.0 { fill * convertible } else { fill };
        let real = (o.domestic + o.imported) * done / st.cpi.max(TINY) * o.cap_mult;
        firms::push_project_at(cfg, &mut st.finance.companies[o.company], o.recipe, real, o.build_months, o.taluk);
        if o.xfrac > 0.0 {
            crate::xinv::note_units(st, o.recipe, real / firms::capital_per_unit(cfg, o.recipe).max(TINY) * o.xfrac, o.build_months);
        }
        m.investment += paid_home + imported;
        m.companies[o.company].capex += paid_home + imported;
    }
    home
}

/// A lender's test of one company's new term credit: nothing to a company in arrears, and no more than keeps
/// forward debt-service coverage at the floor. Returns (largest loan, extra earnings and extra service per rupee).
fn underwrite(
    cfg: &CompiledConfig,
    st: &EconState,
    m: &Month,
    k: usize,
    plan: &[(usize, f64)],
    margin: &[f64],
    term_rate: f64,
    dscr: f64,
) -> (f64, f64, f64) {
    let c = &st.finance.companies[k];
    let price = st.cpi.max(TINY);
    let total: f64 = plan.iter().map(|p| p.1).sum();
    // Monthly margin the plant bought with one rupee would earn at current prices and normal utilisation.
    let gain: f64 = plan
        .iter()
        .map(|&(i, x)| {
            let units = 1.0 / (firms::capital_per_unit(cfg, i) * price).max(TINY);
            x / total.max(TINY) * margin[i].max(0.0) * cfg.firms.target_utilisation * units
        })
        .sum();
    let due = term_rate / 12.0 + 1.0 / cfg.firms.amort_months.max(1.0);
    if !cfg.underwriting.on {
        return (firms::NO_LIMIT, gain, due);
    }
    if c.arrears_months > 0 {
        return (0.0, gain, due);
    }
    let limit = firms::covered_loan(c.ebitda_ema, m.companies[k].debt_service, gain, due, dscr);
    (limit, gain, due)
}

/// Draws an approved term loan and records the coverage and leverage it was approved at.
#[allow(clippy::too_many_arguments)]
fn draw_term(
    cfg: &CompiledConfig,
    st: &mut EconState,
    m: &mut Month,
    k: usize,
    amount: f64,
    gain: f64,
    due: f64,
    bank_new_term: &mut [f64],
) {
    if amount <= 1e-9 {
        return;
    }
    let ema = st.finance.companies[k].ebitda_ema;
    let service = m.companies[k].debt_service;
    lend(st, k, amount, true);
    bank_new_term[st.finance.companies[k].bank] += amount;
    m.companies[k].new_term_loan += amount;
    m.companies[k].new_loan_dscr = firms::coverage(ema + gain * amount, service + due * amount);
    m.companies[k].debt_service += due * amount;
    m.companies[k].lending_leverage = firms::leverage(cfg, &st.finance.companies[k]);
}

/// Capital spending: projects ordered from outside, wishes, SOE grants, bank term credit behind the lenders' gates
/// and by directed weight, and the machinery-licence gate.
pub(crate) fn invest(
    cfg: &CompiledConfig,
    st: &mut EconState,
    levers: &[f64],
    m: &mut Month,
    pi_e: f64,
    bank_new_term: &mut [f64],
) {
    let nr = cfg.recipes.len();
    // No cost data before the first month's production.
    let margin: Vec<f64> = (0..nr)
        .map(|i| if st.rec_unit_cost[i] > 0.0 { st.good_price[cfg.recipes[i].output] - st.rec_unit_cost[i] } else { 0.0 })
        .collect();
    let (_, term_rate) = fin::lending_rates(cfg, levers, 0.0);
    let licence = st.world.licence[2].min(levers[cfg.core.capital_cap]);
    let nc = st.finance.companies.len();
    let price = st.cpi.max(TINY);
    // D-241 (`finance.book_revalue`): lenders value plant at current prices (its cutover book times the CPI), not at 1961 prices
    // against debts in today's rupees.
    let bm = if levers[cfg.core.book_reval] > 0.5 { price } else { 1.0 };
    // D-243: chitty debts are served first: interest at `credit.chitty_rate` and a 36th of the principal, out of the pool's deposits.
    for k in 0..st.chitty.len().min(nc) {
        let d = st.chitty[k];
        if d <= 1e-9 {
            continue;
        }
        let rate = levers[cfg.core.chitty_rate].max(0.0);
        let (int, prin) = (d * rate / 12.0, d / 36.0);
        let cash = st.finance.companies[k].deposits.max(0.0);
        let pay_int = int.min(cash);
        let pay_prin = prin.min(cash - pay_int);
        st.ledger.transfer(Firm, Inf, Dep, pay_int + pay_prin);
        st.ledger.issue(Inf, Firm, InfClaim, -pay_prin);
        st.finance.companies[k].deposits -= pay_int + pay_prin;
        st.chitty[k] -= pay_prin;
        m.chitty_paid += pay_int + pay_prin;
    }
    // Milestone 8: this month's development-bank refinance; what is not lent lapses after `dfi_carry_months`.
    // A8 (D-290, `credit.dfi.pf_share`): last month's Provident Fund contributions on-lent through the refinance add to the month's.
    let dfi = levers[cfg.core.dfi].max(0.0) / 12.0 + st.b64.pf_dfi;
    st.finance.dfi_avail = (st.finance.dfi_avail + dfi).min(dfi * cfg.finance.dfi_carry_months.max(1.0));

    // A14 (`credit.cap_all`): ordered projects borrow within their bank's capped room.
    let mut pend_room = if levers[cfg.core.credit_cap_all] > 0.5 {
        Some(fin::credit_room_book(cfg, &st.ledger, &st.finance, levers, Some(&m.repaid), false, Some(&m.book0)))
    } else {
        None
    };
    for p in std::mem::take(&mut st.finance.pending) {
        let k = p.company;
        let own = firms::own_funds(cfg, &st.finance.companies[k], term_rate);
        let (limit, gain, due) =
            underwrite(cfg, st, m, k, &[(p.recipe, p.capex)], &margin, term_rate, cfg.underwriting.dscr_min);
        // D-240 (`construction.bridge_loan`): an ordered project is lent against the plant it will be (project finance), within the
        // company's leverage cap; the coverage test is waived for it, as the plant earns nothing until it stands.
        let (room, limit) = if levers[cfg.core.cons_bridge] > 0.5 {
            (firms::leverage_room_at(cfg, &st.finance.companies[k], bm) + st.finance.companies[k].max_leverage * p.capex / (1.0 + st.finance.companies[k].max_leverage), f64::INFINITY)
        } else {
            (firms::leverage_room_at(cfg, &st.finance.companies[k], bm), limit)
        };
        let mut loan = (p.capex - own).max(0.0).min(room).min(limit);
        if let Some(r) = pend_room.as_mut() {
            let b = st.finance.companies[k].bank;
            loan = loan.min(r[b].max(0.0));
            r[b] -= loan;
        }
        draw_term(cfg, st, m, k, loan, gain, due, bank_new_term);
        let spend =
            p.capex.min(own + loan) * firms::licence_scale(cfg.recipes[p.recipe].fx_capex_share, licence);
        if spend > TINY {
            build_at(cfg, st, m, k, p.recipe, spend, p.build_months, p.taluk, 0.0);
        }
    }

    // D46 (D-231): the export pull (by recipe: pull_x and the plant gap) and the pioneer plants of lines with no plant yet.
    let xon = world::xinv_on(cfg, st, levers);
    let xd: Vec<(f64, f64)> = if xon {
        (0..nr).map(|i| if st.xinv.cand.get(i) == Some(&true) { (st.xinv.pull[i], st.xinv.gap[i]) } else { (0.0, 0.0) }).collect()
    } else {
        Vec::new()
    };
    let mut wishes =
        firms::desired_x(cfg, &st.finance.companies, &keff_util(cfg, st, levers), &margin, levers, term_rate - pi_e, &xd);
    let mut pioneers: Vec<(usize, usize)> = Vec::new();
    if xon {
        // Foreign investment first when a free-trade zone is open and the pool has funds (`foreign_investment` builds those pioneers; the
        // pool's route opens after six months of the foreign route failing to fund one); otherwise the investor pool, through the same wish.
        let fdi_route = levers[cfg.core.fdi_ftz] > 0.0
            && levers[cfg.core.fdi_on] >= 0.5
            && st.finance.companies.iter().any(|c| c.id == cfg.fdi.company);
        for r in 0..nr {
            if !(st.xinv.cand.get(r) == Some(&true) && st.xinv.pioneer[r]) || (fdi_route && st.xinv.fdi_fail[r] < 6) {
                continue;
            }
            let k = st
                .finance
                .companies
                .iter()
                .position(|c| c.kind == 3 && c.can_expand.contains(&r))
                .or_else(|| st.finance.companies.iter().position(|c| c.id == "modern_mfg_pool"))
                .unwrap_or_else(|| firms::pool_index(cfg, &st.finance.companies));
            let value = crate::xinv::pioneer_units(cfg, levers, r) * firms::capital_per_unit(cfg, r);
            wishes.push(firms::Wish { company: k, recipe: r, replacement: 0.0, expansion: value, export: value });
            pioneers.push((k, r));
        }
    }
    // Milestone 7 (D-107): a good whose home plant has reached its policy ceiling (`prod.cap_limit.<good>`, output
    // units a month; below 0 none) gets no expansion; replacement goes on.
    let mut good_cap = vec![0.0; cfg.goods.len()];
    for (r, rec) in cfg.recipes.iter().enumerate() {
        good_cap[rec.output] += st.rec_capacity[r];
    }
    for w in &mut wishes {
        let g = cfg.recipes[w.recipe].output;
        let limit = levers[cfg.good_levers[g].cap_limit];
        if limit >= 0.0 && good_cap[g] >= limit {
            w.expansion = 0.0;
            w.export = 0.0;
        }
    }
    // D46: lenders weigh the export margin by the export-pulled share of each wish (`export.chi_inc` of it exports).
    let chi_i = levers[cfg.core.xi_chi].clamp(0.0, 1.0);
    let margin_k: Vec<Option<Vec<f64>>> = (0..nc)
        .map(|k| {
            if !xon || !wishes.iter().any(|w| w.company == k && w.export > 0.0) {
                return None;
            }
            let mut mk = margin.clone();
            for w in wishes.iter().filter(|w| w.company == k && w.export > 0.0) {
                let c = chi_i * (w.export / (w.replacement + w.expansion).max(TINY)).clamp(0.0, 1.0);
                mk[w.recipe] = (1.0 - c) * margin[w.recipe] + c * st.xinv.xmargin[w.recipe];
            }
            Some(mk)
        })
        .collect();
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
            let (legacy, own) = cfg.directed[cfg.goods[cfg.recipes[i].output].sector.ix()];
            weight[k] = (levers[legacy] * own.map_or(1.0, |l| levers[l])).max(0.0);
            inject[k] = firms::company_levers(cfg, c, levers)[2].max(0.0);
        }
        if inject[k] > 0.0 {
            st.ledger.transfer(Gov, Firm, Dep, inject[k]);
            st.finance.companies[k].deposits += inject[k];
            m.gov_grants += inject[k];
        }
    }
    // Term-loan requests share what room working capital left, by directed weight. Milestone 7 (D-108): the growth
    // ceiling counts net expansion only (repayments roll over), and replacement credit may use the room up to the
    // capital and liquidity ceilings.
    let fp = &cfg.finance;
    let room = if m.book0.is_empty() {
        fin::credit_room_with(cfg, &st.ledger, &st.finance, levers, Some(&m.repaid), false)
    } else {
        fin::credit_room_book(cfg, &st.ledger, &st.finance, levers, Some(&m.repaid), false, Some(&m.book0))
    };
    // A5 (`credit.cap_dfi_in` under `credit.cap_strict`): the month's development-bank refinance is reserved inside the ceiling's room
    // (the banks' own term credit shares what is left), so the refinance directs credit but does not add to it.
    let dfi_in = m.strict && levers[cfg.b64[econ_config::bl::CREDIT_CAP_DFI_IN]] > 0.5;
    let mut dfi_reserved = f64::INFINITY;
    let room = if dfi_in {
        let tot: f64 = room.iter().map(|x| x.max(0.0)).sum();
        let res = st.finance.dfi_avail.max(0.0).min(tot);
        dfi_reserved = res;
        let f = if tot > TINY { 1.0 - res / tot } else { 1.0 };
        room.iter().map(|x| x * f).collect()
    } else {
        room
    };
    // A14 (`credit.cap_all`): replacement credit shares the capped room.
    let hard_room = if fp.credit_cap_net_of_amort && levers[cfg.core.credit_cap_all] <= 0.5 {
        fin::credit_room_with(cfg, &st.ledger, &st.finance, levers, Some(&m.repaid), true)
    } else {
        room.clone()
    };
    let mut rep_part = vec![0.0; nc];
    let own: Vec<f64> =
        (0..nc).map(|k| firms::own_funds(cfg, &st.finance.companies[k], term_rate).max(inject[k])).collect();
    let mut gains = vec![(0.0, 0.0); nc];
    let mut request = vec![0.0; nc];
    for k in 0..nc {
        let bank_rate = fin::lending_rates(cfg, levers, fin::npl_ratio(&st.finance, st.finance.companies[k].bank)).1;
        let plan: Vec<(usize, f64)> = wishes
            .iter()
            .filter(|w| w.company == k)
            .map(|w| (w.recipe, w.replacement + w.expansion))
            .collect();
        let dscr = cfg.underwriting.dscr_min;
        let mg: &[f64] = margin_k[k].as_deref().unwrap_or(&margin);
        let (limit, gain, due) = underwrite(cfg, st, m, k, &plan, mg, bank_rate, dscr);
        gains[k] = (gain, due);
        // D46: a pioneer plant is lent against its own value up to the company's `max_leverage` (a pool with no plant yet has no collateral).
        let pioneer_collateral: f64 = pioneers
            .iter()
            .filter(|p| p.0 == k)
            .map(|&(_, r)| crate::xinv::pioneer_units(cfg, levers, r) * firms::capital_per_unit(cfg, r) * price)
            .sum::<f64>()
            * st.finance.companies[k].max_leverage;
        let mut room_k = firms::leverage_room_at(cfg, &st.finance.companies[k], bm) + pioneer_collateral;
        // A1 (D-303, `credit.mutual_guar`): a mutual guarantee fund stands behind this share of a small-firm pool's request.
        if st.finance.companies[k].kind == 3 {
            room_k += levers[cfg.b64[econ_config::bl::MUTUAL_GUAR]].clamp(0.0, 1.0) * (wanted[k] - own[k]).max(0.0);
        }
        // D48 (D-234, `credit.export_lc`): the export-pulled part is lent against the order book, outside the leverage and coverage gates.
        let lc = levers[cfg.core.xi_lc].clamp(0.0, 1.0)
            * wishes.iter().filter(|w| w.company == k).map(|w| w.export).sum::<f64>()
            * price;
        request[k] = (wanted[k] - own[k]).max(0.0).min(room_k + lc).min(limit + lc);
        // Pure replacement is refinanced at the lower floor, if one is set.
        if let Some(rep_min) = cfg.underwriting.dscr_replace_min.filter(|x| *x < dscr) {
            let rep_plan: Vec<(usize, f64)> =
                wishes.iter().filter(|w| w.company == k).map(|w| (w.recipe, w.replacement)).collect();
            let replace: f64 = rep_plan.iter().map(|x| x.1).sum::<f64>() * price;
            let (rep_limit, _, _) = underwrite(cfg, st, m, k, &rep_plan, mg, bank_rate, rep_min);
            let rep_request = (replace - own[k]).max(0.0).min(room_k).min(rep_limit);
            if rep_request > request[k] {
                request[k] = rep_request;
                m.companies[k].replacement_credit = true;
            }
            rep_part[k] = rep_request.min(request[k]);
        }
    }
    let mut grant = vec![0.0; nc];
    let nb = st.finance.banks.len();
    let mut left = vec![0.0; nb];
    let mut weak = vec![false; nb];
    let share = |grant: &mut [f64], mine: &[usize], ask: &[f64], room: f64| -> f64 {
        let asked: f64 = mine.iter().map(|&k| ask[k]).sum();
        if asked <= room {
            mine.iter().for_each(|&k| grant[k] += ask[k]);
            room - asked
        } else {
            let scaled: f64 = mine.iter().map(|&k| ask[k] * weight[k]).sum();
            mine.iter().for_each(|&k| grant[k] += (room * ask[k] * weight[k] / scaled.max(TINY)).min(ask[k]));
            0.0
        }
    };
    for b in 0..nb {
        let mine: Vec<usize> = (0..nc).filter(|&k| st.finance.companies[k].bank == b).collect();
        let loans = fin::bank_loans(&st.finance, b);
        let mut room = room[b];
        let mut hard = hard_room[b];
        // Corrective action: new term credit is held below what is being repaid.
        if cfg.resolution.on && st.finance.banks[b].equity < cfg.resolution.car_warn * loans {
            room = room.min(cfg.resolution.pca_term_growth * m.repaid[b]);
            hard = room;
            weak[b] = true;
        }
        if fp.credit_cap_net_of_amort {
            // Replacement first, within the capital and liquidity room; expansion within the growth room left.
            let hard_left = share(&mut grant, &mine, &rep_part, hard);
            let used = hard - hard_left;
            let exp: Vec<f64> = (0..nc).map(|k| (request[k] - rep_part[k]).max(0.0)).collect();
            let room_left = share(&mut grant, &mine, &exp, (room - used).max(0.0).min(hard_left));
            left[b] = room_left.min(hard_left);
        } else {
            left[b] = share(&mut grant, &mine, &request, room);
        }
    }
    // Syndication (D-108): what a company's own bank could not lend is offered to the other solvent banks with room
    // left, pro rata to that room. Their parts are held as shares of the company's term loan.
    let mut synd_draw: Vec<Vec<f64>> = vec![Vec::new(); nc];
    if fp.syndicate_on {
        let able: Vec<bool> =
            (0..nb).map(|b| !weak[b] && !st.finance.banks[b].merged && st.finance.banks[b].equity > 0.0).collect();
        for k in 0..nc {
            let short = request[k] - grant[k];
            let own = st.finance.companies[k].bank;
            if short <= 1e-9 {
                continue;
            }
            let pool: f64 = (0..nb).filter(|&b| b != own && able[b]).map(|b| left[b]).sum();
            if pool <= 1e-9 {
                continue;
            }
            let take = short.min(pool);
            let mut parts = vec![0.0; nb];
            for b in (0..nb).filter(|&b| b != own && able[b]) {
                parts[b] = take * left[b] / pool;
                left[b] -= parts[b];
            }
            grant[k] += take;
            synd_draw[k] = parts;
        }
    }
    // Milestone 8 (`credit.dfi_lakh_pa`): development-bank refinance lends what the banks could not, to the small-firm
    // pools and state companies the lenders' tests approved, pro rata to their shortfall; the lending bank is
    // refinanced by the RBK for the part drawn.
    let mut dfi_part = vec![0.0; nc];
    if st.finance.dfi_avail > 1e-9 {
        let short: Vec<f64> = (0..nc)
            .map(|k| {
                let c = &st.finance.companies[k];
                if (c.kind == 3 || c.kind == 0 || c.kind == 4) && !weak[c.bank] { (request[k] - grant[k]).max(0.0) } else { 0.0 }
            })
            .collect();
        // D46 (D-231): with the development bank's export test, projects pulled by export go first (`export.dfi_first`): each company's
        // export part of its request is refinanced before the rest of the shortfall.
        let mut avail = st.finance.dfi_avail.min(dfi_reserved);
        let mut short = short;
        if xon && levers[cfg.core.xi_dfi_first] > 0.5 && levers[cfg.core.dfi_test] >= 0.5 {
            let first: Vec<f64> = (0..nc)
                .map(|k| {
                    let xv: f64 = wishes.iter().filter(|w| w.company == k).map(|w| w.export * price).sum();
                    short[k].min(xv)
                })
                .collect();
            let tf: f64 = first.iter().sum();
            if tf > 1e-9 {
                let scale = (avail / tf).min(1.0);
                for k in 0..nc {
                    dfi_part[k] = first[k] * scale;
                    grant[k] += dfi_part[k];
                    short[k] -= first[k];
                }
                avail -= tf * scale;
            }
        }
        let total: f64 = short.iter().sum();
        if total > 1e-9 {
            let scale = (avail / total).min(1.0);
            for k in 0..nc {
                dfi_part[k] += short[k] * scale;
                grant[k] += short[k] * scale;
            }
        }
    }
    if st.finance.dfi_outstanding.len() < nb {
        st.finance.dfi_outstanding.resize(nb, 0.0);
    }
    // D-243 (`credit.chitty_on`): the chitty channel lends the informal sector's idle deposits to small-firm pools the banks left short,
    // the pool issuing an `InfClaim` the informal sector holds.
    let mut own = own;
    if levers[cfg.core.chitty_on] > 0.5 {
        let mut avail = levers[cfg.core.chitty_draw].clamp(0.0, 1.0) * st.ledger.get(Inf, Dep).max(0.0);
        if st.chitty.len() < nc {
            st.chitty.resize(nc, 0.0);
        }
        for k in 0..nc {
            let c = &st.finance.companies[k];
            let short = request[k] - grant[k];
            if c.kind != 3 || short <= 1e-9 || avail <= 1e-9 {
                continue;
            }
            let cap = levers[cfg.core.chitty_lev].max(0.0) * firms::capital_value(cfg, c) * price - st.chitty[k];
            let x = short.min(cap.max(0.0)).min(avail);
            if x > 1e-9 {
                st.ledger.issue(Inf, Firm, InfClaim, x);
                st.ledger.transfer(Inf, Firm, Dep, x);
                st.finance.companies[k].deposits += x;
                st.chitty[k] += x;
                own[k] += x;
                avail -= x;
                m.chitty_lent += x;
            }
        }
    }
    for k in 0..nc {
        // A Treasury grant is spent on the company's main project on top of what it wanted.
        let total = wanted[k] + inject[k];
        if total <= TINY {
            continue;
        }
        let funds = own[k] + grant[k] + inject[k];
        let funded = (funds / total).min(1.0);
        let mut plan: Vec<(usize, f64, f64)> = wishes
            .iter()
            .filter(|w| w.company == k)
            .map(|w| (w.recipe, (w.replacement + w.expansion) * price, w.export * price))
            .collect();
        if inject[k] > 0.0 {
            // A grant goes to the first recipe the company lists as expandable.
            if let Some(i) = st.finance.companies[k].can_expand.first().copied() {
                plan.push((i, inject[k], 0.0));
            }
        }
        if funded > 0.05 {
            for &(_, r) in pioneers.iter().filter(|p| p.0 == k) {
                st.xinv.last_pioneer[r] = st.month_idx as i32;
                st.xinv.pioneers_now += 1.0;
            }
        }
        let spend: Vec<(usize, f64, f64)> = plan
            .into_iter()
            .map(|(i, x, xe)| {
                let ls = firms::licence_scale(cfg.recipes[i].fx_capex_share, licence);
                (i, x * funded * ls, xe * funded * ls)
            })
            .collect();
        let bill: f64 = spend.iter().map(|x| x.1).sum();
        let draw = grant[k].min((bill - own[k].max(inject[k])).max(0.0));
        // The syndicated parts are drawn in proportion to the whole grant.
        let synd: f64 = synd_draw[k].iter().sum();
        let before = st.finance.companies[k].term_loan;
        draw_term(cfg, st, m, k, draw, gains[k].0, gains[k].1, bank_new_term);
        let refi = if grant[k] > TINY { dfi_part[k] * draw / grant[k] } else { 0.0 };
        if refi > 1e-12 {
            let b = st.finance.companies[k].bank;
            st.ledger.issue(Rbk, Bank, TermLoan, refi);
            st.ledger.issue(Bank, Rbk, Res, refi);
            st.finance.dfi_avail -= refi;
            st.finance.dfi_outstanding[b] += refi;
            m.dfi_disbursed += refi;
        }
        if synd > 1e-12 && draw > 1e-12 {
            let scale = draw / grant[k].max(TINY);
            let after = st.finance.companies[k].term_loan;
            let c = &mut st.finance.companies[k];
            if c.synd.len() < nb {
                c.synd.resize(nb, 0.0);
            }
            for b in 0..nb {
                let x = synd_draw[k][b] * scale;
                c.synd[b] = (c.synd[b] * before + x) / after.max(TINY);
                bank_new_term[b] += x;
                bank_new_term[c.bank] -= x;
            }
        }
        // A19 (D-230): DFI crowding-in. A project the development bank refinances brings private co-finance of (`credit.dfi.crowd_in` - 1)
        // times the refinance onto the company's largest project, out of its own deposits (half of them at most).
        let crowd = if refi > 1e-12 && levers[cfg.core.dfi_crowd] > 1.0 {
            let want = (levers[cfg.core.dfi_crowd] - 1.0) * refi;
            let best = spend.iter().max_by(|a, b| a.1.total_cmp(&b.1)).map(|x| x.0);
            best.map(|i| (i, want.min(0.5 * st.finance.companies[k].deposits.max(0.0))))
        } else {
            None
        };
        for (i, x, xe) in spend {
            if x > 0.0 {
                build_at(cfg, st, m, k, i, x, cfg.recipes[i].build_months, None, if xe > 0.0 { (xe / x).min(1.0) } else { 0.0 });
                st.xinv.pull_capex_now += xe;
            }
        }
        if let Some((i, x)) = crowd {
            if x > 1e-9 {
                build(cfg, st, m, k, i, x, cfg.recipes[i].build_months);
            }
        }
    }
}

/// Milestone 8 (`soe.auto_infra_on`): six-month means of utilisation and market fill of every recipe (the port's
/// fill is the lower of its good's and the share of maritime trade shipped).
pub(crate) fn track_infra(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64]) {
    if levers[cfg.core.infra_on] <= 0.5 || cfg.auto_infra.is_empty() {
        return;
    }
    let nr = cfg.recipes.len();
    let fill = |st: &EconState, r: usize| {
        let g = cfg.recipes[r].output;
        let f = 1.0 - st.good_unmet.get(g).copied().unwrap_or(0.0);
        if g == cfg.world.port_good { f.min(st.world.port_other_last) } else { f }
    };
    if st.finance.infra_util_ema.len() != nr {
        st.finance.infra_util_ema = st.rec_util.clone();
        st.finance.infra_fill_ema = (0..nr).map(|r| fill(st, r)).collect();
        return;
    }
    // A six-month mean: the EMA weight of a six-month window.
    let a = 2.0 / 7.0;
    for r in 0..nr {
        let f = fill(st, r);
        st.finance.infra_util_ema[r] += a * (st.rec_util[r] - st.finance.infra_util_ema[r]);
        st.finance.infra_fill_ema[r] += a * (f - st.finance.infra_fill_ema[r]);
    }
}

/// Pre-9A (D-143, `fdi.util_route_thresh`): six-month mean utilisation of each FDI recipe. A recipe with no working
/// plant reads 1 (nothing to saturate yet), so a new line's mean starts full and settles to its real use.
pub(crate) fn track_fdi_util(cfg: &CompiledConfig, st: &mut EconState) {
    if cfg.fdi.util_route_thresh <= 0.0 {
        return;
    }
    let nr = cfg.recipes.len();
    let u = |st: &EconState, r: usize| if st.rec_capacity[r] > TINY { st.rec_util[r] } else { 1.0 };
    if st.finance.fdi_util_ema.len() != nr {
        st.finance.fdi_util_ema = (0..nr).map(|r| u(st, r)).collect();
        return;
    }
    let a = 2.0 / 7.0;
    for r in 0..nr {
        let x = u(st, r);
        st.finance.fdi_util_ema[r] += a * (x - st.finance.fdi_util_ema[r]);
    }
}

/// Milestone 8 (`soe.auto_infra_on`): each review (`firms.auto_infra_review_months`) the state operator of a tagged
/// infrastructure recipe running hot (mean utilisation over `soe.auto_infra_util_thresh`) or short (mean fill under
/// `soe.auto_infra_fill_thresh`) orders the plant that brings utilisation back to the threshold at full fill, with
/// `firms.trend_growth_annual` over its build time, net of the plant already in its pipeline and under construction.
/// Its own free funds pay first; the Treasury grants the rest, all within `soe.auto_infra_cap_gdp` of a year's GDP
/// (pro rata over the review). Returns the projects queued.
pub(crate) fn auto_infra(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64], m: &mut Month) {
    let l = &cfg.core;
    let every = cfg.firms.auto_infra_review_months.max(1);
    if levers[l.infra_on] <= 0.5 || st.month_idx % every != 0 || st.finance.infra_util_ema.len() != cfg.recipes.len() {
        return;
    }
    let (u_thr, f_thr) = (levers[l.infra_util].clamp(0.05, 1.0), levers[l.infra_fill].clamp(0.0, 1.0));
    let mut budget = levers[l.infra_cap].max(0.0) * st.fiscal.nominal_gdp.max(0.0) * every as f64;
    let (_, term_rate) = fin::lending_rates(cfg, levers, 0.0);
    for &r in &cfg.auto_infra {
        let (u, f) = (st.finance.infra_util_ema[r], st.finance.infra_fill_ema[r].max(0.05));
        if !(u > u_thr || f < f_thr) || budget <= TINY {
            continue;
        }
        // The state's operator: the company with the largest state share that runs or may expand the recipe.
        let Some(k) = st
            .finance
            .companies
            .iter()
            .enumerate()
            .filter(|(_, c)| c.facilities.iter().any(|x| x.recipe == r) || c.can_expand.contains(&r))
            .max_by(|a, b| a.1.ownership[0].total_cmp(&b.1.ownership[0]))
            .map(|x| x.0)
        else {
            continue;
        };
        let rec = &cfg.recipes[r];
        let k_now = st.rec_capacity[r];
        let growth = (1.0 + cfg.firms.trend_growth_annual.max(0.0)).powf(rec.build_months as f64 / 12.0);
        let needed = k_now * (u * growth / (f * u_thr) - 1.0);
        let per_unit = firms::capital_per_unit(cfg, r);
        let piped: f64 = st.finance.companies.iter().flat_map(|c| &c.facilities).filter(|x| x.recipe == r).map(|x| x.wip.iter().sum::<f64>()).sum();
        let building: f64 = st
            .construction
            .projects
            .iter()
            .filter(|p| p.recipe == Some(r) && !p.mothballed)
            .map(|p| (p.value / p.cpi0.max(TINY) - p.real_spent).max(0.0) / per_unit.max(TINY))
            .sum();
        let queued: f64 = st.finance.pending.iter().filter(|p| p.recipe == r).map(|p| p.capex / st.cpi.max(TINY) / per_unit.max(TINY)).sum();
        let gap = needed - piped - building - queued;
        if std::env::var("KE_INFRA_DEBUG").is_ok() {
            eprintln!(
                "INFRA m{} {} u {u:.3} f {f:.3} K {k_now:.1} needed {needed:.1} piped {piped:.1} building {building:.1} queued {queued:.1} gap {gap:.1} budget {budget:.0}",
                st.month_idx, rec.id
            );
        }
        if gap <= 0.0 {
            continue;
        }
        let capex = (gap * per_unit * st.cpi.max(TINY)).min(budget);
        budget -= capex;
        let own = firms::own_funds(cfg, &st.finance.companies[k], term_rate);
        let grant = (capex - own).max(0.0);
        if grant > 0.0 {
            st.ledger.transfer(Institution::Gov, Institution::Firm, Instrument::Dep, grant);
            st.finance.companies[k].deposits += grant;
            m.gov_grants += grant;
        }
        st.finance.pending.push(PendingProject { company: k, recipe: r, capex, build_months: rec.build_months.max(1), taluk: None });
        m.auto_infra_starts += 1.0;
        m.auto_infra_capex += capex;
    }
}

/// Foreign direct investment: the site choice, the backlog, the money coming in and the plant it orders.
pub(crate) fn foreign_investment(
    cfg: &CompiledConfig,
    st: &mut EconState,
    levers: &[f64],
    m: &mut Month,
    infra: f64,
    lost_days: f64,
) {
    // Milestone 8.5 (D-138): the strike reputation moves whether or not investors are looking this month.
    if cfg.fdi.strike_rep_on {
        let f = &mut st.finance;
        // A29 (`fdi.strike_ref` > 0): a calibrated reference replaces the first month with any lost days.
        let given = levers[cfg.core.strike_ref];
        if given <= 0.0 && f.strike_ref <= 0.0 && lost_days > 0.0 {
            f.strike_ref = lost_days;
        }
        let reference = if given > 0.0 { given } else { f.strike_ref };
        let intensity = if reference > 0.0 { lost_days / reference } else { 1.0 };
        let p = &cfg.fdi;
        f.strike_rep = firms::strike_rep_step(f.strike_rep, intensity, 1.0, p.strike_rep_up, p.strike_rep_dn, p.strike_rep_band);
        m.strike_intensity = intensity;
    }
    if levers[cfg.core.fdi_on] < 0.5 {
        return;
    }
    let world_level = (1.0 + cfg.world.fx.world_inflation_annual).powf(st.month_idx as f64 / 12.0);
    let unit_cost = st.wage_index / (st.world.fx_rate * world_level).max(TINY);
    let share = firms::fdi_share(cfg, levers, unit_cost, st.world.fx_rate, st.cpi, infra, st.finance.strike_rep);
    // Milestone 7 (D-109): the regional pool grows (`fdi.pool_growth_annual`).
    let l = &cfg.core;
    let pool = if levers[l.pool_ramp] > 0.5 {
        // D-220: the historical Asian offshoring ramp, in steps, growing after 1976.
        let (y, base) = if st.year < 1967 { (0.0, levers[l.pool_p1]) } else if st.year < 1972 { (0.0, levers[l.pool_p2]) } else { ((st.year as f64 - 1976.0 + (st.month as f64 - 1.0) / 12.0).max(0.0), levers[l.pool_p3]) };
        base * (1.0 + cfg.fdi.pool_growth_annual).powf(y)
    } else {
        cfg.fdi.global_pool * (1.0 + cfg.fdi.pool_growth_annual).powf(st.month_idx as f64 / 12.0)
    };
    m.fdi_commit = share * pool;
    st.finance.fdi_backlog += m.fdi_commit;
    let paid = st.finance.fdi_backlog * cfg.fdi.disburse_rate;
    st.finance.fdi_backlog -= paid;
    m.fdi_disbursed = paid;
    let Some(k) = st.finance.companies.iter().position(|c| c.id == cfg.fdi.company) else { return };
    external_flow(st, Firm, paid);
    st.finance.companies[k].deposits += paid;
    let licence = st.world.licence[2].min(levers[cfg.core.capital_cap]);
    // D46 (D-231): foreign investment builds the export lines first. With a free-trade zone open (`fdi.ftz` above 0) a line with no plant that
    // pays abroad gets its pioneer plant from this month's money; then `export.fdi_share` of the money goes to the open lines whose access
    // ceiling is above their plant, by the size of the gap; the rest follows the pool's usual recipe choice.
    let mut paid_left = paid;
    if world::xinv_on(cfg, st, levers) && st.xinv.cand.len() == cfg.recipes.len() {
        let nr = cfg.recipes.len();
        let price = st.cpi.max(TINY);
        if levers[cfg.core.fdi_ftz] > 0.0 {
            for r in 0..nr {
                if !(st.xinv.cand[r] && st.xinv.pioneer[r]) || st.xinv.last_pioneer[r] == st.month_idx as i32 {
                    continue;
                }
                let capex = crate::xinv::pioneer_units(cfg, levers, r) * firms::capital_per_unit(cfg, r) * price;
                // The month's money is a flow: the pioneer plant takes what the foreign pool can pay, up to its size, and the line's gap rule
                // (and the small-base floor) grow it from there.
                if paid_left > 1e-9 {
                    let spend = capex.min(paid_left);
                    let x = spend * firms::licence_scale(cfg.recipes[r].fx_capex_share, licence);
                    build_at(cfg, st, m, k, r, x, cfg.recipes[r].build_months, None, 1.0);
                    paid_left -= spend;
                    st.xinv.last_pioneer[r] = st.month_idx as i32;
                    st.xinv.pioneers_now += 1.0;
                    st.xinv.pull_capex_now += x;
                    st.xinv.fdi_fail[r] = 0;
                } else {
                    st.xinv.fdi_fail[r] += 1;
                }
            }
        }
        let share = levers[cfg.core.xi_fdi].clamp(0.0, 1.0);
        if share > 0.0 {
            let lines: Vec<(usize, f64)> = (0..nr)
                .filter(|&r| st.xinv.cand[r] && st.xinv.pull[r] > 0.0 && st.xinv.gap[r] > 0.0)
                .map(|r| (r, st.xinv.gap[r] * firms::capital_per_unit(cfg, r) * price))
                .collect();
            let wsum: f64 = lines.iter().map(|x| x.1).sum();
            if wsum > TINY {
                let budget = (paid * share).min(paid_left);
                for (r, w) in lines {
                    let x = (budget * w / wsum).min(w).min(paid_left);
                    if x > 1e-9 {
                        let y = x * firms::licence_scale(cfg.recipes[r].fx_capex_share, licence);
                        build_at(cfg, st, m, k, r, y, cfg.recipes[r].build_months, None, 1.0);
                        paid_left -= x;
                        st.xinv.pull_capex_now += y;
                    }
                }
            }
        }
    }
    let paid = paid_left;
    // Milestone 7 (D-109): with a development path opened, `fdi.unlocked_route_share` of the money goes to its
    // unlocked recipes (export lines), the rest to the other FDI recipes as before; each part split evenly.
    let unlocked: Vec<usize> = cfg.fdi_recipes.iter().copied().filter(|r| st.unlocked.contains(r)).collect();
    let others: Vec<usize> = cfg.fdi_recipes.iter().copied().filter(|r| !st.unlocked.contains(r)).collect();
    let route = if unlocked.is_empty() { 0.0 } else { cfg.fdi.unlocked_route_share.clamp(0.0, 1.0) };
    let route = if others.is_empty() && !unlocked.is_empty() { 1.0 } else { route };
    let mut plan: Vec<(usize, f64)> = Vec::new();
    // Pre-9A (D-143): an opened line running under `fdi.util_route_thresh` over six months takes FDI in proportion to
    // `(u / thresh)^2`; what it leaves goes to the other FDI recipes.
    let thr = cfg.fdi.util_route_thresh;
    let weight = |i: usize| {
        if thr > 0.0 && st.finance.fdi_util_ema.len() == cfg.recipes.len() {
            (st.finance.fdi_util_ema[i] / thr).clamp(0.0, 1.0).powi(2)
        } else {
            1.0
        }
    };
    if route > 0.0 && thr > 0.0 {
        let w: Vec<f64> = unlocked.iter().map(|&i| weight(i)).collect();
        let n = unlocked.len() as f64;
        let to_lines = paid * route * w.iter().sum::<f64>() / n;
        plan.extend(unlocked.iter().zip(&w).map(|(&i, wi)| (i, paid * route * wi / n)));
        if !others.is_empty() {
            plan.extend(others.iter().map(|&i| (i, (paid - to_lines) / others.len() as f64)));
        }
    } else if route > 0.0 {
        plan.extend(unlocked.iter().map(|&i| (i, paid * route / unlocked.len() as f64)));
        plan.extend(others.iter().map(|&i| (i, paid * (1.0 - route) / others.len().max(1) as f64)));
    } else {
        let each = paid / cfg.fdi_recipes.len().max(1) as f64;
        plan.extend(cfg.fdi_recipes.iter().map(|&i| (i, each)));
    }
    for (i, money) in plan {
        let x = money * firms::licence_scale(cfg.recipes[i].fx_capex_share, licence);
        if x > 0.0 {
            build(cfg, st, m, k, i, x, cfg.recipes[i].build_months);
        }
    }
}

/// Covers any company the month left overdrawn with working capital, whatever its bank's room, up to
/// `underwriting.max_wc_months` of its running cost (Milestone 8.5, D-136): the overdraft beyond the cap stays, and
/// the next month's debt service, which finds no cash, falls into arrears.
pub(crate) fn bridge(cfg: &CompiledConfig, st: &mut EconState, bank_new_wc: &mut [f64]) {
    for k in 0..st.finance.companies.len() {
        let short = (-st.finance.companies[k].deposits).min(wc_allowance(cfg, &st.finance.companies[k]));
        if short > 0.0 {
            lend(st, k, short, false);
            bank_new_wc[st.finance.companies[k].bank] += short;
        }
    }
}

/// Milestone 8.5 (D-136): new working capital a company may still draw under `underwriting.max_wc_months` (no limit
/// at 0). The cap binds private and foreign companies; the pools and state companies, which are only ever
/// restructured (D-120), keep the bridge.
pub(crate) fn wc_allowance(cfg: &CompiledConfig, c: &CompanyState) -> f64 {
    let months = cfg.underwriting.max_wc_months;
    if months <= 0.0 || c.kind == 0 || c.kind == 3 {
        f64::INFINITY
    } else {
        (months * c.running_cost.max(0.0) - c.wc_loan).max(0.0)
    }
}

/// Milestone 8.5 (D-135): this month's head-office purchases: the good, the units asked for, and each company's
/// weight in the bill (its client plant's sales last month). The ask is `firms.hq_overhead_share` of those sales at
/// the good's price, held to what home plant made of the good last month (nothing before there is any).
pub(crate) fn hq_overhead(cfg: &CompiledConfig, st: &EconState) -> Option<(usize, f64, Vec<f64>)> {
    let g = cfg.hq_good?;
    let f = &cfg.firms;
    let home: f64 = (0..cfg.recipes.len()).filter(|&r| cfg.recipes[r].output == g).map(|r| st.rec_output[r]).sum();
    if home <= TINY {
        return None;
    }
    let weights: Vec<f64> = st
        .finance
        .companies
        .iter()
        .map(|c| {
            if c.kind == 3 {
                return 0.0;
            }
            c.facilities
                .iter()
                .filter(|x| {
                    let out = cfg.recipes[x.recipe].output;
                    out != g && f.hq_client_sectors.contains(&cfg.sectors[cfg.goods[out].sector.ix()].legacy)
                })
                .map(|x| x.revenue.max(0.0))
                .sum()
        })
        .collect();
    let units = (f.hq_overhead_share * weights.iter().sum::<f64>() / st.good_price[g].max(TINY)).min(home);
    (units > TINY).then_some((g, units, weights))
}

/// Milestone 8.5 (D-135): the clients pay `value` for their head-office services by their weights, and the pool's
/// merchant line, which absorbed the office's sale, is made whole. Firm to firm, so the ledger does not move.
/// Returns the value and its real units at base prices.
pub(crate) fn charge_hq(cfg: &CompiledConfig, st: &mut EconState, value: f64, weights: &[f64]) -> (f64, f64) {
    let total: f64 = weights.iter().sum();
    let Some(g) = cfg.hq_good else { return (0.0, 0.0) };
    if value <= TINY || total <= TINY {
        return (0.0, 0.0);
    }
    let pool = firms::pool_index(cfg, &st.finance.companies);
    for (k, w) in weights.iter().enumerate() {
        let x = value * w / total;
        let c = &mut st.finance.companies[k];
        c.deposits -= x;
        c.op_cash -= x;
        c.ebitda -= x;
        c.running_cost += x;
    }
    let p = &mut st.finance.companies[pool];
    p.deposits += value;
    p.op_cash += value;
    p.merchant_cash += value;
    (value, value / st.good_price[g].max(TINY) * cfg.goods[g].base_price)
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
    let recapitalised: Vec<(f64, bool)> = m.banks.iter().map(|b| (b.recapitalised, b.merged)).collect();
    m.banks = st
        .finance
        .banks
        .iter()
        .enumerate()
        .map(|(b, bank)| {
            let loans = fin::bank_loans(&st.finance, b);
            let npl = fin::npl_ratio(&st.finance, b);
            let (wc_rate, term_rate) = fin::lending_rates(cfg, levers, npl);
            let car = if loans > TINY { bank.equity / loans } else { 1.0 };
            let (recap, merged) = recapitalised.get(b).copied().unwrap_or((0.0, false));
            BankOut {
                id: bank.id.clone(),
                equity: bank.equity,
                deposits: bank.deposit_share * total,
                loans,
                npl_ratio: npl,
                car,
                credit_room: room[b],
                wc_rate,
                term_rate,
                new_wc: new_wc[b],
                new_term: new_term[b],
                corrective_action: cfg.resolution.on && !bank.merged && car < cfg.resolution.car_warn,
                recapitalised: recap,
                merged: merged || bank.merged,
            }
        })
        .collect();
    for (k, c) in st.finance.companies.iter().enumerate() {
        // A company created this month (A1b, the Food Security Corporation) reports from next month.
        let Some(out) = m.companies.get_mut(k) else { continue };
        let working: f64 = c.facilities.iter().filter(|f| !f.mothballed).map(|f| f.capacity).sum();
        out.deposits = c.deposits;
        out.wc_loan = c.wc_loan;
        out.term_loan = c.term_loan;
        out.capacity = working;
        out.mothballed_capacity = c.facilities.iter().filter(|f| f.mothballed).map(|f| f.capacity).sum();
        out.condition = c.facilities.iter().filter(|f| !f.mothballed).map(|f| f.capacity * f.condition).sum::<f64>()
            / working.max(TINY);
        out.wip = firms::pipeline_units(c);
        out.output_value = revenue[k];
        out.op_cash = c.op_cash;
        out.ebitda = c.ebitda;
        out.merchant_cash = c.merchant_cash;
        out.maintenance = c.facilities.iter().map(|f| f.maintenance).sum();
        out.ebitda_ema = c.ebitda_ema;
        out.arrears_months = c.arrears_months;
        out.state_share = c.ownership[0];
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_auction_loan_is_underwritten() {
        let dir = std::path::PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config");
        let e = crate::Engine::from_config_dir(&dir, None, 1).unwrap();
        let (cfg, levers) = (e.config(), e.levers.clone());
        let mut st = e.state().clone();
        let r = 0;
        st.good_price[cfg.recipes[r].output] = 2.0 * st.rec_unit_cost[r].max(0.5);
        let b = 0;
        // A buyer that earns well can borrow a small sum; nobody can borrow without limit against a small plant.
        st.finance.companies[b].ebitda_ema = 100.0;
        assert!(auction_loan_covered(cfg, &st, &levers, b, 1.0, 1.0, r));
        assert!(!auction_loan_covered(cfg, &st, &levers, b, 1e9, 1.0, r));
        // A loss-making buyer cannot borrow at all, however good the plant's margin is at a tiny size.
        st.finance.companies[b].ebitda_ema = -100.0;
        assert!(!auction_loan_covered(cfg, &st, &levers, b, 1.0, 1e-3, r));
    }
}

/// A1 (D-303, `prod.keff_primary`): the utilisation the investment plan reads. A supply-led (primary) line is read against its capital
/// in use, capacity x max(1, supply factor), capped at the lever, so a good season or a high price is not read as a plant short of
/// capital. The labour plan keeps the plain utilisation (its crews work the output).
fn keff_util(cfg: &CompiledConfig, st: &EconState, levers: &[f64]) -> Vec<f64> {
    let keff = levers[cfg.b64[econ_config::bl::KEFF_PRIMARY]];
    if keff <= 0.0 {
        return st.finance.util_ema.clone();
    }
    st.finance
        .util_ema
        .iter()
        .enumerate()
        .map(|(i, &u)| {
            if cfg.recipes[i].mode == econ_config::Mode::SupplyLed {
                (u / st.rec_supply_factor[i].max(1.0)).min(keff)
            } else {
                u
            }
        })
        .collect()
}
