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
    fin.companies.iter().filter(|c| c.bank == bank).map(|c| c.wc_loan + c.term_loan).sum()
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
    let f = &cfg.finance;
    let (crr, slr) = (levers[cfg.core.crr].clamp(0.0, 1.0), levers[cfg.core.slr].clamp(0.0, 1.0));
    let total_dep = deposits(ledger);
    let bonds = ledger.get(Bank, GovBond);
    (0..fin.banks.len())
        .map(|b| {
            let bank = &fin.banks[b];
            let loans = bank_loans(fin, b);
            let npl = npl_ratio(fin, b);
            let car_cap = bank.equity.max(0.0) / f.car * (1.0 - f.phi_npl * npl).max(0.0);
            let dep = bank.deposit_share * total_dep;
            let excess_bonds = (bank.deposit_share * bonds - slr * dep).max(0.0);
            let refinance = bank.deposit_share * f.dfi_lakh_pa / 12.0;
            let liq_cap = (1.0 - crr - slr).max(0.0) * dep + refinance + bank.equity - excess_bonds;
            (car_cap.min(liq_cap) - loans).max(0.0)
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
    let need = -ledger.get(Gov, Dep);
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

/// Softmax constants that make the cutover shares the target at the cutover's rates, no inflation and full trust.
pub fn asset_constants(cfg: &CompiledConfig, levers: &[f64]) -> [f64; N_ASSETS] {
    let u = utilities(cfg, &rates(cfg, levers), 0.0, 1.0);
    let mut k = [0.0; N_ASSETS];
    for a in 0..N_ASSETS {
        k[a] = cfg.portfolio.share0[a].ln() - u[a];
    }
    k
}

pub fn target_shares(cfg: &CompiledConfig, fin: &FinanceState, r: &Rates, pi: f64, trust: f64) -> [f64; N_ASSETS] {
    let u = utilities(cfg, r, pi, trust);
    let mut s = [0.0; N_ASSETS];
    for a in 0..N_ASSETS {
        s[a] = (fin.asset_const[a] + u[a]).exp();
    }
    let total: f64 = s.iter().sum();
    s.iter_mut().for_each(|x| *x /= total);
    s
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
) -> Rebalance {
    let now = holdings(ledger, fin.gold_qty * gold_price);
    let total: f64 = now.iter().sum();
    let speed = cfg.portfolio.adj_speed;
    let mut change = [0.0; N_ASSETS];
    for a in [0, 2, 3, 4] {
        change[a] = speed * (target[a] * total - now[a]);
    }
    if change[4] > 0.0 {
        change[4] *= gold_licence.clamp(0.0, 1.0);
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
