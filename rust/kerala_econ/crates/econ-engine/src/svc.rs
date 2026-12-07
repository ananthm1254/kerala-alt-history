//! D-250 to D-252 (Neon answer 4): the services builds. The source mix of supply for the traders' margins, bank output from the
//! loan book and deposits (FISIM at constant spreads), and businesses' purchases of transport, repairs and hotels.
use econ_config::CompiledConfig;
use econ_finance as fin;
use econ_firms as firms;
use econ_types::*;

const TINY: f64 = 1e-12;
use Institution::*;
use Instrument::*;

/// D-252: the goods businesses buy, in the order of `svc.b2b_trans`, `_repair`, `_hotel`.
const B2B_GOODS: [&str; 3] = ["svc_passenger_trans", "svc_personal_repair", "svc_hospitality_tour"];

/// D-250: this month's shares of each good's supply brought in from India and from the sea, averaged (weight 0.2 a month), for
/// next month's margins.
pub(crate) fn update_sources(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64], produced: &[f64], im: &[Vec<f64>]) {
    if levers[cfg.core.b2b_on] <= 0.0 {
        return;
    }
    let ng = cfg.goods.len();
    let fresh = st.svc.src.len() != 2 * ng;
    if fresh {
        st.svc.src = vec![0.0; 2 * ng];
    }
    let w = if fresh { 1.0 } else { 0.2 };
    for g in 0..ng {
        let imp: f64 = im[g].iter().sum();
        let india = cfg.world.india_region.and_then(|r| im[g].get(r).copied()).unwrap_or(0.0);
        let total = produced[g] + imp;
        if total <= TINY {
            continue;
        }
        let (si, ss) = (india / total, (imp - india).max(0.0) / total);
        st.svc.src[2 * g] += w * (si - st.svc.src[2 * g]);
        st.svc.src[2 * g + 1] += w * (ss - st.svc.src[2 * g + 1]);
    }
}

/// D-251: the real banking index: loans and deposits at constant spreads, plus account fees, over the price level (Rs lakh a month).
fn bank_index(cfg: &CompiledConfig, st: &EconState, levers: &[f64]) -> (f64, f64) {
    let loans: f64 = (0..st.finance.banks.len()).map(|b| fin::bank_loans(&st.finance, b)).sum();
    let dep = fin::deposits(&st.ledger);
    let (sl, sd) = (levers[cfg.core.fisim_s_loan].max(0.0), levers[cfg.core.fisim_s_dep].max(0.0));
    let nominal = (sl * loans + sd * dep) / 12.0 + levers[cfg.core.fisim_fee].max(0.0) * dep;
    // Households' part: the deposit spread and fees on their own deposits (they have no bank loans in the engine).
    let hh = st.ledger.get(Hh, Dep).max(0.0);
    let hh_part = sd * hh / 12.0 + levers[cfg.core.fisim_fee].max(0.0) * hh;
    let firm_share = if nominal > TINY { (1.0 - hh_part / nominal).clamp(0.0, 1.0) } else { 1.0 };
    (nominal / st.cpi.max(TINY), firm_share)
}

/// D-251: the banking units bought this month on top of the market's: `bank.fisim_share` of the banking sales at switch-on, grown
/// with the real banking index since then. Returns (good, units, the companies' share of the service).
pub(crate) fn fisim_units(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64]) -> Option<(usize, f64, f64)> {
    if levers[cfg.core.fisim_on] <= 0.0 {
        return None;
    }
    let g = cfg.good_id("svc_banking_insur")?;
    let (index, firm_share) = bank_index(cfg, st, levers);
    if st.svc.fisim_i0 <= 0.0 {
        st.svc.fisim_i0 = index.max(TINY);
        st.svc.fisim_u0 = st.good_sales_ema[g].max(0.0);
    }
    let units = levers[cfg.core.fisim_share].clamp(0.0, 1.0) * st.svc.fisim_u0 * (index / st.svc.fisim_i0 - 1.0).max(0.0);
    (units > TINY).then_some((g, units, firm_share))
}

/// D-251: the banks pay `value` for the service out of their interest margin, by deposit share; the merchant pool, which absorbed
/// the office's sale, is made whole. Returns the value and its real units at base prices.
pub(crate) fn charge_fisim(cfg: &CompiledConfig, st: &mut EconState, g: usize, value: f64, cost_share: f64) -> (f64, f64) {
    if value <= TINY {
        return (0.0, 0.0);
    }
    // A10 (D-291): only `cost_share` of the measured service is paid out of the banks' margin; the rest is output already earned in it.
    let measured = value;
    let value = value * cost_share.clamp(0.0, 1.0);
    let total: f64 = st.finance.banks.iter().map(|b| b.deposit_share.max(0.0)).sum();
    let nb = st.finance.banks.len().max(1) as f64;
    for b in st.finance.banks.iter_mut() {
        let x = if total > TINY { value * b.deposit_share.max(0.0) / total } else { value / nb };
        b.equity -= x;
        b.profit -= x;
    }
    st.ledger.transfer(Bank, Firm, Dep, value);
    let pool = firms::pool_index(cfg, &st.finance.companies);
    let p = &mut st.finance.companies[pool];
    p.deposits += value;
    p.op_cash += value;
    p.merchant_cash += value;
    (measured, measured / st.good_price[g].max(TINY) * cfg.goods[g].base_price)
}

/// D-252: non-farm real output last month (Rs lakh at base prices).
fn nonfarm_output(cfg: &CompiledConfig, st: &EconState) -> f64 {
    cfg.recipes
        .iter()
        .enumerate()
        .filter(|(_, r)| cfg.sectors[cfg.goods[r.output].sector.ix()].legacy >= 6)
        .map(|(i, r)| st.rec_output[i] * cfg.goods[r.output].base_price)
        .sum()
}

/// D-252: businesses' purchases of passenger transport, repairs and hotels: `svc.b2b_*` of the growth of non-farm output since
/// switch-on, at the good's price relative to the price level to the -0.3. Returns (good, units).
pub(crate) fn b2b_units(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64]) -> Vec<(usize, f64)> {
    if levers[cfg.core.svc_b2b_on] <= 0.0 {
        return Vec::new();
    }
    let y = nonfarm_output(cfg, st);
    if st.svc.b2b_y0 <= 0.0 {
        st.svc.b2b_y0 = y.max(TINY);
    }
    let dy = (y - st.svc.b2b_y0).max(0.0);
    B2B_GOODS
        .iter()
        .zip(cfg.core.svc_b2b_mu)
        .filter_map(|(id, l)| {
            let g = cfg.good_id(id)?;
            let base = cfg.goods[g].base_price.max(TINY);
            let rel = (st.good_price[g] / base / st.cpi.max(TINY)).max(TINY);
            let units = levers[l].max(0.0) * dy / base * rel.powf(-0.3);
            (units > TINY).then_some((g, units))
        })
        .collect()
}

/// D-252: the companies pay for the services the market gave them by their sales last month (firm to firm: the ledger does not
/// move); the merchant pool, which absorbed the sales, is made whole. Returns the value and its real units at base prices.
pub(crate) fn charge_b2b(cfg: &CompiledConfig, st: &mut EconState, bought: &[(usize, f64)], ratio: &[f64]) -> (f64, f64) {
    let (mut value, mut real) = (0.0, 0.0);
    for &(g, u) in bought {
        let v = u * ratio[g] * st.good_price[g];
        value += v;
        real += v / st.good_price[g].max(TINY) * cfg.goods[g].base_price;
    }
    if value <= TINY {
        return (0.0, 0.0);
    }
    let weights: Vec<f64> = st
        .finance
        .companies
        .iter()
        .map(|c| if c.kind == 3 || c.kind == 4 { 0.0 } else { c.facilities.iter().map(|x| x.revenue.max(0.0)).sum() })
        .collect();
    let total: f64 = weights.iter().sum();
    if total <= TINY {
        return (0.0, 0.0);
    }
    for (k, w) in weights.iter().enumerate() {
        let x = value * w / total;
        let c = &mut st.finance.companies[k];
        c.deposits -= x;
        c.op_cash -= x;
        c.ebitda -= x;
        c.running_cost += x;
    }
    let pool = firms::pool_index(cfg, &st.finance.companies);
    let p = &mut st.finance.companies[pool];
    p.deposits += value;
    p.op_cash += value;
    p.merchant_cash += value;
    (value, real)
}
