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
    /// Gross wage income of each cell (D-295: the Provident Fund's employee share falls on wages).
    pub wage: Vec<f64>,
    /// Calendar-month seasonal index of each cell.
    pub season: Vec<f64>,
}

/// Each cell's month of earned income by source (Rs lakh): wage, surplus, public pay. Taluk wage premia rolled up to divisions move
/// wage income between cells; the state bill is unchanged.
pub fn cell_parts(cfg: &CompiledConfig, st: &EconState, wages: f64, dividends: f64, public: f64) -> Vec<[f64; 3]> {
    let prem = &st.spatial.div_wage;
    let wage_w: Vec<f64> = (0..N_CELLS)
        .map(|i| if prem.len() == econ_types::N_DIV { prem[cell_dims(i).0] } else { 1.0 })
        .collect();
    let norm: f64 = {
        let s: f64 = (0..N_CELLS).map(|i| cfg.cells.income_shares[i][0]).sum();
        let w: f64 = (0..N_CELLS).map(|i| cfg.cells.income_shares[i][0] * wage_w[i]).sum();
        if w > TINY { s / w } else { 1.0 }
    };
    (0..N_CELLS)
        .map(|i| {
            let share = &cfg.cells.income_shares[i];
            [share[0] * wages * wage_w[i] * norm, share[1] * dividends, share[2] * public]
        })
        .collect()
}

/// Step 1: splits the month's income over the cells and updates expected income. `tax_cell`, when given (1965 builds A11, the slab
/// income tax), is each cell's direct tax this month in place of the flat class rate (capped at the cell's earned income).
#[allow(clippy::too_many_arguments)]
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
    tax_cell: Option<&[f64]>,
) -> Income {
    let b = &cfg.buffer;
    let m = (st.month - 1) as usize;
    let mut inc = Income {
        by_source: [0.0; 4],
        disposable: vec![0.0; N_CELLS],
        remittance: vec![0.0; N_CELLS],
        tax: 0.0,
        wage: vec![0.0; N_CELLS],
        season: vec![1.0; N_CELLS],
    };
    // Mean monthly inflation over the CPI ring: slot m holds t-12, the slot before it t-1.
    let last = st.cpi_ring[(m + RING - 1) % RING];
    let pi_e = (last / st.cpi_ring[m]).ln() / (RING - 1) as f64;
    let [lo, hi] = cfg.engine.season_index_clip;
    let all_parts = cell_parts(cfg, st, wages, dividends, public);
    for i in 0..N_CELLS {
        let k = cell_dims(i).3;
        let parts = all_parts[i];
        let remit = remittances.get(i).copied().unwrap_or(0.0);
        for src in 0..3 {
            inc.by_source[src] += parts[src];
        }
        inc.by_source[3] += remit;
        let earned: f64 = parts.iter().sum();
        // Remittances are untaxed and kept outside disposable income.
        let tax = match tax_cell {
            Some(t) => t[i].clamp(0.0, earned.max(0.0)),
            None => earned * (b.by_class.pit_rate[k] * levers[cfg.core.pit_scale]).clamp(0.0, 1.0),
        };
        let yd = earned - tax + chitty.get(i).copied().unwrap_or(0.0);
        let ring = &mut st.hh_inc_ring[i * RING..(i + 1) * RING];
        let mean = ring.iter().sum::<f64>() / RING as f64;
        let season = if mean > TINY { (ring[m] / mean).clamp(lo, hi) } else { 1.0 };
        st.hh_ye[i] = (1.0 - b.theta_y) * st.hh_ye[i] * (1.0 + pi_e) + b.theta_y * yd / season;
        ring[m] = yd;
        inc.disposable[i] = yd;
        inc.remittance[i] = remit;
        inc.wage[i] = parts[0];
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
        let (mut a1, a2, mut lambda) = (b.by_class.alpha1[k], b.by_class.alpha2[k], b.by_class.lambda[k]);
        // 1964 builds A8 (D-290): the saving channel. The real deposit rate and branch density move the target wealth and the first
        // propensity (set for the month by `econ-engine::b64`); the employee Provident Fund cuts spending by (1 - crowd-out) of it (V3-284 reading).
        let ext = st.b64.lam_mult > 0.0;
        let mut pf_cut = 0.0;
        let mut habit = None;
        if ext {
            lambda *= st.b64.lam_mult;
            a1 = (a1 - st.b64.a1_shift).clamp(a1.min(0.65), a1.max(0.98));
            pf_cut = (1.0 - st.b64.crowd).max(0.0) * st.b64.pf_cell.get(i).copied().unwrap_or(0.0);
            if st.b64.hab.len() == N_CELLS && st.b64.peff_last.len() == N_CELLS {
                habit = Some(st.b64.peff_last[i] * st.b64.hab[i]);
            }
        }
        let onam = if st.month == cfg.engine.onam_month {
            b.onam_pulse * (v - 6.0 * lambda * ye).max(0.0)
        } else {
            0.0
        };
        let seasf = 1.0 + b.cons_seasonality * (inc.season[i] - 1.0);
        let mut buf = floor
            + a1 * (ye - floor).max(0.0)
            + a2 * (v - 12.0 * lambda * ye)
            + (1.0 - b.remit_save) * remit
            + onam
            - pf_cut;
        if let Some(h) = habit {
            buf = (1.0 - st.b64.hab_gamma) * buf + st.b64.hab_gamma * h;
        }
        let raw = buf * seasf;
        let cap = yd + remit + b.draw_psi * v;
        let low = floor.min(cap);
        let spend = raw.clamp(low, cap.max(low)).max(0.0);
        d.season_factor[i] = seasf;
        d.planned[i] = spend;
        need_shares(cfg, st.hh_sol_ema[i], &mut shares);
        let fee_relief = cfg.lever_id("edu.fee_relief").map_or(0.0, |j| levers[j]).clamp(0.0, 1.0);
        let edu_need = cfg.need_id("education");
        // D-252 (`hh.engel_hosp`): extra Engel slope of eating out, cinema and personal services since switch-on, from staple food.
        let tilt = levers[cfg.core.engel_hosp];
        if tilt > 0.0 && st.svc.sol0.len() == N_CELLS {
            if let (Some(h), Some(f)) = (cfg.need_id("hospitality_rec_pers"), cfg.need_id("staple_food")) {
                let x = (tilt * (st.hh_sol_ema[i].max(TINY) / st.svc.sol0[i].max(TINY)).ln()).clamp(-shares[h], shares[f]);
                shares[h] += x;
                shares[f] -= x;
            }
        }
        // 1965 builds A10 (D-306, `edu.fee_relief`): the share of the education need the state now provides free (the unaided schools
        // taken into aid or over by the Government, Act 24): the fees saved go to the other needs pro rata.
        if fee_relief > 0.0 {
            if let Some(e) = edu_need {
                let x = (fee_relief * shares[e]).min(shares[e]);
                let rest: f64 = 1.0 - shares[e];
                if rest > TINY {
                    for (n, w) in shares.iter_mut().enumerate() {
                        if n != e {
                            *w += x * *w / rest;
                        }
                    }
                    shares[e] -= x;
                }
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
    // A8: the first month the saving channel is on, the habit stock starts at that month's real consumption.
    let fresh = st.b64.lam_mult > 0.0 && st.b64.hab.len() != N_CELLS;
    if fresh {
        st.b64.hab = vec![0.0; N_CELLS];
        st.b64.peff_last = vec![1.0; N_CELLS];
    }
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
        // A8: the habit stock follows real consumption (spending over the price level of the purchases).
        if st.b64.hab.len() == N_CELLS && st.b64.peff_last.len() == N_CELLS {
            let th = st.b64.hab_theta.clamp(0.0, 1.0);
            let real = spent / p_eff.max(TINY);
            st.b64.hab[i] = if fresh { real } else { st.b64.hab[i] + th * (real - st.b64.hab[i]) };
            st.b64.peff_last[i] = p_eff;
        }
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

// ---------------------------------------------------------------------------------------------------------------------------------
// 1964 builds A11 (D-n): the poverty measure v2. A read-only observer: it reads the month's spending, the ration units and prices, writes
// only `st.pov` and its own output fields. Per head; the line is priced on the SoL-1.0 need basket at consumer prices (with the sales
// tax) by division; means are trailing 12-month household consumption plus the ration subsidy at market value; a lognormal within
// each of the 450 cells gives the FGT headcount and gap. Design: `collab/core-v3/gemini/raw/neon-answers-8-poverty.md`.
// ---------------------------------------------------------------------------------------------------------------------------------

/// Need shares read straight on the tiers' own axis (no `need_sol_scale`): the poor basket at SoL `sol` of `sol_consumption.toml`.
pub fn need_shares_axis(cfg: &CompiledConfig, sol: f64, out: &mut [f64]) {
    let t = &cfg.sol_tiers;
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

/// The poverty basket's price index by division: sum over needs of the tier share times the need's weight-averaged price relative
/// to the goods' base prices (consumer prices incl. the sales tax), times the division's price level.
pub fn poverty_basket(cfg: &CompiledConfig, st: &EconState, cons: &[f64]) -> [f64; econ_types::N_DIV] {
    let mut shares = vec![0.0; cfg.needs.len()];
    need_shares_axis(cfg, cfg.households.pov.basket_sol_ref, &mut shares);
    let total: f64 = shares.iter().sum::<f64>().max(TINY);
    let mut idx = 0.0;
    for (n, need) in cfg.needs.iter().enumerate() {
        let w: f64 = need.goods.iter().map(|x| x.1).sum::<f64>().max(TINY);
        let rel: f64 = need.goods.iter().map(|&(g, wt, _)| wt * cons[g] / cfg.goods[g].base_price).sum::<f64>() / w;
        idx += shares[n] / total * rel;
    }
    let mut out = [idx; econ_types::N_DIV];
    if st.spatial.div_price.len() == econ_types::N_DIV {
        for (d, o) in out.iter_mut().enumerate() {
            *o *= st.spatial.div_price[d];
        }
    }
    out
}

/// FGT headcount and gap of a lognormal with mean/line ratio `r` and log spread `sigma`.
fn fgt(r: f64, sigma: f64) -> (f64, f64) {
    let r = r.max(1e-9);
    let d = (-r.ln() + 0.5 * sigma * sigma) / sigma;
    let p0 = normal_cdf(d);
    (p0, (p0 - r * normal_cdf(d - sigma)).max(0.0))
}

/// Gini of the mixture of lognormals over the cells in `cells` (`m` mean per head, `s` log spread, `w` persons).
fn mixture_gini(cells: &[usize], m: &[f64], s: &[f64], w: &[f64]) -> f64 {
    let tot_w: f64 = cells.iter().map(|&i| w[i]).sum();
    let mean: f64 = cells.iter().map(|&i| w[i] * m[i]).sum::<f64>() / tot_w.max(TINY);
    if tot_w <= TINY || mean <= TINY {
        return 0.0;
    }
    let mu: Vec<f64> = (0..m.len()).map(|i| m[i].max(TINY).ln() - 0.5 * s[i] * s[i]).collect();
    let mut acc = 0.0;
    for (a, &i) in cells.iter().enumerate() {
        let wi = w[i] / tot_w;
        acc += wi * wi * m[i] * (2.0 * normal_cdf(s[i] / std::f64::consts::SQRT_2) - 1.0) * 2.0;
        for &j in &cells[a + 1..] {
            let wj = w[j] / tot_w;
            let sd = (s[i] * s[i] + s[j] * s[j]).sqrt();
            let d1 = (mu[i] - mu[j] + s[i] * s[i]) / sd;
            let d2 = (mu[i] - mu[j] - s[j] * s[j]) / sd;
            let e = 2.0 * (m[i] * normal_cdf(d1) - m[j] * normal_cdf(d2)) - m[i] + m[j];
            acc += 2.0 * wi * wj * e;
        }
    }
    (acc / (2.0 * mean)).clamp(0.0, 1.0)
}

/// Runs the measure for the month just realised. `unemp` is the kingdom's open unemployment rate (0 when the labour module is off).
pub fn poverty_v2(
    cfg: &CompiledConfig,
    st: &mut EconState,
    levers: &[f64],
    d: &Demand,
    hr: &Realised,
    unemp: f64,
    out: &mut econ_types::MonthlyOutput,
) {
    let lv = |name: &str, default: f64| cfg.lever_id(name).map_or(default, |i| levers[i]);
    let incl = lv("pov.include_ration", 1.0) > 0.5;
    let cons = consumer_prices(cfg, &st.good_price, levers);
    let basket = poverty_basket(cfg, st, &cons);
    // The ration subsidy at the open-market price, in the means.
    let sub_unit = match cfg.ration_good {
        Some(rg) if incl => (cons[rg] - levers[cfg.core.ration_price] * cfg.goods[rg].base_price).max(0.0),
        _ => 0.0,
    };
    let mean_now: Vec<f64> = (0..N_CELLS).map(|i| hr.consumption[i] + d.ration_units[i] * sub_unit).collect();
    let live_from = lv("pov.v2_live_from", 999912.0);
    let eta = lv("pov.sigma_u_slope", 0.25);
    let every = lv("pov.gini_every", 12.0).max(1.0) as u32;
    poverty_from_means(cfg, st, &basket, live_from, eta, every, &mean_now, unemp, out);
}

/// The measure on the month's means (Rs lakh a cell) and the poverty basket's price index by division: rings, lines, FGT, Ginis.
pub fn poverty_from_means(
    cfg: &CompiledConfig,
    st: &mut EconState,
    basket: &[f64; econ_types::N_DIV],
    live_from: f64,
    eta: f64,
    gini_every: u32,
    mean_now: &[f64],
    unemp: f64,
    out: &mut econ_types::MonthlyOutput,
) {
    let pv = &cfg.households.pov;
    let ym = f64::from(st.year) * 100.0 + f64::from(st.month);
    let live = ym + 0.5 > live_from;
    // Lines by (division, settlement), Rs a head a month.
    let mut line = [[0.0; 3]; econ_types::N_DIV];
    for (dv, row) in line.iter_mut().enumerate() {
        for (s, z) in row.iter_mut().enumerate() {
            *z = pv.zeta * pv.base_line_rs0 * pv.settlement_mult[s] * pv.division_mult[dv] * basket[dv];
        }
    }
    let w: Vec<f64> = st.hh_persons.iter().map(|x| x.max(0.0)).collect();
    let mut cost_now = vec![0.0; N_CELLS];
    for i in 0..N_CELLS {
        let (dv, s, _, _) = cell_dims(i);
        cost_now[i] = line[dv][s] * w[i] / LAKH;
    }
    // Rings.
    let p = &mut st.pov;
    if p.means.len() != N_CELLS * RING {
        p.means = vec![0.0; N_CELLS * RING];
        p.cost = vec![0.0; N_CELLS * RING];
        p.urate = vec![0.0; RING];
        p.months = 0;
    }
    if p.months == 0 {
        for i in 0..N_CELLS {
            p.means[i * RING..(i + 1) * RING].fill(mean_now[i]);
            p.cost[i * RING..(i + 1) * RING].fill(cost_now[i]);
        }
        p.urate.fill(unemp);
    } else {
        let slot = (p.months as usize) % RING;
        for i in 0..N_CELLS {
            p.means[i * RING + slot] = mean_now[i];
            p.cost[i * RING + slot] = cost_now[i];
        }
        p.urate[slot] = unemp;
    }
    p.months = p.months.saturating_add(1);
    let ubar = p.urate.iter().sum::<f64>() / RING as f64;
    // Cell ratios, spreads and FGT measures.
    let mut ratio = vec![0.0; N_CELLS];
    let mut sigma = vec![0.0; N_CELLS];
    let mut mph = vec![0.0; N_CELLS];
    let (mut a0, mut a1, mut m0) = (vec![0.0; N_CELLS], vec![0.0; N_CELLS], vec![0.0; N_CELLS]);
    for i in 0..N_CELLS {
        let (_, st_i, _, k) = cell_dims(i);
        let ms: f64 = p.means[i * RING..(i + 1) * RING].iter().sum();
        let cs: f64 = p.cost[i * RING..(i + 1) * RING].iter().sum();
        ratio[i] = ms / cs.max(TINY);
        mph[i] = ms / RING as f64 * LAKH / w[i].max(TINY);
        let s0 = pv.sigma_class0[k] * if st_i == 0 { pv.sigma_scale } else { pv.sigma_scale_urban } * (1.0 + eta * (ubar - pv.sigma_u_ref) / pv.sigma_u_unit.max(TINY));
        sigma[i] = s0.clamp(pv.sigma_bounds[0], pv.sigma_bounds[1]);
        let (h, g) = fgt(ratio[i], sigma[i]);
        a0[i] = h;
        a1[i] = g;
        // The month's unadjusted ratio (same spread).
        m0[i] = fgt(mean_now[i] / cost_now[i].max(TINY), sigma[i]).0;
    }
    let agg = |v: &[f64], f: &dyn Fn(usize) -> bool| -> f64 {
        let (mut n, mut t) = (0.0, 0.0);
        for i in 0..N_CELLS {
            if f(i) {
                n += w[i] * v[i];
                t += w[i];
            }
        }
        if t > TINY { n / t } else { 0.0 }
    };
    let all = |_: usize| true;
    out.poverty_v2_live = if live { 1.0 } else { 0.0 };
    out.poverty_annual_hcr = agg(&a0, &all);
    out.poverty_annual_gap = agg(&a1, &all);
    out.poverty_monthly_unadj_hcr = agg(&m0, &all);
    out.poverty_headline = if live { out.poverty_annual_hcr } else { out.poverty_headcount };
    out.poverty_window_months = f64::from(st.pov.months.min(RING as u32));
    let pair = |n: usize, key: &dyn Fn(usize) -> usize| -> Vec<f64> {
        (0..n).flat_map(|g| [agg(&a0, &|i| key(i) == g), agg(&a1, &|i| key(i) == g)]).collect()
    };
    out.poverty_by_division = pair(econ_types::N_DIV, &|i| cell_dims(i).0);
    out.poverty_by_community = pair(econ_types::N_COM, &|i| cell_dims(i).2);
    out.poverty_by_settlement = pair(3, &|i| cell_dims(i).1);
    out.poverty_by_class = pair(6, &|i| cell_dims(i).3);
    // Lines: rural, town, city, mean (by persons).
    let pw = |f: &dyn Fn(usize) -> f64| agg(&(0..N_CELLS).map(f).collect::<Vec<_>>(), &all);
    for s in 0..3 {
        out.poverty_line_rs[s] = agg(&(0..N_CELLS).map(|i| line[cell_dims(i).0][s]).collect::<Vec<_>>(), &|i| cell_dims(i).1 == s);
    }
    out.poverty_line_rs[3] = pw(&|i| line[cell_dims(i).0][cell_dims(i).1]);
    out.poverty_basket_index = pw(&|i| basket[cell_dims(i).0]);
    // Ginis of the 450-cell lognormal mixture (per-head trailing means), and the left tail.
    let rural: Vec<usize> = (0..N_CELLS).filter(|&i| w[i] > TINY && cell_dims(i).1 == 0).collect();
    let urban: Vec<usize> = (0..N_CELLS).filter(|&i| w[i] > TINY && cell_dims(i).1 > 0).collect();
    let both: Vec<usize> = (0..N_CELLS).filter(|&i| w[i] > TINY).collect();
    if !st.pov.gini_ready || gini_every <= 1 || u32::from(st.month) % gini_every == 0 {
        st.pov.gini = [mixture_gini(&rural, &mph, &sigma, &w), mixture_gini(&urban, &mph, &sigma, &w), mixture_gini(&both, &mph, &sigma, &w)];
        st.pov.gini_ready = true;
    }
    out.consumption_gini_rural = st.pov.gini[0];
    out.consumption_gini_urban = st.pov.gini[1];
    out.consumption_gini_total = st.pov.gini[2];
    let tail: Vec<f64> = (0..N_CELLS).map(|i| fgt(ratio[i] / 0.70, sigma[i]).0).collect();
    out.poverty_rural_below_070 = agg(&tail, &|i| cell_dims(i).1 == 0);
    out.poverty_month_means = mean_now.to_vec();
    out.poverty_month_cost = cost_now;
    out.poverty_month_urate = unemp;
    out.cell_pov_ratio_ann = ratio;
    out.cell_pov_sigma = sigma;
    out.cell_pov_mean_head = mph;
}
