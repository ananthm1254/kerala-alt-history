//! Banks (rates, capital and liquidity ceilings), public-debt funding limits and the household asset portfolio.
use econ_config::CompiledConfig;
use econ_types::*;

const TINY: f64 = 1e-12;
use Institution::*;
use Instrument::*;

#[derive(Copy, Clone, Debug, Default)]
pub struct Rates {
    pub bank: f64,
    pub deposit: f64,
    pub bond: f64,
    pub small_savings: f64,
    pub chitty: f64,
}

pub fn rates(cfg: &CompiledConfig, levers: &[f64]) -> Rates {
    let f = &cfg.finance;
    let bank = levers[cfg.core.bank_rate].max(0.0);
    let deposit = (bank - f.spread_dep).max(0.01);
    Rates {
        bank,
        deposit,
        bond: (bank + f.spread_bond).max(0.0),
        small_savings: deposit + f.small_savings_premium,
        chitty: deposit + f.chitty_premium,
    }
}

/// (working-capital rate, term rate) of a bank, under any lending-rate ceiling.
pub fn lending_rates(cfg: &CompiledConfig, levers: &[f64], npl: f64) -> (f64, f64) {
    let f = &cfg.finance;
    let wc = levers[cfg.core.bank_rate] + f.spread_wc + f.spread_npl * npl;
    let term = wc + f.spread_term;
    let cap = levers[cfg.core.rate_cap];
    if cap > 0.0 {
        (wc.min(cap), term.min(cap))
    } else {
        (wc, term)
    }
}

pub fn bank_loans(fin: &FinanceState, bank: usize) -> f64 {
    fin.companies
        .iter()
        .map(|c| {
            if c.synd.is_empty() {
                if c.bank == bank {
                    c.wc_loan + c.term_loan
                } else {
                    0.0
                }
            } else {
                c.loans_held_by(bank)
            }
        })
        .sum()
}

pub fn npl_ratio(fin: &FinanceState, bank: usize) -> f64 {
    let bad = fin.banks[bank].bad_loans;
    (bad / (bank_loans(fin, bank) + bad).max(TINY)).clamp(0.0, 1.0)
}

/// Commercial banks' deposit liabilities (their own holdings netted out).
pub fn deposits(ledger: &LedgerMatrix) -> f64 {
    [Hh, Firm, Gov, Inf].iter().map(|&i| ledger.get(i, Dep)).sum()
}

/// New lending room of each bank: the lower of the capital-adequacy and the liquidity ceiling, less loans out.
pub fn credit_room(cfg: &CompiledConfig, ledger: &LedgerMatrix, fin: &FinanceState, levers: &[f64]) -> Vec<f64> {
    credit_room_with(cfg, ledger, fin, levers, None, false)
}

/// `credit_room` with the Milestone 7 options (D-108): `repaid` adds each bank's term repayments of the month back to
/// the growth ceiling (`finance.credit_cap_net_of_amort`), and `uncapped` drops the growth ceiling altogether (the
/// room replacement credit may use).
pub fn credit_room_with(
    cfg: &CompiledConfig,
    ledger: &LedgerMatrix,
    fin: &FinanceState,
    levers: &[f64],
    repaid: Option<&[f64]>,
    uncapped: bool,
) -> Vec<f64> {
    credit_room_book(cfg, ledger, fin, levers, repaid, uncapped, None)
}

/// Each bank's loan book under the ceilings (loans less what the development bank refinanced), for `credit_room_book`.
pub fn bank_book(fin: &FinanceState) -> Vec<f64> {
    (0..fin.banks.len())
        .map(|b| (bank_loans(fin, b) - fin.dfi_outstanding.get(b).copied().unwrap_or(0.0).max(0.0)).max(0.0))
        .collect()
}

/// A5 (`credit.cap_strict`): the book the growth ceiling counts: gross of refinance under `credit.cap_dfi_in`, else `bank_book`.
pub fn bank_book_strict(cfg: &CompiledConfig, fin: &FinanceState, levers: &[f64]) -> Vec<f64> {
    if levers[cfg.b64[econ_config::bl::CREDIT_CAP_DFI_IN]] > 0.5 {
        (0..fin.banks.len()).map(|b| bank_loans(fin, b).max(0.0)).collect()
    } else {
        bank_book(fin)
    }
}

/// `credit_room_with`, with the growth ceiling counted from `book0`, each bank's book at the start of the month (A14,
/// `credit.cap_all`): every route of the month shares one month's growth instead of each taking a month's growth on the book
/// as the routes before it left it.
pub fn credit_room_book(
    cfg: &CompiledConfig,
    ledger: &LedgerMatrix,
    fin: &FinanceState,
    levers: &[f64],
    repaid: Option<&[f64]>,
    uncapped: bool,
    book0: Option<&[f64]>,
) -> Vec<f64> {
    let f = &cfg.finance;
    let (crr, slr) = (levers[cfg.core.crr].clamp(0.0, 1.0), levers[cfg.core.slr].clamp(0.0, 1.0));
    let total_dep = deposits(ledger);
    let bonds = ledger.get(Bank, GovBond);
    (0..fin.banks.len())
        .map(|b| {
            let bank = &fin.banks[b];
            // Milestone 8: loans refinanced by the development bank sit outside the capital and liquidity ceilings.
            let refinanced = fin.dfi_outstanding.get(b).copied().unwrap_or(0.0).max(0.0);
            let loans = (bank_loans(fin, b) - refinanced).max(0.0);
            let npl = npl_ratio(fin, b);
            let car_cap = bank.equity.max(0.0) / f.car * (1.0 - f.phi_npl * npl).max(0.0);
            let dep = bank.deposit_share * total_dep;
            // A8 (D-290, `credit.dfi.slr_slice`): development-bank paper the bank holds (its refinance) counts toward the statutory liquidity ratio,
            // up to this share of its deposits.
            let slice = levers[cfg.b64[econ_config::bl::DFI_SLR_SLICE]].clamp(0.0, 0.5);
            let slr = if slice > 0.0 { (slr - (refinanced / dep.max(TINY)).min(slice)).max(0.0) } else { slr };
            let excess_bonds = (bank.deposit_share * bonds - slr * dep).max(0.0)
                * (1.0 - f.bond_liquidity_share.clamp(0.0, 1.0));
            let refinance = bank.deposit_share * f.dfi_lakh_pa / 12.0;
            let liq_cap = (1.0 - crr - slr).max(0.0) * dep + refinance + bank.equity - excess_bonds;
            let room = (car_cap.min(liq_cap) - loans).max(0.0);
            // A5 (`credit.cap_dfi_in` under `credit.cap_strict`): the growth term compares the gross book with the gross start book.
            let gross_ok = levers[cfg.b64[econ_config::bl::CREDIT_CAP_STRICT]] > 0.5;
            let gross = gross_ok && levers[cfg.b64[econ_config::bl::CREDIT_CAP_DFI_IN]] > 0.5 && book0.is_some_and(|v| !v.is_empty());
            let loans = if gross { loans + refinanced } else { loans };
            let cap_g = if levers[cfg.core.credit_maxg] >= 0.0 { Some(levers[cfg.core.credit_maxg]) } else { f.max_credit_growth_annual };
        match cap_g {
                Some(_) if uncapped => room,
                Some(g) => {
                    let monthly = (1.0 + g.max(0.0)).powf(1.0 / 12.0) - 1.0;
                    // A5 (`credit.cap_strict`): counted from the start book, the month's repayments are already in `b0 - loans`; adding
                    // them again as rollover lent them twice.
                    let rollover = if f.credit_cap_net_of_amort && !(gross_ok && book0.is_some_and(|v| !v.is_empty())) {
                        repaid.and_then(|r| r.get(b)).copied().unwrap_or(0.0)
                    } else {
                        0.0
                    };
                    match book0.and_then(|v| v.get(b)) {
                        Some(&b0) => room.min(((monthly * b0).max(f.credit_growth_floor * dep) + rollover + b0 - loans).max(0.0)),
                        None => room.min((monthly * loans).max(f.credit_growth_floor * dep) + rollover),
                    }
                }
                None => room,
            }
        })
        .collect()
}

/// How much more public debt the commercial banks will take: up to their opening share of deposits plus appetite,
/// and never less than the statutory ratio asks.
pub fn bond_room(cfg: &CompiledConfig, ledger: &LedgerMatrix, fin: &FinanceState, levers: &[f64]) -> f64 {
    let share = (fin.opening_bond_share + cfg.finance.bond_appetite).max(levers[cfg.core.slr]);
    (share * deposits(ledger) - ledger.get(Bank, GovBond)).max(0.0)
}

/// Funds a Treasury cash shortfall: the banks first, then the central bank. Returns what the latter bought.
/// (Households' small savings arrive earlier, through the portfolio.)
pub fn fund_deficit(cfg: &CompiledConfig, ledger: &mut LedgerMatrix, fin: &mut FinanceState, levers: &[f64]) -> f64 {
    fund_deficit_reserving(cfg, ledger, fin, levers, 0.0)
}

/// `fund_deficit` with `reserved` of the Government row's deposits held by a public body of its own (the Food Security
/// Corporation, D-215) that the Treasury may not spend.
pub fn fund_deficit_reserving(cfg: &CompiledConfig, ledger: &mut LedgerMatrix, fin: &mut FinanceState, levers: &[f64], reserved: f64) -> f64 {
    let need = -(ledger.get(Gov, Dep) - reserved);
    if need <= 0.0 {
        return 0.0;
    }
    let from_banks = need.min(bond_room(cfg, ledger, fin, levers));
    ledger.issue(Bank, Gov, GovBond, from_banks);
    ledger.issue(Gov, Bank, Dep, from_banks);
    let residual = need - from_banks;
    ledger.issue(Rbk, Gov, GovBond, residual);
    ledger.issue(Gov, Bank, Dep, residual);
    ledger.issue(Bank, Rbk, Res, residual);
    fin.borrowed += need;
    fin.monetised += residual;
    residual
}

/// Milestone 7 (D-106): RBK sterilisation. When the banks' reserves exceed `rbk.res_target_mult` times what the
/// cash reserve ratio asks of their deposits, the central bank sells `rbk.sterilise_share` of the excess to them as
/// bonds (its own holdings first; beyond them its position goes negative, i.e. stabilisation bills). An asset swap:
/// bank reserves down, bank bonds up, no net worth moves. Returns the amount absorbed.
pub fn sterilise(cfg: &CompiledConfig, ledger: &mut LedgerMatrix, levers: &[f64]) -> f64 {
    let share = levers[cfg.core.sterilise].clamp(0.0, 1.0);
    if share <= 0.0 {
        return 0.0;
    }
    let crr = levers[cfg.core.crr].clamp(0.0, 1.0);
    let target = levers[cfg.core.res_target].max(0.0) * crr * deposits(ledger);
    let excess = ledger.get(Bank, Res) - target;
    if !(excess > 0.0) {
        return 0.0;
    }
    let x = share * excess;
    ledger.transfer(Rbk, Bank, GovBond, x);
    ledger.issue(Bank, Rbk, Res, -x);
    x
}

/// Household holdings by asset, the first four from the ledger and gold at its current value.
pub fn holdings(ledger: &LedgerMatrix, gold_value: f64) -> [f64; N_ASSETS] {
    [ledger.get(Hh, Cur), ledger.get(Hh, Dep), ledger.get(Hh, SmallSav), ledger.get(Hh, InfClaim), gold_value]
}

fn utilities(cfg: &CompiledConfig, r: &Rates, pi: f64, trust: f64) -> [f64; N_ASSETS] {
    let p = &cfg.portfolio;
    let returns = [0.0, r.deposit, r.small_savings, r.chitty, 0.0];
    let mut u = [0.0; N_ASSETS];
    for a in 0..N_ASSETS {
        u[a] = p.return_beta[a] * (returns[a] - pi) + p.trust_beta[a] * (1.0 - trust);
    }
    u[4] += p.gold_inflation_beta * pi;
    u
}

pub const N_CLASSES: usize = 6;

fn normalised(mut s: [f64; N_ASSETS]) -> [f64; N_ASSETS] {
    let total: f64 = s.iter().sum();
    s.iter_mut().for_each(|x| *x /= total.max(TINY));
    s
}

/// Softmax constants of each household class. The class mixes are fitted so that, weighted by the classes' opening
/// wealth, they give exactly the cutover shares at the cutover's rates, no inflation and full trust. With
/// `portfolio.by_class` off every class holds the aggregate mix.
pub fn class_constants(cfg: &CompiledConfig, levers: &[f64], class_wealth: &[f64; N_CLASSES]) -> Vec<[f64; N_ASSETS]> {
    let p = &cfg.portfolio;
    let u = utilities(cfg, &rates(cfg, levers), 0.0, 1.0);
    let total: f64 = class_wealth.iter().sum();
    let base: Vec<[f64; N_ASSETS]> =
        (0..N_CLASSES).map(|k| if p.by_class { p.class_share0[k] } else { p.share0 }).collect();
    let mut tilt = [1.0; N_ASSETS];
    let fitted = |k: usize, tilt: &[f64; N_ASSETS]| {
        let mut s = base[k];
        s.iter_mut().zip(tilt).for_each(|(x, m)| *x *= m);
        normalised(s)
    };
    for _ in 0..200 {
        let mut mix = [0.0; N_ASSETS];
        for k in 0..N_CLASSES {
            let s = fitted(k, &tilt);
            (0..N_ASSETS).for_each(|a| mix[a] += class_wealth[k] / total.max(TINY) * s[a]);
        }
        (0..N_ASSETS).for_each(|a| tilt[a] *= p.share0[a] / mix[a].max(TINY));
    }
    (0..N_CLASSES)
        .map(|k| {
            let s = fitted(k, &tilt);
            let mut c = [0.0; N_ASSETS];
            (0..N_ASSETS).for_each(|a| c[a] = s[a].ln() - u[a]);
            c
        })
        .collect()
}

/// Target shares of each class, and of households together weighted by the classes' wealth.
pub fn target_shares(
    cfg: &CompiledConfig,
    fin: &FinanceState,
    r: &Rates,
    pi: f64,
    trust: f64,
    class_wealth: &[f64; N_CLASSES],
) -> ([f64; N_ASSETS], Vec<[f64; N_ASSETS]>) {
    let u = utilities(cfg, r, pi, trust);
    let rows: Vec<[f64; N_ASSETS]> = fin
        .class_const
        .iter()
        .map(|c| {
            let mut s = [0.0; N_ASSETS];
            (0..N_ASSETS).for_each(|a| s[a] = (c[a] + u[a]).exp());
            normalised(s)
        })
        .collect();
    let mut mix = [0.0; N_ASSETS];
    for (k, row) in rows.iter().enumerate() {
        (0..N_ASSETS).for_each(|a| mix[a] += class_wealth[k] * row[a]);
    }
    (normalised(mix), rows)
}

#[derive(Clone, Copy, Debug, Default)]
pub struct Rebalance {
    pub shares: [f64; N_ASSETS],
    /// Money spent on imported gold (negative: gold sold abroad).
    pub gold_import: f64,
}

/// Moves holdings part of the way to their targets with exact double-entry legs; deposits are the other side of
/// every move. Gold leaves the financial ledger as an import and is held as a quantity.
pub fn rebalance(
    cfg: &CompiledConfig,
    ledger: &mut LedgerMatrix,
    fin: &mut FinanceState,
    target: [f64; N_ASSETS],
    gold_price: f64,
    gold_licence: f64,
    // The most that may be spent on imported gold this month (the reserve headroom).
    gold_limit: f64,
) -> Rebalance {
    rebalance_at(cfg, ledger, fin, target, gold_price, gold_licence, gold_limit, cfg.portfolio.adj_speed)
}

/// `rebalance` at a given monthly adjustment speed (A8, `bank.port.lambda`).
#[allow(clippy::too_many_arguments)]
pub fn rebalance_at(
    cfg: &CompiledConfig,
    ledger: &mut LedgerMatrix,
    fin: &mut FinanceState,
    target: [f64; N_ASSETS],
    gold_price: f64,
    gold_licence: f64,
    gold_limit: f64,
    speed: f64,
) -> Rebalance {
    let _ = cfg;
    let now = holdings(ledger, fin.gold_qty * gold_price);
    let total: f64 = now.iter().sum();
    let mut change = [0.0; N_ASSETS];
    for a in [0, 2, 3, 4] {
        change[a] = speed * (target[a] * total - now[a]);
    }
    if change[4] > 0.0 {
        change[4] = (change[4] * gold_licence.clamp(0.0, 1.0)).min(gold_limit.max(0.0));
    }
    // Moves out of deposits cannot overdraw them.
    let out: f64 = change.iter().filter(|x| **x > 0.0).sum();
    let back: f64 = change.iter().filter(|x| **x < 0.0).sum();
    let have = (now[1] - back).max(0.0);
    if out > have {
        change.iter_mut().filter(|x| **x > 0.0).for_each(|x| *x *= have / out);
    }
    // Currency: a central-bank note against bank reserves.
    ledger.issue(Hh, Rbk, Cur, change[0]);
    ledger.issue(Hh, Bank, Dep, -change[0]);
    ledger.issue(Bank, Rbk, Res, -change[0]);
    // Small savings: lent to the Treasury.
    ledger.issue(Hh, Gov, SmallSav, change[2]);
    ledger.transfer(Hh, Gov, Dep, change[2]);
    // Chitty and informal claims: the pool keeps the money on deposit.
    ledger.issue(Hh, Inf, InfClaim, change[3]);
    ledger.transfer(Hh, Inf, Dep, change[3]);
    // Gold: an import paid through the reserves.
    let gold = change[4];
    ledger.issue(Rbk, Row, Fx, -gold);
    ledger.issue(Hh, Bank, Dep, -gold);
    ledger.issue(Bank, Rbk, Res, -gold);
    fin.gold_qty += gold / gold_price.max(TINY);
    let after = holdings(ledger, fin.gold_qty * gold_price);
    let sum: f64 = after.iter().sum();
    let mut shares = [0.0; N_ASSETS];
    for a in 0..N_ASSETS {
        shares[a] = after[a] / sum.max(TINY);
    }
    Rebalance { shares, gold_import: gold }
}
