//! The 450 household cells: income and tax, buffer-stock spending, SoL-tiered need budgets,
//! ration-first and CES demand, then realised spending, standard of living and poverty.
use econ_config::CompiledConfig;
use econ_types::{cell_dims, EconState, N_CELLS, RING};

const TINY: f64 = 1e-12;
/// Rupees per lakh.
const LAKH: f64 = 1e5;

#[derive(Clone, Debug)]
pub struct Income {
    /// Gross income by source over all cells: wage, surplus, public, remittance.
    pub by_source: [f64; 4],
    pub disposable: Vec<f64>,
    pub remittance: Vec<f64>,
    pub tax: f64,
    /// Calendar-month seasonal index of each cell.
    pub season: Vec<f64>,
}

/// Step 1: splits the month's income over the cells and updates expected income.
pub fn income(
    cfg: &CompiledConfig,
    st: &mut EconState,
    levers: &[f64],
    wages: f64,
    dividends: f64,
    public: f64,
    remittances: &[f64],
    // Untaxed informal and chitty returns by cell, or none.
    chitty: &[f64],
) -> Income {
    let b = &cfg.buffer;
    let m = (st.month - 1) as usize;
    let mut inc = Income {
        by_source: [0.0; 4],
        disposable: vec![0.0; N_CELLS],
        remittance: vec![0.0; N_CELLS],
        tax: 0.0,
        season: vec![1.0; N_CELLS],
    };
    // Mean monthly inflation over the CPI ring: slot m holds t-12, the slot before it t-1.
    let last = st.cpi_ring[(m + RING - 1) % RING];
    let pi_e = (last / st.cpi_ring[m]).ln() / (RING - 1) as f64;
    let [lo, hi] = cfg.engine.season_index_clip;
    // Taluk wage premia rolled up to divisions move wage income between cells; the state bill is unchanged.
    let prem = &st.spatial.div_wage;
    let wage_w: Vec<f64> = (0..N_CELLS)
        .map(|i| if prem.len() == econ_types::N_DIV { prem[cell_dims(i).0] } else { 1.0 })
        .collect();
    let norm: f64 = {
        let s: f64 = (0..N_CELLS).map(|i| cfg.cells.income_shares[i][0]).sum();
        let w: f64 = (0..N_CELLS).map(|i| cfg.cells.income_shares[i][0] * wage_w[i]).sum();
        if w > TINY { s / w } else { 1.0 }
    };
    for i in 0..N_CELLS {
        let k = cell_dims(i).3;
        let share = &cfg.cells.income_shares[i];
        let parts = [share[0] * wages * wage_w[i] * norm, share[1] * dividends, share[2] * public];
        let remit = remittances.get(i).copied().unwrap_or(0.0);
        for src in 0..3 {
            inc.by_source[src] += parts[src];
        }
        inc.by_source[3] += remit;
        let earned: f64 = parts.iter().sum();
        // Remittances are untaxed and kept outside disposable income.
        let tax = earned * (b.by_class.pit_rate[k] * levers[cfg.core.pit_scale]).clamp(0.0, 1.0);
        let yd = earned - tax + chitty.get(i).copied().unwrap_or(0.0);
        let ring = &mut st.hh_inc_ring[i * RING..(i + 1) * RING];
        let mean = ring.iter().sum::<f64>() / RING as f64;
        let season = if mean > TINY { (ring[m] / mean).clamp(lo, hi) } else { 1.0 };
        st.hh_ye[i] = (1.0 - b.theta_y) * st.hh_ye[i] * (1.0 + pi_e) + b.theta_y * yd / season;
        ring[m] = yd;
        inc.disposable[i] = yd;
        inc.remittance[i] = remit;
        inc.season[i] = season;
        inc.tax += tax;
    }
    inc
}

/// Consumer price of each good: domestic price plus sales tax where it applies.
pub fn consumer_prices(cfg: &CompiledConfig, price: &[f64], levers: &[f64]) -> Vec<f64> {
    let rate = levers[cfg.core.sales_rate] + resid_rate(cfg, levers);
    cfg.goods
        .iter()
        .enumerate()
        .zip(price)
        .map(|((i, g), &p)| p * (1.0 + if g.sales_taxable { rate } else { 0.0 } - ration_x_rate(cfg, levers, i)))
        .collect()
}

/// The goods on the ration card besides the ration good (A1): wheat and kerosene, in the order of `cfg.core.ration_x`.
const RATION_X: [&str; 2] = ["wheat_grains", "refined_fuels"];

/// A1: the card's subsidy on good `g` as a share of its market price, averaged over a household's purchases (subsidy x cover).
/// A7 (`tax.resid_on`): the residual heads' rate on taxable household spending (0 when off).
pub fn resid_rate(cfg: &CompiledConfig, levers: &[f64]) -> f64 {
    if levers[cfg.core.resid_on] > 0.5 { levers[cfg.core.resid_rate].max(0.0) } else { 0.0 }
}

pub fn ration_x_rate(cfg: &CompiledConfig, levers: &[f64], g: usize) -> f64 {
    RATION_X
        .iter()
        .zip(cfg.core.ration_x)
        .find(|(id, _)| cfg.goods[g].id == **id)
        .map_or(0.0, |(_, (s, c))| levers[s].clamp(0.0, 1.0) * levers[c].clamp(0.0, 1.0))
}

/// Price index of the subsistence floor basket (1.0 at base prices and an issue price of 1.0).
pub fn floor_price(cfg: &CompiledConfig, cons: &[f64], levers: &[f64]) -> f64 {
    let e = &cfg.engine;
    let rel = |g: usize| cons[g] / cfg.goods[g].base_price;
    let staple = e.floor_ration_share * levers[cfg.core.ration_price]
        + (1.0 - e.floor_ration_share) * rel(cfg.floor_staple);
    e.floor_staple_weight * staple + (1.0 - e.floor_staple_weight) * rel(cfg.floor_fuel)
}

pub fn subsistence_rs(cfg: &CompiledConfig, cell: usize) -> f64 {
    cfg.buffer.subsistence_rs_head0 * cfg.buffer.settlement_mult[cell_dims(cell).1]
}

/// Need shares of spending at a standard of living, interpolated between the two bracketing tiers.
pub fn need_shares(cfg: &CompiledConfig, sol: f64, out: &mut [f64]) {
    let t = &cfg.sol_tiers;
    // Milestone 9A (D-145): the tiers' axis on the engine's SoL scale.
    let k = cfg.households.need_sol_scale;
    let sol = if k > 0.0 { sol / k } else { sol };
    let hi = t.partition_point(|x| x.sol <= sol);
    let (a, b, u) = if hi == 0 {
        (0, 0, 0.0)
    } else if hi == t.len() {
        (hi - 1, hi - 1, 0.0)
    } else {
        (hi - 1, hi, (sol - t[hi - 1].sol) / (t[hi].sol - t[hi - 1].sol))
    };
    for (n, w) in out.iter_mut().enumerate() {
        *w = (1.0 - u) * t[a].shares[n] + u * t[b].shares[n];
    }
}

/// CES shares of a need's market budget across its goods.
pub fn ces_shares(cfg: &CompiledConfig, need: usize, cons: &[f64], out: &mut Vec<f64>) {
    let n = &cfg.needs[need];
    out.clear();
    out.extend(n.goods.iter().map(|&(g, weight, avail)| {
        weight * avail * (cons[g] / cfg.goods[g].base_price).powf(1.0 - n.sigma)
    }));
    let total: f64 = out.iter().sum();
    out.iter_mut().for_each(|s| *s /= total.max(TINY));
}

/// Ration entitlement of each cell in units of the ration good.
pub fn ration_entitlement(cfg: &CompiledConfig, st: &EconState, levers: &[f64]) -> Vec<f64> {
    (0..N_CELLS)
        .map(|i| {
            let tilt = cfg.buffer.by_class.ration_class_tilt[cell_dims(i).3];
            st.hh_adult_equiv[i] * levers[cfg.core.ration_qty] * tilt * levers[cfg.core.ration_offtake]
        })
        .collect()
}

#[derive(Clone, Debug)]
pub struct Demand {
    pub season_factor: Vec<f64>,
    /// Planned consumption, Rs lakh.
    pub planned: Vec<f64>,
    pub ration_units: Vec<f64>,
    pub ration_spend: Vec<f64>,
    /// `[cell * n_items + item]` units, items being the goods of each need in order.
    pub items: Vec<f64>,
    /// (need, good) of each item.
    pub item_key: Vec<(usize, usize)>,
    /// Market units demanded by good.
    pub by_good: Vec<f64>,
    pub ration_total: f64,
    /// Milestone 8: population-weighted availability of each good to the cells, after the `min_sol` gate.
    pub adoption: Vec<f64>,
    /// Milestone 9A.5B (D-163): each cell's direct purchases abroad this month (v3's `import|hh`), Rs lakh.
    pub abroad: Vec<f64>,
}

/// Milestone 8: the availability of each need's goods: the config's, the ramps of `UnlockGood` and unlocks
/// (`st.good_avail_curr`), or a `good.avail.<good>` lever at 0 or above.
pub fn availability(cfg: &CompiledConfig, st: &EconState, levers: &[f64]) -> Vec<Vec<f64>> {
    cfg.needs
        .iter()
        .map(|n| {
            n.goods
                .iter()
                .map(|&(g, _, a)| {
                    let lever = cfg.good_levers.get(g).map_or(-1.0, |l| levers[l.avail]);
                    if lever >= 0.0 {
                        lever.min(1.0)
                    } else if st.good_avail_curr.len() == cfg.goods.len() {
                        st.good_avail_curr[g]
                    } else {
                        a
                    }
                })
                .collect()
        })
        .collect()
}

/// Milestone 8: a cell's adoption gate of a good, `1 / (1 + exp(-k (SoL - min_sol)))` (1 with no `min_sol`).
pub fn adoption_gate(min_sol: f64, k: f64, sol: f64) -> f64 {
    if min_sol <= 0.0 {
        1.0
    } else {
        1.0 / (1.0 + (-k * (sol - min_sol)).exp())
    }
}

/// Steps 2-4: spending level, need budgets, ration purchases and market demand.
/// `ration_stock` is the physical stock of the ration good, shared pro rata when short.
pub fn demand(
    cfg: &CompiledConfig,
    st: &EconState,
    levers: &[f64],
    inc: &Income,
    ration_stock: f64,
    abroad_total: f64,
) -> Demand {
    let b = &cfg.buffer;
    let cons = consumer_prices(cfg, &st.good_price, levers);
    let p_floor = floor_price(cfg, &cons, levers);
    let mut item_key: Vec<(usize, usize)> = cfg
        .needs
        .iter()
        .enumerate()
        .flat_map(|(n, need)| need.goods.iter().map(move |x| (n, x.0)))
        .collect();
    // Milestone 9A.5B (D-161): the retail margin, one extra item (need, retail service) per need it applies to.
    let n_need_items = item_key.len();
    let margin = levers[cfg.core.retail_margin].clamp(0.0, 0.9);
    let retail: Vec<usize> = match cfg.good_id(&cfg.households.retail_good) {
        Some(rg) if margin > 0.0 => {
            let ns: Vec<usize> = cfg.households.retail_margin_needs.iter().filter_map(|n| cfg.need_id(n)).collect();
            item_key.extend(ns.iter().map(|&n| (n, rg)));
            ns
        }
        _ => Vec::new(),
    };
    let ces: Vec<Vec<f64>> = (0..cfg.needs.len())
        .map(|n| {
            let mut s = Vec::new();
            ces_shares(cfg, n, &cons, &mut s);
            s
        })
        .collect();
    // Milestone 8: availabilities set at run time, and each cell's adoption gate, give every cell its own shares.
    let lever_set = cfg.good_levers.iter().any(|l| levers[l.avail] >= 0.0);
    let gated = cfg.households.sol_adoption_on && cfg.needs.iter().any(|n| n.gate.iter().any(|x| x.0 > 0.0));
    let per_cell = gated || lever_set || !st.good_avail_curr.is_empty();
    let avail = availability(cfg, st, levers);
    // CES terms before availability: weight times relative price to the 1 - sigma.
    let terms: Vec<Vec<f64>> = cfg
        .needs
        .iter()
        .map(|n| n.goods.iter().map(|&(g, w, _)| w * (cons[g] / cfg.goods[g].base_price).powf(1.0 - n.sigma)).collect())
        .collect();
    let ng = cfg.goods.len();
    let people: f64 = st.hh_persons.iter().sum();
    let mut adoption = vec![0.0; ng];
    let mut seen = vec![false; ng];
    for (n, need) in cfg.needs.iter().enumerate() {
        for (j, &(g, _, _)) in need.goods.iter().enumerate() {
            if seen[g] {
                continue;
            }
            seen[g] = true;
            let (min_sol, k) = need.gate[j];
            let gate_on = cfg.households.sol_adoption_on;
            adoption[g] = (0..N_CELLS)
                .map(|i| {
                    let gate = if gate_on { adoption_gate(min_sol, k, st.hh_sol_ema[i]) } else { 1.0 };
                    avail[n][j] * gate * st.hh_persons[i]
                })
                .sum::<f64>()
                / people.max(TINY);
        }
    }
    let mut d = Demand {
        season_factor: vec![1.0; N_CELLS],
        planned: vec![0.0; N_CELLS],
        ration_units: vec![0.0; N_CELLS],
        ration_spend: vec![0.0; N_CELLS],
        items: vec![0.0; N_CELLS * item_key.len()],
        item_key,
        by_good: vec![0.0; cfg.goods.len()],
        ration_total: 0.0,
        adoption,
        abroad: vec![0.0; N_CELLS],
    };
    let mut budgets = vec![0.0; N_CELLS * cfg.needs.len()];
    let mut shares = vec![0.0; cfg.needs.len()];
    for i in 0..N_CELLS {
        let k = cell_dims(i).3;
        let (ye, v) = (st.hh_ye[i], st.hh_wealth[i]);
        let (yd, remit) = (inc.disposable[i], inc.remittance[i]);
        let floor = st.hh_adult_equiv[i] * subsistence_rs(cfg, i) * p_floor / LAKH;
        let (a1, a2, lambda) = (b.by_class.alpha1[k], b.by_class.alpha2[k], b.by_class.lambda[k]);
        let onam = if st.month == cfg.engine.onam_month {
            b.onam_pulse * (v - 6.0 * lambda * ye).max(0.0)
        } else {
            0.0
        };
        let seasf = 1.0 + b.cons_seasonality * (inc.season[i] - 1.0);
        let raw = (floor
            + a1 * (ye - floor).max(0.0)
            + a2 * (v - 12.0 * lambda * ye)
            + (1.0 - b.remit_save) * remit
            + onam)
            * seasf;
        let cap = yd + remit + b.draw_psi * v;
        let low = floor.min(cap);
        let spend = raw.clamp(low, cap.max(low)).max(0.0);
        d.season_factor[i] = seasf;
        d.planned[i] = spend;
        need_shares(cfg, st.hh_sol_ema[i], &mut shares);
        // D-252 (`hh.engel_hosp`): extra Engel slope of eating out, cinema and personal services since switch-on, from staple food.
        let tilt = levers[cfg.core.engel_hosp];
        if tilt > 0.0 && st.svc.sol0.len() == N_CELLS {
            if let (Some(h), Some(f)) = (cfg.need_id("hospitality_rec_pers"), cfg.need_id("staple_food")) {
                let x = (tilt * (st.hh_sol_ema[i].max(TINY) / st.svc.sol0[i].max(TINY)).ln()).clamp(-shares[h], shares[f]);
                shares[h] += x;
                shares[f] -= x;
            }
        }
        for (n, w) in shares.iter().enumerate() {
            budgets[i * cfg.needs.len() + n] = spend * w;
        }
    }

    // Milestone 9A.5B (D-163): direct purchases abroad come out of the cells' budgets in proportion to their spending.
    let planned_total: f64 = d.planned.iter().sum();
    if abroad_total > 0.0 && planned_total > TINY {
        let k = (abroad_total / planned_total).min(0.5);
        for i in 0..N_CELLS {
            d.abroad[i] = k * d.planned[i];
            for n in 0..cfg.needs.len() {
                budgets[i * cfg.needs.len() + n] *= 1.0 - k;
            }
        }
    }
    // Ration purchases, bounded by entitlement, budget and the physical stock.
    if let Some(rg) = cfg.ration_good {
        let need = cfg.needs.iter().position(|n| n.ration_good.is_some()).unwrap_or(0);
        let issue = levers[cfg.core.ration_price] * cfg.goods[rg].base_price;
        let entitled = ration_entitlement(cfg, st, levers);
        for i in 0..N_CELLS {
            let affordable = cfg.engine.ration_budget_cap * budgets[i * cfg.needs.len() + need] / issue.max(TINY);
            d.ration_units[i] = entitled[i].min(affordable).max(0.0);
        }
        let wanted: f64 = d.ration_units.iter().sum();
        let fill = if wanted > ration_stock { ration_stock.max(0.0) / wanted.max(TINY) } else { 1.0 };
        for i in 0..N_CELLS {
            d.ration_units[i] *= fill;
            d.ration_spend[i] = d.ration_units[i] * issue;
            d.ration_total += d.ration_units[i];
            budgets[i * cfg.needs.len() + need] = (budgets[i * cfg.needs.len() + need] - d.ration_spend[i]).max(0.0);
        }
    }

    let n_items = d.item_key.len();
    let mut cell_shares: Vec<f64> = Vec::new();
    for i in 0..N_CELLS {
        for (k, &n) in retail.iter().enumerate() {
            let b = &mut budgets[i * cfg.needs.len() + n];
            let rg = d.item_key[n_need_items + k].1;
            let units = margin * *b / cons[rg];
            *b *= 1.0 - margin;
            d.items[i * n_items + n_need_items + k] = units;
            d.by_good[rg] += units;
        }
        let mut item = 0;
        for (n, need) in cfg.needs.iter().enumerate() {
            if per_cell {
                cell_shares.clear();
                cell_shares.extend(need.goods.iter().enumerate().map(|(j, _)| {
                    let (min_sol, k) = need.gate[j];
                    let gate = if gated { adoption_gate(min_sol, k, st.hh_sol_ema[i]) } else { 1.0 };
                    terms[n][j] * avail[n][j] * gate
                }));
                let total: f64 = cell_shares.iter().sum();
                if total > TINY {
                    cell_shares.iter_mut().for_each(|s| *s /= total);
                } else {
                    // Nothing in the need is open to the cell: it buys at the need's open shares.
                    cell_shares.clear();
                    cell_shares.extend_from_slice(&ces[n]);
                }
            }
            for (j, &(g, _, _)) in need.goods.iter().enumerate() {
                let share = if per_cell { cell_shares[j] } else { ces[n][j] };
                let units = budgets[i * cfg.needs.len() + n] * share / cons[g];
                d.items[i * n_items + item] = units;
                d.by_good[g] += units;
                item += 1;
            }
        }
    }
    d
}

#[derive(Clone, Debug)]
pub struct Realised {
    pub consumption: Vec<f64>,
    pub saving: Vec<f64>,
    pub sol: Vec<f64>,
    pub dsol: Vec<f64>,
    pub p_eff: Vec<f64>,
    pub deprived: Vec<f64>,
    /// Market spending net of sales tax, the sales tax, and ration payments.
    pub market_net: f64,
    pub sales_tax: f64,
    pub ration_paid: f64,
    /// A1: the Treasury's subsidy on wheat and kerosene sold on the card.
    pub ration_x: f64,
    /// A7: the residual heads collected on taxable spending (inside the consumer price, apart from the sales tax).
    pub resid_tax: f64,
    pub need_spend: Vec<f64>,
}

/// Step 5: spending at the clearing ratios and new prices (`st.good_price`), then wealth, SoL and poverty.
pub fn realise(
    cfg: &CompiledConfig,
    st: &mut EconState,
    levers: &[f64],
    inc: &Income,
    d: &Demand,
    ratio: &[f64],
) -> Realised {
    let b = &cfg.buffer;
    let cons = consumer_prices(cfg, &st.good_price, levers);
    let resid = resid_rate(cfg, levers);
    let p_floor = floor_price(cfg, &cons, levers);
    let issue_rel = levers[cfg.core.ration_price];
    let ration_need = cfg.needs.iter().position(|n| n.ration_good.is_some());
    let n_items = d.item_key.len();
    let m = (st.month - 1) as usize;
    let zero = || vec![0.0; N_CELLS];
    let mut r = Realised {
        consumption: zero(),
        saving: zero(),
        sol: zero(),
        dsol: zero(),
        p_eff: zero(),
        deprived: zero(),
        market_net: 0.0,
        sales_tax: 0.0,
        ration_paid: 0.0,
        ration_x: 0.0,
        resid_tax: 0.0,
        need_spend: vec![0.0; cfg.needs.len()],
    };
    for i in 0..N_CELLS {
        let k = cell_dims(i).3;
        let mut spent = d.ration_spend[i] + d.abroad[i];
        let mut weighted = d.ration_spend[i] * issue_rel + d.abroad[i];
        r.ration_paid += d.ration_spend[i];
        if let Some(n) = ration_need {
            r.need_spend[n] += d.ration_spend[i];
        }
        for (item, &(n, g)) in d.item_key.iter().enumerate() {
            let units = d.items[i * n_items + item] * ratio[g];
            let net = units * st.good_price[g];
            let gross = units * cons[g];
            r.market_net += net;
            let sub = units * st.good_price[g] * ration_x_rate(cfg, levers, g);
            r.ration_x += sub;
            let res = if cfg.goods[g].sales_taxable { net * resid } else { 0.0 };
            r.resid_tax += res;
            r.sales_tax += gross - net + sub - res;
            r.need_spend[n] += gross;
            spent += gross;
            weighted += gross * cons[g] / cfg.goods[g].base_price;
        }
        let mut p_eff = if spent > TINY { weighted / spent } else { 1.0 };
        // The division's price level over the state's (taluk CPIs; `spatial.cell_feedback_on`).
        if st.spatial.div_price.len() == econ_types::N_DIV {
            p_eff *= st.spatial.div_price[cell_dims(i).0];
        }
        let saving = inc.disposable[i] + inc.remittance[i] - spent;
        st.hh_wealth[i] += saving;
        let sol = (spent / d.season_factor[i]) * LAKH
            / (st.hh_adult_equiv[i] * subsistence_rs(cfg, i) * p_eff).max(TINY);
        let ring = &mut st.hh_sol_ring[i * RING..(i + 1) * RING];
        let trailing = ring.iter().sum::<f64>() / RING as f64;
        r.dsol[i] = (sol.max(TINY) / trailing.max(TINY)).ln();
        ring[m] = sol;
        st.hh_sol_ema[i] += b.sol_ema_weight * (sol - st.hh_sol_ema[i]);

        let sigma = b.by_class.within_cell_sigma[k];
        let line = b.pov_zeta * subsistence_rs(cfg, i) * p_floor;
        let per_head = (spent * LAKH / st.hh_persons[i].max(TINY)).max(TINY);
        r.deprived[i] = normal_cdf((line.ln() - (per_head.ln() - 0.5 * sigma * sigma)) / sigma);

        r.consumption[i] = spent;
        r.saving[i] = saving;
        r.sol[i] = sol;
        r.p_eff[i] = p_eff;
    }
    r
}

/// Standard normal CDF (Chebyshev fit of erfc; error below 1.2e-7).
pub fn normal_cdf(x: f64) -> f64 {
    let z = (x / std::f64::consts::SQRT_2).abs();
    let t = 1.0 / (1.0 + 0.5 * z);
    let poly = -z * z - 1.26551223
        + t * (1.00002368
            + t * (0.37409196
                + t * (0.09678418
                    + t * (-0.18628806
                        + t * (0.27886807
                            + t * (-1.13520398
                                + t * (1.48851587 + t * (-0.82215223 + t * 0.17087277))))))));
    let tail = 0.5 * t * poly.exp();
    if x >= 0.0 {
        1.0 - tail
    } else {
        tail
    }
}
