//! Staged production with input bottlenecks, then goods-market clearing and pricing.
use econ_config::{CompiledConfig, Mode, PriceRule, Rationing, Recipe};
use econ_types::EconState;

const TINY: f64 = 1e-12;
/// Milestone 9.5: the share of a phased CES option's plant supply the groups may count on (the rest is spare for outages).
const CES_PHASE_MARGIN: f64 = 0.9;

#[derive(Clone, Debug)]
pub struct Production {
    pub output: Vec<f64>,
    pub bottleneck: Vec<Option<u16>>,
    pub unit_cost: Vec<f64>,
    pub energy_intensity: Vec<f64>,
    /// Stock of each good left after all intermediate draws (opening stock + output).
    pub available: Vec<f64>,
    pub produced: Vec<f64>,
    pub input_planned: Vec<f64>,
    pub input_used: Vec<f64>,
    pub wage_bill: f64,
    /// The same bill by labour group (`LabourId` order).
    pub labour_wage_bill: Vec<f64>,
    /// Units diverted to export before later stages could draw them.
    pub export_plan: Vec<f64>,
    /// Milestone 7.5 (D-119): inputs, by good, that this month's filled export orders drew.
    pub bonded_input: Vec<f64>,
    /// Milestone 9A.5B (D-159): planned inputs, by good, of the part of each recipe's output that goes abroad (its
    /// good's export share): the export-earning inputs of the FX waterfall's tier 1.
    pub export_input: Vec<f64>,
    /// Cost-weighted share of each recipe's soft inputs it went without (0 = all delivered).
    pub soft_shortfall: Vec<f64>,
}

/// Maximum output this month, after condition, efficiency, weather, lost days and (for grids) line losses.
fn max_output(cfg: &CompiledConfig, r: &Recipe, st_cap: f64, cond: f64, levers: &[f64], rain: f64, lost: f64) -> f64 {
    let e = &cfg.engine;
    let env = if r.rain_elasticity > 0.0 {
        rain.clamp(e.rain_clip[0], e.rain_clip[1]).powf(r.rain_elasticity)
    } else {
        1.0
    };
    let grid = if r.tdl_base > 0.0 {
        let eta = levers[r.grid_eff_lever];
        let cond_c = cond.clamp(e.condition_min, 1.0);
        let tdl = (r.tdl_base * (2.0 - eta) + e.tdl_cond * (1.0 - cond_c)).clamp(e.tdl_min, e.tdl_max);
        (1.0 - tdl) / (1.0 - r.tdl_base)
    } else {
        1.0
    };
    st_cap * cond * levers[r.tfp_lever] * r.umax * overtime(cfg, r, levers) * env * (1.0 - lost.clamp(0.0, 0.8)) * grid
}

/// D-245 (`prod.svc_overtime`): the factor on the top utilisation of trade and transport, finance and real estate, and business
/// services (legacy sectors 9, 10 and 12).
fn overtime(cfg: &CompiledConfig, r: &Recipe, levers: &[f64]) -> f64 {
    // A1 (D-303, `construction.util_ceiling`): overtime and double shifts on the building sites.
    let ceil = levers[cfg.b64[econ_config::bl::CONS_UTIL_CEIL]];
    // D-304: the building trade's recipes (`building_good`); before it only the capex construction good's makers, which the full
    // catalogue does not have (its sites are the works module's), so the lever did nothing there.
    if ceil > 0.0 && econ_config::building_good(cfg, r.output) {
        return ceil / r.umax.max(TINY);
    }
    // The legacy 13-sector index (the registry index `ix` is not it).
    match cfg.sectors[cfg.goods[r.output].sector.ix()].legacy {
        9 | 10 | 12 => levers[cfg.core.svc_overtime].max(0.5),
        _ => 1.0,
    }
}

/// Milestone 9.5 (D-195 fix): the factor on each good's CES weight (empty = 1 everywhere). For the non-importable goods
/// `open_recipe` put into CES groups (`cfg.ces_phased`), `min(1, supply / demand)`: the supply is the month's capacity
/// of its recipes (capacity x condition x TFP x `umax`), the demand what last month's output of the recipes whose
/// groups list it would draw at its full weight. With no plant the option has no weight, so the group keeps drawing
/// its other options; as plants are built the weight phases in.
pub fn ces_phase(cfg: &CompiledConfig, st: &EconState, levers: &[f64]) -> Vec<f64> {
    if cfg.ces_phased.is_empty() {
        return Vec::new();
    }
    let mut phase = vec![1.0; cfg.goods.len()];
    for &g in &cfg.ces_phased {
        let supply: f64 = cfg
            .recipes
            .iter()
            .enumerate()
            .filter(|(_, r)| r.output == g)
            .map(|(i, r)| {
                st.rec_capacity[i].max(0.0) * st.rec_condition[i].max(0.0) * levers[r.tfp_lever].max(0.0) * r.umax * overtime(cfg, r, levers)
            })
            .sum();
        // The groups' whole draw (`mass`) and the part the option would take at its full weight (`full`).
        let (mut mass, mut full) = (0.0, 0.0);
        for (i, r) in cfg.recipes.iter().enumerate() {
            for group in r.ces.iter().filter(|grp| grp.items.iter().any(|x| x.0 == g && x.1 > 0.0)) {
                let w = |&(h, alpha): &(usize, f64)| alpha * (st.good_price[h] / cfg.goods[h].base_price).powf(1.0 - group.sigma);
                let total: f64 = group.items.iter().map(w).sum();
                let own: f64 = group.items.iter().filter(|x| x.0 == g).map(w).sum();
                let q = st.rec_output[i].max(0.0) * group.qty;
                mass += q;
                full += q * own / total.max(TINY);
            }
        }
        // The share the supply can carry (with `CES_PHASE_MARGIN` spare), and the weight factor that gives it: with the option's
        // full share s_f, a factor f gives f s_f / (1 - s_f + f s_f), so f = s (1 - s_f) / (s_f (1 - s)).
        let s_full = full / mass.max(TINY);
        let s = (CES_PHASE_MARGIN * supply / mass.max(TINY)).min(s_full);
        phase[g] = if mass <= TINY {
            if supply > TINY { 1.0 } else { 0.0 }
        } else if s >= s_full || s_full >= 1.0 {
            if s >= s_full { 1.0 } else { s / s_full }
        } else {
            (s * (1.0 - s_full) / (s_full * (1.0 - s)).max(TINY)).min(1.0)
        };
    }
    phase
}

/// Effective (good, units per unit of output) requirements, CES groups resolved at last month's prices.
pub fn requirements(cfg: &CompiledConfig, r: &Recipe, price: &[f64], levers: &[f64]) -> Vec<(usize, f64)> {
    requirements_phased(cfg, r, price, levers, &[], &[])
}

/// D-250: the kind of good for the traders' margin: 0 bulk farm, mineral and building goods, 1 intermediates and fuels, 2 machinery;
/// None for power, water, buildings and services.
pub fn margin_class(cfg: &CompiledConfig, g: usize) -> Option<usize> {
    let good = &cfg.goods[g];
    let legacy = cfg.sectors[good.sector.ix()].legacy;
    if legacy >= 8 {
        None
    } else if good.fx_class == 2 {
        Some(2)
    } else if matches!(good.id.as_str(), "cement" | "bricks_tiles_glass" | "fertilisers_chem" | "coal_coke") {
        Some(0)
    } else if good.energy {
        Some(1)
    } else if legacy <= 5 {
        Some(0)
    } else {
        Some(1)
    }
}

/// D-249/D-250: the traders' margin on good `g` as (the whole margin, the part Kerala's traders keep), shares of its base value.
/// `src` holds by good the shares of supply from India and from the sea (empty: all from home).
pub fn input_margin(cfg: &CompiledConfig, levers: &[f64], src: &[f64], g: usize) -> (f64, f64) {
    let Some(c) = margin_class(cfg, g) else { return (0.0, 0.0) };
    if levers[cfg.core.b2b_on] <= 0.0 {
        let m = levers[cfg.core.input_margin].max(0.0);
        return (m, m);
    }
    let (si, ss) = if src.len() == 2 * cfg.goods.len() { (src[2 * g], src[2 * g + 1]) } else { (0.0, 0.0) };
    let sd = (1.0 - si - ss).max(0.0);
    let k = &cfg.core.b2b_m;
    let (md, mi, ms) = (levers[k[3 * c]].max(0.0), levers[k[3 * c + 1]].max(0.0), levers[k[3 * c + 2]].max(0.0));
    // Kerala lorries' share of the road leg moves what Kerala keeps of the Indian margin (road leg's weight by kind of good).
    const ROAD: [f64; 3] = [0.27, 0.45, 0.43];
    let keep_i = (levers[cfg.core.b2b_keep_ind[c]] + ROAD[c] * (levers[cfg.core.b2b_lorry] - 0.40)).clamp(0.0, 1.0);
    let keep_s = levers[cfg.core.b2b_keep_sea].clamp(0.0, 1.0);
    (sd * md + si * mi + ss * ms, sd * md + si * mi * keep_i + ss * ms * keep_s)
}

/// `requirements` with each CES option's weight scaled by `phase` (see `ces_phase`; empty = no scaling).
pub fn requirements_phased(
    cfg: &CompiledConfig,
    r: &Recipe,
    price: &[f64],
    levers: &[f64],
    phase: &[f64],
    src: &[f64],
) -> Vec<(usize, f64)> {
    let mat = levers[r.mat_eff_lever].max(TINY);
    let en = levers[r.en_eff_lever].max(TINY);
    let eff = |g: usize, a: f64| a / (mat * if cfg.goods[g].energy { en } else { 1.0 });
    let mut req: Vec<(usize, f64)> = r.essential.iter().map(|i| (i.good, eff(i.good, i.qty))).collect();
    for group in &r.ces {
        let w: Vec<f64> = group
            .items
            .iter()
            .map(|&(g, alpha)| {
                let f = phase.get(g).copied().unwrap_or(1.0);
                alpha * f * (price[g] / cfg.goods[g].base_price).powf(1.0 - group.sigma)
            })
            .collect();
        let total: f64 = w.iter().sum();
        for (&(g, _), wj) in group.items.iter().zip(&w) {
            let a = eff(g, group.qty * wj / total.max(TINY));
            match req.iter_mut().find(|x| x.0 == g) {
                Some(x) => x.1 += a,
                None => req.push((g, a)),
            }
        }
    }
    // D-249/D-250: the traders' margin on the goods bought, in units of the trade services. The recipes' input shares are at
    // purchasers' prices, so the margin is carved out of them: a good's units fall to (1 + m - kept)/(1 + m) (the part out-of-state
    // traders take stays in the good's price), and Kerala's traders sell kept/(1 + m) of its base value; unit cost at base prices is
    // unchanged (Neon answer 4, 2.1-2.2).
    let b2b = levers[cfg.core.b2b_on] > 0.0;
    if b2b || levers[cfg.core.input_margin] > 0.0 {
        if let Some(rg) = cfg.goods.iter().position(|g| g.id == cfg.households.retail_good) {
            let fg = if b2b { cfg.goods.iter().position(|g| g.id == "freight_logistics") } else { None };
            if r.output != rg && Some(r.output) != fg {
                let mut kept_value = 0.0;
                for x in req.iter_mut() {
                    let (m, kept) = input_margin(cfg, levers, src, x.0);
                    if m > 0.0 {
                        kept_value += kept / (1.0 + m) * x.1 * cfg.goods[x.0].base_price;
                        x.1 *= (1.0 + m - kept) / (1.0 + m);
                    }
                }
                let fs = if fg.is_some() { levers[cfg.core.b2b_freight].clamp(0.0, 1.0) } else { 0.0 };
                for (g, v) in [(Some(rg), kept_value * (1.0 - fs)), (fg, kept_value * fs)] {
                    let Some(g) = g else { continue };
                    let q = v / cfg.goods[g].base_price.max(TINY);
                    if q > 0.0 {
                        match req.iter_mut().find(|x| x.0 == g) {
                            Some(x) => x.1 += q,
                            None => req.push((g, q)),
                        }
                    }
                }
            }
        }
    }
    req.retain(|x| x.1 > 0.0);
    req
}

/// Updates `rec_output`, `rec_util` and `rec_unit_cost`; the goods stocks are only written by `clear_markets`.
pub fn produce(
    cfg: &CompiledConfig,
    st: &mut EconState,
    levers: &[f64],
    rain: f64,
    // One value per registry sector (`SectorId` order).
    lost_days: &[f64],
    export_share: &[f64],
    controls: &Controls,
    // Milestone 7.5 (D-119): export orders by recipe (units; empty = none).
    orders: &[f64],
) -> Production {
    let (nr, ng) = (cfg.recipes.len(), cfg.goods.len());
    let e = &cfg.engine;
    let month = (st.month - 1) as usize;
    let phase = ces_phase(cfg, st, levers);
    let req: Vec<Vec<(usize, f64)>> =
        cfg.recipes.iter().map(|r| requirements_phased(cfg, r, &st.good_price, levers, &phase, &st.svc.src)).collect();

    // Demand-led recipes of a good share its target by capacity.
    let mut cap_by_good = vec![0.0; ng];
    for (i, r) in cfg.recipes.iter().enumerate() {
        if r.mode == Mode::DemandLed {
            cap_by_good[r.output] += st.rec_capacity[i];
        }
    }
    let plan: Vec<f64> = cfg
        .recipes
        .iter()
        .enumerate()
        .map(|(i, r)| {
            let g = &cfg.goods[r.output];
            let sector = g.sector;
            let qmax = max_output(
                cfg,
                r,
                st.rec_capacity[i],
                st.rec_condition[i],
                levers,
                rain,
                lost_days[sector.ix()],
            )
            .max(0.0)
                * controls.mgmt[i];
            match r.mode {
                Mode::SupplyLed => {
                    let real = st.good_price[r.output] / g.base_price / st.cpi.max(TINY);
                    let want = real.max(TINY).powf(r.supply_price_elast);
                    let factor = st.rec_supply_factor[i] + e.supply_adjust * (want - st.rec_supply_factor[i]);
                    st.rec_supply_factor[i] = factor.clamp(e.supply_factor_clip[0], e.supply_factor_clip[1]);
                    qmax * r.season[month] * st.rec_supply_factor[i]
                }
                Mode::DemandLed => {
                    let order = orders.get(i).copied().unwrap_or(0.0);
                    // A line with export orders plans its home sales on home demand only (its orders are the rest).
                    let total = if order > 0.0 {
                        (st.good_sales_ema[r.output] - st.world.export_last[r.output]).max(0.0)
                    } else {
                        st.good_sales_ema[r.output]
                    };
                    let mut demand = total;
                    let mut gap = g.inv_target_months * total - st.good_inventory[r.output];
                    if e.plan_net_of_imports {
                        // Netted at most down to the home share the Armington split leaves, so makers of a good
                        // that is mostly imported (or newly opened) keep a market to grow into; the market's stock
                        // gap is theirs in the same share (imports restock the rest).
                        let imports = st.good_import_ema.get(r.output).copied().unwrap_or(0.0);
                        demand = (total - imports.min(g.armington_share0 * total)).max(0.0);
                        gap *= demand / total.max(TINY);
                    }
                    let share = st.rec_capacity[i] / cap_by_good[r.output].max(TINY);
                    let target = share * (demand + e.inv_gap_speed * gap).max(0.0) + order;
                    ((1.0 - e.prod_adjust) * st.rec_output[i] + e.prod_adjust * target).clamp(0.0, qmax)
                }
            }
        })
        .collect();

    // Milestone 9.5 (D-195 fix): a phased CES good (`ces_phase`) has no sales history when its first plant stands, so its
    // demand-led makers plan to this month's draw by the recipes that use it (their share by capacity), within capacity.
    let mut plan = plan;
    for &g in &cfg.ces_phased {
        let draw: f64 = (0..nr).filter(|&j| cfg.recipes[j].output != g).map(|j| plan[j] * need_of(&req[j], g)).sum();
        for (i, r) in cfg.recipes.iter().enumerate() {
            if r.output != g || r.mode != Mode::DemandLed {
                continue;
            }
            let sector = cfg.goods[g].sector;
            let qmax = max_output(cfg, r, st.rec_capacity[i], st.rec_condition[i], levers, rain, lost_days[sector.ix()])
                .max(0.0)
                * controls.mgmt[i];
            let share = st.rec_capacity[i] / cap_by_good[g].max(TINY);
            plan[i] = plan[i].max(share * draw).min(qmax);
        }
    }

    // Arrears hold a company's plan down; a state mandate holds it up, within what the plant can do.
    let plan: Vec<f64> = plan
        .iter()
        .enumerate()
        .map(|(i, q)| (q * controls.limit[i]).max(controls.floor[i].min(st.rec_capacity[i] * cfg.recipes[i].umax)))
        .collect();

    let mut input_planned = vec![0.0; ng];
    for i in 0..nr {
        for &(g, a) in &req[i] {
            input_planned[g] += plan[i] * a;
        }
    }

    // D-249: the traders' margin (`trade.input_margin`) is drawn from last month's trade output and never rations output: a shortage
    // shows in the trade service's price and pulls in trade investment.
    let any_margin = levers[cfg.core.input_margin] > 0.0 || levers[cfg.core.b2b_on] > 0.0;
    let margin_good = if any_margin { cfg.goods.iter().position(|g| g.id == cfg.households.retail_good) } else { None };
    let freight_good =
        if levers[cfg.core.b2b_on] > 0.0 { cfg.goods.iter().position(|g| g.id == "freight_logistics") } else { None };
    let is_margin = |i: usize, g: usize| (margin_good == Some(g) || freight_good == Some(g)) && cfg.recipes[i].output != g;
    let mut available = st.good_inventory.clone();
    // Last month's unstorable output, for the inputs that close a cycle.
    let mut lagged = st.good_prev_output.clone();
    let mut output = vec![0.0; nr];
    let mut bottleneck = vec![None; nr];
    let mut produced = vec![0.0; ng];
    let mut input_used = vec![0.0; ng];
    // Requirement served ahead of every rank, as a share of the recipe's need of that input.
    let first = |j: usize, g: usize| -> f64 {
        cfg.dom_priority
            .iter()
            .find(|x| x.0 == j && x.1 == g)
            .map_or(0.0, |x| levers[x.2].clamp(0.0, 1.0))
    };

    // The stage after which a good's supply of the month is complete (goods nobody makes: before the first).
    let last_stage: Vec<Option<usize>> = (0..ng)
        .map(|g| {
            cfg.recipes
                .iter()
                // 1965 builds A2 (D-301): an appended recipe's stage does not move the catalogue goods' export point.
                .filter(|r| !r.appended && (r.output == g || r.byproducts.iter().any(|b| b.good == g)))
                .map(|r| r.stage)
                .max()
        })
        .collect();
    let mut export_plan = vec![0.0; ng];
    let mut soft_shortfall = vec![0.0; nr];
    let mut filled = vec![0.0; ng];
    let mut bonded_input = vec![0.0; ng];
    let mut export_input = vec![0.0; ng];

    for (s, stage) in cfg.stages.iter().enumerate() {
        // The ration of every input is fixed from the pool as it stood when the stage began.
        let ratios: Vec<(f64, Option<usize>, Vec<(usize, f64)>)> = stage
            .iter()
            .map(|&i| {
                let mut worst = (1.0_f64, None);
                // Soft inputs are drawn as far as the pool allows; they never hold output down.
                let mut soft = Vec::new();
                for &(g, _) in &req[i] {
                    if is_margin(i, g) {
                        continue;
                    }
                    let back = cfg.recipes[i].lagged_inputs.contains(&g);
                    let pool = if back { lagged[g] } else { available[g] };
                    // Users of the same pool not yet served.
                    let waiting = cfg
                        .recipes
                        .iter()
                        .enumerate()
                        .filter(|(_, o)| o.stage >= s && o.lagged_inputs.contains(&g) == back);
                    let rho = match cfg.engine.rationing {
                        Rationing::Proportional => {
                            let demand: f64 =
                                waiting.filter(|(_, o)| o.stage == s).map(|(j, _)| plan[j] * need_of(&req[j], g)).sum();
                            (pool.max(0.0) / demand.max(TINY)).min(1.0)
                        }
                        Rationing::Priority => {
                            // Protected shares first; then higher priority is held back whole and equal
                            // priority shares what is left pro rata.
                            let rank = cfg.recipes[i].ranks[g];
                            let (mut protected, mut higher, mut equal) = (0.0, 0.0, 0.0);
                            let mut f_cap = 0.0_f64;
                            for (j, other) in waiting {
                                let d = plan[j] * need_of(&req[j], g);
                                let f = first(j, g);
                                f_cap = f_cap.max(f);
                                protected += d * f;
                                if other.ranks[g] < rank {
                                    higher += d * (1.0 - f);
                                } else if other.ranks[g] == rank {
                                    equal += d * (1.0 - f);
                                }
                            }
                            // Milestone 9D (D-180): the protected claims take at most their own share of the pool
                            // (`util.dom_priority_share`), so in a dry month the unprotected users (the industrial
                            // grid) keep a base-load floor of the rest instead of a Leontief zero that stops every
                            // user of power. Not binding while the pool covers the protected users' whole demand.
                            let cap = f_cap * pool.max(0.0);
                            let (served_first, reserved) = if f_cap > 0.0 && protected > cap {
                                (cap / protected, cap)
                            } else {
                                ((pool.max(0.0) / protected.max(TINY)).min(1.0), protected)
                            };
                            let rest = ((pool - reserved - higher).max(0.0) / equal.max(TINY)).min(1.0);
                            let f = first(i, g);
                            f * served_first + (1.0 - f) * rest
                        }
                    };
                    if cfg.recipes[i].soft.contains(&g) {
                        soft.push((g, rho));
                    } else if plan[i] > 0.0 && rho < worst.0 {
                        worst = (rho, Some(g));
                    }
                }
                (worst.0, worst.1, soft)
            })
            .collect();
        for (&i, (rho, short, soft)) in stage.iter().zip(&ratios) {
            output[i] = plan[i] * rho;
            if output[i] < e.bottleneck_threshold * plan[i] {
                bottleneck[i] = short.map(|g| g as u16);
            }
            let (mut missed, mut bill) = (0.0, 0.0);
            for &(g, rs) in soft {
                let cost = need_of(&req[i], g) * st.good_price[g];
                missed += cost * (1.0 - rs.clamp(0.0, 1.0));
                bill += cost;
            }
            soft_shortfall[i] = if bill > TINY && output[i] > TINY { missed / bill } else { 0.0 };
            for &(g, a) in &req[i] {
                let delivered = soft.iter().find(|x| x.0 == g).map_or(1.0, |x| x.1.clamp(0.0, 1.0));
                let used = output[i] * a * delivered;
                let pool = if cfg.recipes[i].lagged_inputs.contains(&g) || is_margin(i, g) { &mut lagged } else { &mut available };
                pool[g] = (pool[g] - used).max(0.0);
                input_used[g] += used;
            }
        }
        for &i in stage {
            let r = &cfg.recipes[i];
            let mut sx = export_share[r.output].clamp(0.0, 1.0);
            // 1963 builds W1 (D-217): under the priority waterfall the port's own inputs are export-linked (every export and the
            // food imports leave through it), so its fuel and spares clear free of the licence.
            if levers[cfg.core.prio_on] > 0.5 && r.output == cfg.world.port_good {
                sx = 1.0;
            }
            if sx > 0.0 && plan[i] > 0.0 {
                for &(g, a) in &req[i] {
                    export_input[g] += plan[i] * a * sx;
                }
            }
            let order = orders.get(i).copied().unwrap_or(0.0);
            if order > 0.0 && output[i] > 0.0 {
                let done = order.min(output[i]);
                filled[r.output] += done;
                for &(g, a) in &req[i] {
                    bonded_input[g] += done * a;
                }
            }
            available[r.output] += output[i];
            produced[r.output] += output[i];
            for b in &r.byproducts {
                available[b.good] += output[i] * b.qty;
                produced[b.good] += output[i] * b.qty;
            }
        }
        // Export diversion: ahead of every later stage's draw. Tradable supply is this month's output plus any
        // stock above the target buffer. Filled export orders (D-119) ship first; the CET share takes its part of
        // the rest.
        for g in 0..ng {
            if (export_share[g] > 0.0 || filled[g] > 0.0) && last_stage[g] == Some(s) {
                let buffer = cfg.goods[g].inv_target_months * st.good_sales_ema[g];
                let tradable = (produced[g] + (st.good_inventory[g] - buffer).max(0.0)).min(available[g].max(0.0));
                let firm = filled[g].min(tradable);
                export_plan[g] = firm + export_share[g] * (tradable - firm);
                available[g] -= export_plan[g];
            }
        }
    }

    let mut unit_cost = vec![0.0; nr];
    let mut energy_intensity = vec![0.0; nr];
    let mut wage_bill = 0.0;
    let mut labour_wage_bill = vec![0.0; cfg.labour_groups.len()];
    for (i, r) in cfg.recipes.iter().enumerate() {
        let materials: f64 = req[i].iter().map(|&(g, a)| a * st.good_price[g]).sum();
        unit_cost[i] = materials + controls.unit_wage[i];
        energy_intensity[i] = req[i].iter().filter(|x| cfg.goods[x.0].energy).map(|x| x.1).sum();
        let wages = output[i] * controls.unit_wage[i];
        wage_bill += wages;
        let split = controls.wage_split.as_ref().map_or(&r.labour_mix, |s| &s[i]);
        for &(group, share) in split {
            labour_wage_bill[group.ix()] += share * wages;
        }
        st.rec_output[i] = output[i];
        st.rec_util[i] = if st.rec_capacity[i] > 0.0 { output[i] / st.rec_capacity[i] } else { 0.0 };
        st.rec_unit_cost[i] = unit_cost[i];
    }

    st.good_prev_output.copy_from_slice(&produced);

    Production {
        output,
        bottleneck,
        unit_cost,
        energy_intensity,
        available,
        produced,
        input_planned,
        input_used,
        wage_bill,
        labour_wage_bill,
        export_plan,
        bonded_input,
        export_input,
        soft_shortfall,
    }
}

fn need_of(req: &[(usize, f64)], good: usize) -> f64 {
    req.iter().find(|x| x.0 == good).map_or(0.0, |x| x.1)
}

#[derive(Clone, Debug)]
pub struct Clearing {
    /// Share of ordinary final demand met, by good.
    pub ratio: Vec<f64>,
    /// Units delivered to the priority buyer (the ration store).
    pub priority_filled: Vec<f64>,
    pub supply: Vec<f64>,
    pub demand: Vec<f64>,
    pub imports: Vec<f64>,
    pub exports: Vec<f64>,
    /// Units that found a buyer or user, at home, abroad or in the port.
    pub sold: Vec<f64>,
}

/// Company arrears and state mandates, by recipe, and price ceilings by good (infinite = none).
#[derive(Clone, Debug)]
pub struct Controls {
    pub floor: Vec<f64>,
    pub limit: Vec<f64>,
    pub price_cap: Vec<f64>,
    /// Management efficiency of each recipe's plant, scaling its effective capacity (with labour on: times
    /// productivity and the skill cap; for the rent good, times the housing stock).
    pub mgmt: Vec<f64>,
    /// Wage cost per unit of output by recipe.
    pub unit_wage: Vec<f64>,
    /// Split of each recipe's wage bill by labour group, when wages differ by group (else `labour_mix`).
    pub wage_split: Option<Vec<Vec<(econ_types::LabourId, f64)>>>,
}

/// What trade does to a month's clearing, all by good in units.
#[derive(Clone, Debug)]
pub struct TradeFlows {
    /// Imports that arrived.
    pub imports: Vec<f64>,
    /// Exports that shipped.
    pub exports: Vec<f64>,
    /// Exports planned but left on the quay by port congestion: back into home stock.
    pub returned: Vec<f64>,
    /// Demand on top of production and households: here the port units trade asks for.
    pub extra_demand: Vec<f64>,
}

/// Clears final demand (`priority` is served first), sets inventories, the sales average and the new prices.
/// `landed[g]` is the composite import price, tariff and freight in.
pub fn clear_markets(
    cfg: &CompiledConfig,
    st: &mut EconState,
    prod: &Production,
    priority: &[f64],
    final_demand: &[f64],
    trade: &TradeFlows,
    landed: &[f64],
    price_cap: &[f64],
    pass_mult: f64,
) -> Clearing {
    let ng = cfg.goods.len();
    let e = &cfg.engine;
    let mut c = Clearing {
        ratio: vec![1.0; ng],
        priority_filled: vec![0.0; ng],
        supply: vec![0.0; ng],
        demand: vec![0.0; ng],
        imports: trade.imports.clone(),
        exports: trade.exports.clone(),
        sold: vec![0.0; ng],
    };
    for (g, good) in cfg.goods.iter().enumerate() {
        let wanted = priority[g] + final_demand[g];
        let stock = prod.available[g] + trade.returned[g] + c.imports[g];
        c.priority_filled[g] = priority[g].min(stock);
        let left = stock - c.priority_filled[g];
        let sales = left.min(final_demand[g]);
        if final_demand[g] > TINY {
            c.ratio[g] = sales / final_demand[g];
        }
        let mut closing = (left - sales).max(0.0);
        let target = good.inv_target_months * st.good_sales_ema[g];
        // Port units trade used are gone before the month's close.
        if !good.storable {
            closing = 0.0;
        }

        // Price: demand against the supply available above the target stock.
        let supply = st.good_inventory[g] + prod.produced[g] + c.imports[g];
        let abroad = prod.export_plan[g] + trade.extra_demand[g];
        let demand = prod.input_planned[g] + wanted + abroad;
        c.supply[g] = supply;
        c.demand[g] = demand;
        let usable = (supply - if good.storable { target } else { 0.0 }).max(0.0);
        let pressure = match e.price_rule {
            PriceRule::LogRatio => ((demand + e.price_eps) / (usable + e.price_eps)).ln(),
            PriceRule::FlowInventory | PriceRule::SmoothFlow => {
                let flow = prod.produced[g] + c.imports[g];
                let flow_gap = (demand - flow) / demand.max(flow).max(1e-6);
                let inv_gap = if good.storable {
                    ((target - st.good_inventory[g]) / target.max(1e-6)).tanh()
                } else {
                    0.0
                };
                e.price_flow_weight * flow_gap + e.price_inv_weight * inv_gap
            }
        };
        let old = st.good_price[g];
        let step = if e.price_rule == PriceRule::SmoothFlow && good.price_clamp > 0.0 {
            good.price_clamp * (good.price_eta * pressure / good.price_clamp).tanh()
        } else {
            (good.price_eta * pressure).clamp(-good.price_clamp, good.price_clamp)
        };
        let raw = old * step.exp();
        let (mut cost, mut cost_cap, mut q, mut k) = (0.0, 0.0, 0.0, 0.0);
        for (i, r) in cfg.recipes.iter().enumerate().filter(|(_, r)| r.output == g) {
            let full = (1.0 + r.markup) * prod.unit_cost[i];
            cost += full * prod.output[i];
            q += prod.output[i];
            cost_cap += full * st.rec_capacity[i];
            k += st.rec_capacity[i];
        }
        let domestic = if q > TINY {
            (1.0 - good.cost_push_weight) * raw + good.cost_push_weight * cost / q
        } else if k > TINY {
            (1.0 - good.cost_push_weight) * raw + good.cost_push_weight * cost_cap / k
        } else {
            raw
        };
        let w = if good.importable { good.tradable_weight.max((pass_mult * good.armington_share0).min(1.0)) } else { good.tradable_weight };
        let price = ((1.0 - w) * domestic + w * landed[g]).max(e.price_floor).min(price_cap[g]);

        closing *= 1.0 - good.spoilage_rate;
        let shipped_trade = trade.extra_demand[g].min(stock);
        let sold = prod.input_used[g] + c.priority_filled[g] + sales + c.exports[g] + shipped_trade;
        c.sold[g] = sold;
        let observed = sold + e.unmet_demand_weight * (demand - sold).max(0.0);
        st.good_sales_ema[g] += e.sales_ema_alpha * (observed - st.good_sales_ema[g]);
        if e.plan_net_of_imports {
            st.good_import_ema[g] += e.sales_ema_alpha * (c.imports[g] - st.good_import_ema[g]);
        }
        st.good_inventory[g] = closing;
        st.good_price[g] = price;
    }
    c
}
