//! The outside world: regional prices with rival supply and Kerala's own price-making weight, keyed shocks, export
//! parity and diversion shares, Armington imports under licences and quotas, port congestion, the sliding export
//! duty with its stabilisation fund, and the exchange-rate and reserve-cover rules.
use econ_config::{CompiledConfig, World};
use econ_types::{EconState, WorldState, FX_CLASSES};
use rand::{RngCore, SeedableRng};
use rand_chacha::ChaCha8Rng;

const TINY: f64 = 1e-12;

/// A deterministic stream for one (seed, name, month).
pub fn keyed_rng(seed: u64, name: &str, month: u32) -> ChaCha8Rng {
    let mut key = [0u8; 32];
    key[..8].copy_from_slice(&seed.to_le_bytes());
    key[8..12].copy_from_slice(&month.to_le_bytes());
    // FNV-1a of the stream name.
    let h = name.bytes().fold(0xcbf29ce484222325_u64, |h, b| (h ^ b as u64).wrapping_mul(0x100000001b3));
    key[12..20].copy_from_slice(&h.to_le_bytes());
    ChaCha8Rng::from_seed(key)
}

pub fn normal(rng: &mut ChaCha8Rng) -> f64 {
    let unit = |r: &mut ChaCha8Rng| ((r.next_u64() >> 11) as f64 + 0.5) / (1u64 << 53) as f64;
    let (a, b) = (unit(rng), unit(rng));
    (-2.0 * a.ln()).sqrt() * (std::f64::consts::TAU * b).cos()
}

/// Freight from or to a region: the port charge on the maritime part plus the region's own freight.
pub fn freight(cfg: &CompiledConfig, good: usize, region: usize, port_price: f64) -> f64 {
    let r = &cfg.world.regions[region];
    cfg.goods[good].port_intensity * r.port_share * port_price + r.base_freight
}

/// World prices at the cutover (foreign units, exchange rate 1): chosen so the composite landed price of an
/// importable good equals its base price, and for others so export parity before freight equals it.
pub fn cutover_price(cfg: &CompiledConfig, good: usize, tariff: f64) -> f64 {
    let g = &cfg.goods[good];
    let Some(c) = cfg.world.of_good[good].map(|i| &cfg.world.commodities[i]) else {
        return g.base_price;
    };
    let port = cfg.goods[cfg.world.port_good].base_price;
    if g.importable {
        let fr: f64 = c.supply_w.iter().enumerate().map(|(w, a)| a * freight(cfg, good, w, port)).sum();
        let rel: f64 = c.supply_w.iter().enumerate().map(|(w, a)| a * cfg.world.regions[w].fx_rel_base).sum();
        ((g.base_price - fr) / (rel * (1.0 + tariff))).max(0.05 * g.base_price)
    } else {
        g.base_price
    }
}

fn parity(cfg: &CompiledConfig, good: usize, region: usize, e: f64, price: f64, duty: f64, subsidy: f64, port: f64) -> f64 {
    e * cfg.world.regions[region].fx_rel_base * price * (1.0 - duty) + subsidy - freight(cfg, good, region, port)
}

/// Demand-weighted export parity at the cutover, which fixes the CET share parameter.
fn cutover_parity(cfg: &CompiledConfig, good: usize, price: f64) -> f64 {
    let Some(c) = cfg.world.of_good[good].map(|i| &cfg.world.commodities[i]) else {
        return cfg.goods[good].base_price;
    };
    let port = cfg.goods[cfg.world.port_good].base_price;
    c.demand_w.iter().enumerate().map(|(w, b)| b * parity(cfg, good, w, 1.0, price, 0.0, 0.0, port)).sum()
}

pub fn init(cfg: &CompiledConfig, tariff: f64) -> WorldState {
    let ng = cfg.goods.len();
    let (nc, nw) = (cfg.world.commodities.len(), cfg.world.regions.len());
    let p0: Vec<f64> = (0..ng).map(|g| cutover_price(cfg, g, tariff)).collect();
    let months = cfg.world.trade.slide_base_months.max(1);
    WorldState {
        fx_rate: 1.0,
        clearing_bal: 0.0,
        shock: vec![0.0; nc],
        rival_supply: vec![1.0; nc * nw],
        factor_history: cfg.world.commodities.iter().map(|c| vec![1.0; c.p.rival_lag_months + 12]).collect(),
        price_history: cfg.world.commodities.iter().map(|c| vec![p0[c.good]; months]).collect(),
        months_below: vec![0; nc],
        stab_fund: vec![0.0; ng],
        export_ref: vec![0.0; ng],
        export_last: vec![0.0; ng],
        parity_ref: (0..ng).map(|g| cutover_parity(cfg, g, p0[g])).collect(),
        price0: p0,
        cif_ema: -1.0,
        licence: [1.0; FX_CLASSES],
        peg_step: 1.0,
        licence_low_months: 0,
        port_other_last: 1.0,
        fx_tier_bill: [0.0; 4],
        fx_earned_last: 0.0,
        retention_scale: 1.0,
        retention_used: 0.0,
        cover_last: 0.0,
        devalue_wait: 0,
        licence_weights: {
            let mut w = vec![0.0; FX_CLASSES];
            for g in &cfg.goods {
                if g.importable {
                    w[g.fx_class.min(FX_CLASSES - 1)] += g.armington_share0 * g.init_sales * g.base_price;
                }
            }
            w
        },
    }
}

#[derive(Clone, Debug)]
pub struct Quote {
    /// World price by good in foreign units (non-traded goods: base price).
    pub price: Vec<f64>,
    /// World price over its trend, from Kerala's and the rivals' supply.
    pub factor: Vec<f64>,
    pub fx_rate: f64,
    /// Share of tradable supply that producers want to ship abroad, after government controls.
    pub export_share: Vec<f64>,
    /// `[good][region]` split of exports; sums to 1 for an exportable good.
    pub export_split: Vec<Vec<f64>>,
    pub export_duty: Vec<f64>,
    pub slide_rate: Vec<f64>,
    /// Stabilisation subsidy per unit exported.
    pub stab_subsidy: Vec<f64>,
    /// `[good][region]` landed price of an import, tariff and freight in.
    pub landed: Vec<Vec<f64>>,
    /// Composite landed price at normal sourcing.
    pub landed_composite: Vec<f64>,
    /// Milestone 7.5 (D-119): demand-weighted export parity net of duty and freight, rupees a unit (0 if not exported).
    pub export_net: Vec<f64>,
    /// Milestone 9A: each region's cross rate over its `fx_rel_base` (1 but India's, `india.rupee`).
    pub region_fx: Vec<f64>,
}

/// Stage 1: moves the exchange rate, shocks, rival supply and world prices, and quotes this month's trade terms.
/// `st.good_price` still holds last month's prices.
pub fn step(
    cfg: &CompiledConfig,
    st: &mut EconState,
    levers: &[f64],
    seed: u64,
    border_index: &[f64],
    cpi_yoy: f64,
) -> Quote {
    let w: &World = &cfg.world;
    let (ng, nw) = (cfg.goods.len(), w.regions.len());
    let t = st.month_idx as f64;
    let ws = &mut st.world;
    let l = &cfg.core;

    // Exchange rate.
    let peg = levers[l.fx_peg] * ws.peg_step;
    ws.fx_rate = match levers[l.fx_regime].round() as i64 {
        1 => {
            let gap = (cpi_yoy.ln_1p() - w.fx.world_inflation_annual.ln_1p()) / 12.0;
            // Milestone 7 (D-106): reserve cover above the safe level slows the crawl or appreciates; below, it
            // depreciates: `fx.crawl_cover_k` a year times the gap relative to the safe level (0 = the inflation rule).
            let k = levers[l.crawl_cover_k];
            let f = &w.fx;
            let cover = if ws.cif_ema > TINY {
                Some(usable_reserves(cfg, ws, st.ledger.get(econ_types::Institution::Rbk, econ_types::Instrument::Fx)) / ws.cif_ema)
            } else {
                None
            };
            let cover_gap = match cover {
                Some(c) if k != 0.0 || levers[l.crawl_k_low] != 0.0 => {
                    // D-222: below the band the strength is at least `fx.crawl_k_low`.
                    let low_edge = if levers[l.crawl_follow] > 0.5 && levers[l.prio_on] > 0.5 {
                        f.cover_band_lo.max(levers[l.prio_trigger] + levers[l.crawl_margin])
                    } else {
                        f.cover_band_lo
                    };
                    let k = if c < low_edge { k.max(levers[l.crawl_k_low]) } else { k };
                    // Pre-9A (D-141): a deadband; outside it only the excess over the nearer edge counts.
                    let rel = if f.cover_band_hi > f.cover_band_lo {
                        let (mut lo, mut hi) = (f.cover_band_lo.max(TINY), f.cover_band_hi.max(TINY));
                        // D-222: with the priority waterfall the crawl starts to depreciate before the licences bite.
                        if levers[l.crawl_follow] > 0.5 && levers[l.prio_on] > 0.5 {
                            lo = lo.max(levers[l.prio_trigger] + levers[l.crawl_margin]);
                            hi = hi.max(lo + 1.0);
                        }
                        if c < lo {
                            (lo - c) / lo
                        } else if c > hi {
                            (hi - c) / hi
                        } else {
                            0.0
                        }
                    } else {
                        let safe = if f.crawl_cover_target > 0.0 { f.crawl_cover_target } else { f.cover_safe_months }.max(TINY);
                        (safe - c) / safe
                    };
                    k * rel.clamp(-2.0, 1.0) / 12.0
                }
                _ => 0.0,
            };
            let ppp = if levers[l.crawl_ppp] >= 0.0 { levers[l.crawl_ppp] } else { f.crawl_ppp_weight.unwrap_or(f.crawl_speed) };
            let mut step = (ppp * gap + cover_gap).clamp(-f.max_monthly_move, f.max_monthly_move);
            // Pre-9A (D-141): a yearly ceiling on the crawl, lifted only in a cover crisis.
            if f.max_crawl_annual > 0.0 && cover.map_or(true, |c| c >= f.cover_halt_months) {
                let cap = f.max_crawl_annual.ln_1p() / 12.0;
                step = step.clamp(-cap, cap);
            }
            let rate = ws.fx_rate * step.exp();
            // Milestone 8: a competitive floor (`fx.min_rate`, rupees per unit; 0 = none): reserves that would push the
            // rupee above it are bought and held (and sterilised by `rbk.sterilise_share`).
            rate.max(levers[l.fx_min_rate].max(0.0))
        }
        2 => {
            let reserves = usable_reserves(cfg, ws, st.ledger.get(econ_types::Institution::Rbk, econ_types::Instrument::Fx));
            let cover = if ws.cif_ema > TINY { reserves / ws.cif_ema } else { w.fx.cover_safe_months };
            let gap = (w.fx.cover_safe_months - cover) / w.fx.cover_safe_months.max(TINY);
            ws.fx_rate * (w.fx.float_speed * gap).clamp(-w.fx.max_monthly_move, w.fx.max_monthly_move).exp()
        }
        _ => peg,
    };

    // Correlated AR(1) shocks; identically zero unless switched on.
    let groups = w.cholesky.len();
    let shocks_on = cfg.engine.shocks_on;
    let mut rng = keyed_rng(seed, "world_prices", st.month_idx);
    let eps: Vec<f64> = (0..groups).map(|_| if shocks_on { normal(&mut rng) } else { 0.0 }).collect();
    let correlated: Vec<f64> =
        (0..groups).map(|i| (0..=i).map(|j| w.cholesky[i][j] * eps[j]).sum()).collect();

    let mut price: Vec<f64> = ws.price0.clone();
    let mut factor = vec![1.0; ng];
    for (ci, c) in w.commodities.iter().enumerate() {
        let g = c.good;
        let name = &cfg.goods[g].id;
        ws.shock[ci] =
            if shocks_on { c.p.shock_rho * ws.shock[ci] + c.p.shock_sigma * correlated[c.shock_group] } else { 0.0 };
        // Milestone 9D: the price carries exp(shock - var/2), the stationary AR(1) variance sigma^2 / (1 - rho^2), so the
        // ensemble's mean price is the deterministic path (Jensen). Exactly 0 with shocks off.
        let jensen = if shocks_on { 0.5 * c.p.shock_sigma * c.p.shock_sigma / (1.0 - c.p.shock_rho * c.p.shock_rho).max(TINY) } else { 0.0 };
        let inflation = c.p.base_inflation_annual.unwrap_or(w.fx.world_inflation_annual);
        // Milestone 9A (`world.recorded_prices_on`): 1 uses the history file, 0 the trend, below 0 the file if attached.
        let recorded = levers[l.recorded_prices] != 0.0;
        let trend = recorded
            .then(|| w.history_at(name, st.year, st.month))
            .flatten()
            .unwrap_or_else(|| (1.0 + inflation).powf(t / 12.0));
        // World demand from regional growth, less synthetic substitution.
        let growth: f64 = w
            .regions
            .iter()
            .zip(&c.demand_w)
            .map(|(r, b)| b * (1.0 + r.gdp_growth_annual).powf(t / 12.0))
            .sum();
        let mut demand = if growth > 0.0 { growth } else { 1.0 } * (1.0 - c.p.synth_drag_annual).powf(t / 12.0);
        // D46 (D-231): a dated trend calibrating the good's world demand to the FAOSTAT volume growth of 1963-72 (`world.demand_trend.<good>`,
        // a rate a year compounding from 1963-01; 0 = none, which leaves the 1962 replay untouched).
        let trend_x = levers[cfg.good_levers[g].demand_trend];
        if trend_x != 0.0 {
            demand *= (1.0 + trend_x).powf((((st.year - 1963) * 12 + st.month as i32 - 1).max(0) as f64) / 12.0);
        }
        // Milestone 7 (D-109): world demand for the output of an opened development-path recipe grows faster.
        let g_open = cfg.fdi.unlocked_world_growth;
        if g_open > 0.0 && st.unlocked.iter().any(|&r| cfg.recipes[r].output == g) {
            demand *= (1.0 + g_open).powf(t / 12.0);
        }

        let price_maker = c.p.kerala_share0 >= w.trade.price_maker_min_share;
        if price_maker {
            // Rivals plan on the price of `lag` months ago and adjust part of the way each month.
            let history = &ws.factor_history[ci];
            let lagged = history[..12].iter().sum::<f64>() / 12.0;
            let speed = 1.0 - (1.0 - c.p.rival_lam_annual).powf(1.0 / 12.0);
            let entry = levers[cfg.good_levers[g].rival_entry];
            let target = demand * entry * lagged.max(TINY).powf(c.p.eps_s);
            let mut rivals = 0.0;
            for r in 0..nw {
                let s = &mut ws.rival_supply[ci * nw + r];
                *s += speed * (target - *s);
                rivals += c.supply_w[r] * *s;
            }
            if c.supply_w.iter().sum::<f64>() == 0.0 {
                rivals = target;
            }
            let own = if ws.export_ref[g] > TINY { ws.export_last[g] / ws.export_ref[g] } else { 1.0 };
            let supply = c.p.kerala_share0 * own + (1.0 - c.p.kerala_share0) * rivals;
            factor[g] = (demand / supply.max(0.05)).powf(1.0 / c.p.eps_d).clamp(c.p.price_clamp[0], c.p.price_clamp[1]);
        }
        let history = &mut ws.factor_history[ci];
        history.remove(0);
        history.push(factor[g]);
        price[g] = ws.price0[g] * trend * (ws.shock[ci] - jensen).exp() * factor[g]
            * levers[cfg.good_levers[g].price_shock]
            * border_index[g];
    }

    let port_price = st.good_price[w.port_good];
    let tariff = levers[l.tariff];
    let mut q = Quote {
        fx_rate: ws.fx_rate,
        export_share: vec![0.0; ng],
        export_split: vec![vec![0.0; nw]; ng],
        export_duty: vec![0.0; ng],
        slide_rate: vec![0.0; ng],
        stab_subsidy: vec![0.0; ng],
        landed: vec![vec![0.0; nw]; ng],
        landed_composite: vec![0.0; ng],
        export_net: vec![0.0; ng],
        region_fx: region_fx(cfg, levers),
        price,
        factor,
    };
    for (ci, c) in w.commodities.iter().enumerate() {
        let g = c.good;
        let good = &cfg.goods[g];
        let p = q.price[g];
        if c.p.slide_enabled {
            // The base is compared in cutover-year foreign money.
            let deflator = (1.0 + w.fx.world_inflation_annual).powf(t / 12.0);
            let history = &mut ws.price_history[ci];
            let base = history.iter().sum::<f64>() / history.len() as f64 * deflator;
            if p > base {
                q.slide_rate[g] = (c.p.slide_rate * (p - base) / p).clamp(0.0, w.trade.slide_max_rate);
                ws.months_below[ci] = 0;
            } else if p < base * (1.0 - 1e-9) {
                ws.months_below[ci] += 1;
                if ws.months_below[ci] >= c.p.slide_release_months && ws.stab_fund[g] > 0.0 {
                    let gap = c.p.slide_rate * (base - p) * q.fx_rate;
                    let units = ws.export_last[g].max(1.0);
                    q.stab_subsidy[g] = gap.min(ws.stab_fund[g] / units);
                }
            } else {
                ws.months_below[ci] = 0;
            }
            history.remove(0);
            history.push(p / deflator);
        }
        for r in 0..nw {
            let rel = w.regions[r].fx_rel_base * q.region_fx[r] * border_friction(cfg, levers, r);
            q.landed[g][r] = q.fx_rate * rel * p * (1.0 + tariff) + freight(cfg, g, r, port_price);
        }
        q.landed_composite[g] = (0..nw).map(|r| c.supply_w[r] * q.landed[g][r]).sum();

        if good.exportable {
            q.export_duty[g] = levers[cfg.good_levers[g].export_duty].clamp(0.0, 1.0);
            // D46 (D-231): the export subsidy (a share of the export price, `trade.export_subsidy.<good>`) is a negative duty here and is
            // paid by the Treasury on the units exported (`Engine::tick_inner`).
            let esub = levers[cfg.good_levers[g].export_subsidy].clamp(0.0, 0.5);
            let duty = (q.export_duty[g] + q.slide_rate[g]).min(1.0) - esub;
            let net: Vec<f64> =
                (0..nw)
                .map(|r| {
                    // D-223: India's tariff and friction on Kerala's goods cut what the rupee earns there.
                    let wedge = if cfg.world.regions[r].id == "india" { 1.0 + levers[l.india_export_tariff].max(-0.9) } else { 1.0 };
                    parity(cfg, g, r, q.fx_rate * q.region_fx[r] / wedge, p, duty, q.stab_subsidy[g], port_price)
                })
                .collect();
            let composite: f64 = (0..nw).map(|r| c.demand_w[r] * net[r]).sum();
            q.export_net[g] = composite.max(0.0);
            // Sales go to regions by their demand size and net price.
            let weights: Vec<f64> = (0..nw)
                .map(|r| {
                    c.demand_w[r] * (w.trade.region_choice_elast * (net[r].max(1e-4) / composite.max(1e-4)).ln()).exp()
                })
                .collect();
            let total: f64 = weights.iter().sum();
            q.export_split[g] = weights.iter().map(|x| x / total.max(TINY)).collect();
            // CET: the share parameter reproduces `cet_share0` at cutover parity and base domestic price.
            let s0 = good.cet_share0.clamp(0.0, 0.999);
            let rel_now = composite.max(1e-4) / st.good_price[g].max(1e-4);
            let rel_ref = ws.parity_ref[g].max(1e-4) / good.base_price;
            let ratio = s0 / (1.0 - s0) * (rel_now / rel_ref).powf(good.cet_omega);
            let raw = ratio / (1.0 + ratio);
            let reserve = levers[cfg.good_levers[g].dom_reserve_min].clamp(0.0, 1.0);
            let quota = levers[cfg.good_levers[g].export_quota].clamp(0.0, 1.0);
            q.export_share[g] = raw.min(1.0 - reserve).min(quota);
        }
    }
    q
}

/// Milestone 7.5 (D-119): whether a recipe makes for export orders: a demand-led line of an exportable good that is
/// flagged `export_oriented`, or, unflagged, is on a development path (once opened) or whose good sells at least
/// `trade.export_order_cet_min` abroad (Milestone 8.5: the flag decides, so a 1961 line can be kept out and a line
/// opened by `UnlockRecipe` brought in whatever its good's opening share).
pub fn export_oriented(cfg: &CompiledConfig, st: &EconState, r: usize) -> bool {
    let rec = &cfg.recipes[r];
    let g = &cfg.goods[rec.output];
    let base = rec.mode == econ_config::Mode::DemandLed && g.exportable && cfg.world.of_good[rec.output].is_some();
    base && match rec.export_oriented {
        Some(flag) => flag,
        None => {
            g.cet_share0 >= cfg.world.trade.export_order_cet_min
                || (st.unlocked.contains(&r) && cfg.paths.iter().any(|p| p.1.contains(&r)))
        }
    }
}

/// Whether inputs imported for export orders clear under the bonded licence: `trade.bonded_export`, or a free-trade
/// zone (`fdi.ftz` above 0).
pub fn bonded_on(cfg: &CompiledConfig, levers: &[f64]) -> bool {
    cfg.world.trade.bonded_export || levers[cfg.core.fdi_ftz] > 0.0
}

/// The port and licence gate on this month's export orders.
pub fn book_gate(cfg: &CompiledConfig, st: &EconState, levers: &[f64]) -> f64 {
    let licence = if bonded_on(cfg, levers) { 1.0 } else { st.world.licence[1] };
    st.world.port_other_last.clamp(0.0, 1.0).min(licence)
}

/// D46 (D-231): export-led investment is live: the lever, the order book and the book's baselines.
pub fn xinv_on(cfg: &CompiledConfig, st: &EconState, levers: &[f64]) -> bool {
    levers[cfg.core.xi_on] > 0.5 && levers[cfg.core.eo_book] > 0.5 && st.book.start >= 0 && st.book.cap0.len() == cfg.recipes.len()
}

/// Whether a good's world price is taken as given (Kerala's world share under `trade.price_maker_min_share`); a price maker has no access ceiling.
pub fn is_taker(cfg: &CompiledConfig, good: usize) -> bool {
    cfg.world.of_good[good].map_or(true, |c| cfg.world.commodities[c].p.kerala_share0 < cfg.world.trade.price_maker_min_share)
}

/// Milestone 7.5 (D-119): this month's export orders by recipe, units. An export-oriented line is offered
/// `K u0 clip((P_net / (UC (1 + margin)))^elast, 0, umax) min(port, licence)`: plant times the opening utilisation,
/// scaled by the margin abroad over unit cost (last month's), and by last month's port ratio and the licence of the
/// intermediates it imports (1 under the bonded licence). Zeros with `trade.export_orders_on` off.
pub fn export_orders(cfg: &CompiledConfig, st: &EconState, levers: &[f64], q: &Quote, unit_cost: &[f64]) -> Vec<f64> {
    let t = &cfg.world.trade;
    let mut out = vec![0.0; cfg.recipes.len()];
    if !t.export_orders_on {
        return out;
    }
    let gate = book_gate(cfg, st, levers);
    let book = levers[cfg.core.eo_book] > 0.5 && st.book.start >= 0 && st.book.cap0.len() == cfg.recipes.len();
    for (i, r) in cfg.recipes.iter().enumerate() {
        if book && st.unlocked.contains(&i) {
            // Only lines a policy opened (a development path or `mfg.avail.*`) are the export drive; an ordinary 1961 plant expanding for the
            // home market is not (the book hurt size 1's growth by 0.55 points when it counted all added capacity).
            if let Some(row) = book_row(cfg, levers, i) {
                // A19 (D-225): the profit-gated order book on capacity added since the book opened.
                out[i] = book_orders(cfg, st, levers, q, unit_cost, i, row, gate);
                continue;
            }
        }
        if st.rec_capacity[i] <= TINY || !export_oriented(cfg, st, i) {
            continue;
        }
        let g = r.output;
        let unit = if unit_cost[i] > TINY { unit_cost[i] } else { cfg.goods[g].base_price / (1.0 + r.markup) };
        let ratio = q.export_net[g] / (unit * (1.0 + t.export_min_margin)).max(TINY);
        let pull = ratio.max(0.0).powf(t.export_order_elast).clamp(0.0, r.umax.max(0.0));
        out[i] = st.rec_capacity[i] * t.export_order_u0 * pull * gate;
    }
    out
}

/// A19 (D-225, Neon's review section 3): the recipes of the capacity-driven export order book, by recipe id:
/// (id, export orientation chi of added capacity [ESTIMATE within Neon's 0.25-0.85], world-demand group). The three recipes Neon names
/// for the 1960s path exist in the catalogue under other ids (a new recipe changes the recipe set and the approved 1962 snapshot would
/// not load): `textiles_export_apparel` is `garment_ftz_export`, `light_eng_electrical` is `telk_transformers` with `metal_fab_workshop`,
/// `travancore_tio2` is `travancore_tio2_plant`.
pub const BOOK: [(&str, f64, usize); 9] = [
    ("cashew_steam_drum", 0.85, 0),
    ("coir_defibering_power", 0.70, 1),
    ("prawn_trawl_export", 0.85, 2),
    ("food_canning_proc", 0.85, 3),
    ("rubber_tyre_plant", 0.25, 3),
    ("garment_ftz_export", 0.85, 3),
    ("telk_transformers", 0.25, 3),
    ("metal_fab_workshop", 0.25, 3),
    ("travancore_tio2_plant", 0.45, 3),
];
/// D48 (D-233, `export.book_wide`): the new-industry lines that join the book, all light manufactures. chi is the export orientation of
/// added plant (ESTIMATE: gloves and chip assembly sold almost all abroad, as in Malaysia's FTZs; consumer electronics, drugs and auto parts
/// about half or less). Only lines with no 1962 plant, so no base exports move from the CET to the book.
pub const BOOK_WIDE: [(&str, f64, usize); 5] = [
    ("latex_glove_line", 0.85, 3),
    ("penang_osat_pkg", 0.95, 3),
    ("keltron_consumer_elec", 0.50, 3),
    ("pharma_formulation", 0.40, 3),
    ("auto_components_plant", 0.40, 3),
];
/// World-demand groups: (name, world demand growth a year [Neon's table; already the income elasticity times world growth, so the
/// elasticity is not applied again], Kerala's competitive supply elasticity of orders to the margin abroad over unit cost).
pub const BOOK_GROUPS: [(&str, f64, f64); 5] = [
    // D46 calibration to world volume growth 1963-72 (research/data/world_trade_kerala_goods_1961_1980.md): cashew kernels 0.064 [SOURCED:
    // FAOSTAT import volume; was Neon's 0.045], coir 0.02 [SOURCED: FAOSTAT raw coir 1.7-2.3%; was 0.015], prawns 0.09 [ESTIMATE: US and
    // Japanese frozen-shrimp imports, no FAOSTAT series; was 0.095], light manufactures 0.11 [ESTIMATE: world clothing and textile trade 8-12%,
    // developing-country clothing exports above 20% (Keesing and Wolf; CRS RL31723); unchanged]. Cashew and coir are price makers: their
    // world price carries the growth through `world.demand_trend.*`, this column applies to price takers only.
    ("cashew", 0.064, 0.85),
    ("coir", 0.020, 1.20),
    ("prawns", 0.090, 2.00),
    ("light", 0.110, 2.20),
    // 1965 builds A2 (D-301; D47 section 3.4): spice oleoresins and essential oils, world demand about 3% a year [ESTIMATE], supply
    // elasticity as coir's (a small, specialised trade).
    ("spices", 0.030, 1.20),
];
/// 1965 builds A2 (D-301; D47, user 2026-12-06 without oil palm): the Asian export recipes as book rows under `export.book_d47` (inert while
/// the recipe is locked: no plant, not a candidate; the lever exists because the plastics row puts `traditional_craft_misc`, a good with
/// 1962 plant, in the book, moving its base exports from the CET to the book). chi from D47 section 3.4 [ESTIMATE]. They open through `mfg.path.korea_1960s` (footwear,
/// wigs, plastics), `mfg.path.kerala_marine_spice_1960s` (oleoresins, frozen fish) or `mfg.avail.<id>`.
pub const BOOK_D47: [(&str, f64, usize); 5] = [
    ("rubber_footwear", 0.80, 3),
    ("spice_oleoresin_oils", 0.85, 4),
    ("wig_hair_goods", 0.95, 3),
    ("plastic_moulded_goods", 0.60, 3),
    ("fish_freezing_canning", 0.80, 2),
];

/// The book row of a recipe, if it has one and its good can be sold abroad.
/// D49 (D-238, `export.book_kerala`): Kerala's own export lines (light group; export orientation of added plant, ESTIMATES): rubberwood
/// plywood 0.60 (Korea's plywood was 10% of its 1970 exports), cotton textiles 0.40, aluminium 0.50 (Kerala sold surplus hydro power to
/// Madras in the 1960s; Norway's path), ship hulls 0.60, precision tools 0.30, petrochemicals 0.30, hotels for foreign tourists 0.35.
pub const BOOK_KERALA: [(&str, f64, usize); 7] = [
    ("wood_plywood_paper", 0.60, 3),
    ("textile_mill_1961", 0.40, 3),
    ("alupuram_smelter", 0.50, 3),
    ("cochin_shipyard_hull", 0.60, 3),
    ("hmt_precision_tools", 0.30, 3),
    ("petrochem_cracker", 0.30, 3),
    ("tourism_hospitality", 0.35, 3),
];

pub fn book_row(cfg: &CompiledConfig, levers: &[f64], r: usize) -> Option<(f64, usize)> {
    let rec = &cfg.recipes[r];
    let wide = levers[cfg.core.xi_wide] > 0.5;
    let kerala = levers[cfg.core.xi_kerala] > 0.5;
    let row = BOOK
        .iter()
        .chain(BOOK_D47.iter().filter(|_| levers[cfg.b64[econ_config::bl::BOOK_D47]] > 0.5))
        .chain(BOOK_WIDE.iter().filter(|_| wide))
        .chain(BOOK_KERALA.iter().filter(|_| kerala))
        .find(|x| x.0 == rec.id)?;
    let g = &cfg.goods[rec.output];
    (rec.mode == econ_config::Mode::DemandLed && g.exportable && cfg.world.of_good[rec.output].is_some()).then_some((row.1, row.2))
}

/// Takes the baselines (capacity of each recipe and good, sales averages) the month the order book or the structural import rule is first
/// on, and dates the first month each book recipe has capacity above its baseline (the market-entry ramp's clock).
pub fn book_update(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64]) {
    if levers[cfg.core.eo_book] < 0.5 && levers[cfg.core.imp_struct] < 0.5 {
        return;
    }
    // D49 (D-238): Kerala's own lines are base recipes (no path unlocks them): the lever opens them to the book.
    if levers[cfg.core.xi_kerala] > 0.5 {
        for (id, _, _) in BOOK_KERALA {
            if let Some(r) = cfg.recipe_id(id) {
                if !st.unlocked.contains(&r) {
                    st.unlocked.push(r);
                }
            }
        }
    }
    let (nr, ng) = (cfg.recipes.len(), cfg.goods.len());
    if st.book.start < 0 || st.book.cap0.len() != nr {
        st.book.start = st.month_idx as i32;
        st.book.cap0 = st.rec_capacity.clone();
        st.book.active_since = vec![-1; nr];
        st.book.good_cap0 = good_capacity(cfg, st);
        st.book.good_sales0 = st.good_sales_ema.clone();
        st.book.good_sales0.resize(ng, 0.0);
    }
    let now = st.month_idx as i32;
    for r in 0..nr {
        if st.book.active_since[r] < 0 && book_row(cfg, levers, r).is_some() && st.unlocked.contains(&r) && st.rec_capacity[r] > st.book.cap0[r] + TINY {
            st.book.active_since[r] = now;
        }
    }
}

/// Capacity of each good's home recipes, output units a month.
pub fn good_capacity(cfg: &CompiledConfig, st: &EconState) -> Vec<f64> {
    let mut cap = vec![0.0; cfg.goods.len()];
    for (r, rec) in cfg.recipes.iter().enumerate() {
        cap[rec.output] += st.rec_capacity[r];
    }
    cap
}

/// World demand for a book group over its opening level, from the year the book opened: (1 + g)^years x `trade.eo_gw_scale`^years. A
/// price-making good's world price already carries its demand growth (the world block's demand over rivals' supply), so only the
/// price takers (Kerala's world share under `trade.price_maker_min_share`) get the volume growth here.
fn book_world_demand(cfg: &CompiledConfig, st: &EconState, levers: &[f64], good: usize, group: usize) -> f64 {
    let years = (st.month_idx as i32 - st.book.start).max(0) as f64 / 12.0;
    if !is_taker(cfg, good) {
        return 1.0;
    }
    (1.0 + BOOK_GROUPS[group].1 * levers[cfg.core.eo_gw].max(0.0)).powf(years)
}

/// A19 (D-225): this month's export orders of a book recipe, units. `K_exp = chi max(0, K - K0)` times the opening utilisation, the
/// market-entry ramp `1 - exp(-t/tau)` (tau 12 months, `trade.eo_mkt_tau_fast` with the export test or a free-trade zone), the margin
/// abroad over unit cost to the group's elasticity (clipped at the recipe's utilisation ceiling), world demand over its opening
/// level, and the port and licence gate.
fn book_orders(cfg: &CompiledConfig, st: &EconState, levers: &[f64], q: &Quote, unit_cost: &[f64], i: usize, row: (f64, usize), gate: f64) -> f64 {
    book_orders_split(cfg, st, levers, q, unit_cost, i, row, gate).0
}

/// `book_orders` as (offered, offered before the market-access ceiling). D46 (D-231): with export-led investment on, the plant added under the
/// export pull (`ExportInv.kx`) exports `export.chi_inc` of itself and other added plant the recipe's chi, and a price taker's orders cannot
/// pass its access ceiling A[r].
pub fn book_orders_split(cfg: &CompiledConfig, st: &EconState, levers: &[f64], q: &Quote, unit_cost: &[f64], i: usize, row: (f64, usize), gate: f64) -> (f64, f64) {
    let (chi, group) = row;
    let r = &cfg.recipes[i];
    let dk = (st.rec_capacity[i] - st.book.cap0[i]).max(0.0);
    let xi = xinv_on(cfg, st, levers);
    let kexp = if xi {
        let kx = st.xinv.kx.get(i).copied().unwrap_or(0.0).clamp(0.0, dk);
        chi * (dk - kx) + levers[cfg.core.xi_chi].clamp(0.0, 1.0) * kx
    } else {
        chi * dk
    };
    if kexp <= TINY || st.book.active_since[i] < 0 {
        return (0.0, 0.0);
    }
    let t = &cfg.world.trade;
    let g = r.output;
    let unit = if unit_cost[i] > TINY { unit_cost[i] } else { cfg.goods[g].base_price / (1.0 + r.markup) };
    let ratio = q.export_net[g] / (unit * (1.0 + t.export_min_margin)).max(TINY);
    let elast = BOOK_GROUPS[group].2 * levers[cfg.core.eo_comp].max(0.0);
    let pull = ratio.max(0.0).powf(elast).clamp(0.0, r.umax.max(0.0));
    let tau = if levers[cfg.core.dfi_test] >= 0.5 || levers[cfg.core.fdi_ftz] > 0.0 { levers[cfg.core.eo_tau_fast] } else { levers[cfg.core.eo_tau] };
    let age = (st.month_idx as i32 - st.book.active_since[i]).max(0) as f64 + 1.0;
    let ramp = 1.0 - (-age / tau.max(0.5)).exp();
    // The orders cannot pass the capacity added (u0 of it): a growing world market lifts what the exportable part sells, not past the plant.
    let orders = kexp * t.export_order_u0 * ramp * pull * book_world_demand(cfg, st, levers, g, group) * gate;
    let orders = orders.min(dk * t.export_order_u0);
    let ceiling = if xi && is_taker(cfg, g) { st.xinv.access.get(i).copied().filter(|a| *a > 0.0) } else { None };
    (ceiling.map_or(orders, |a| orders.min(a)), orders)
}

/// A19 (D-226, Neon's review section 2): the structural import rule. For goods of the food, intermediate and capital classes
/// (`fx_class` 0, 1, 2) it gives the wanted import in units before licences, in place of the residual rule; None for the consumer
/// classes (the Armington rule stays) and with `import.struct_on` 0.
///  food (class 0): the floor `import.food_floor` x the opening import share x demand, times the landed-to-home price ratio to
///    `-import.food_sigma`; the deficit fill stays in `import_plan` (the larger of the two).
///  intermediate (1) and capital (2): the opening import share less the extra domestic coverage (capacity over demand against the
///    baseline: import substitution happens only when home capacity commissions), not below the floor `import.is_floor_int` /
///    `import.is_floor_mach` of the opening share, times demand and the price ratio to `-import.int_sigma` / `-import.cap_sigma`.
pub fn struct_import(cfg: &CompiledConfig, st: &EconState, levers: &[f64], q: &Quote, good: usize, price: f64, demand: f64, good_cap: &[f64]) -> Option<f64> {
    let l = &cfg.core;
    if levers[l.imp_struct] < 0.5 || st.book.start < 0 || demand <= TINY {
        return None;
    }
    let g = &cfg.goods[good];
    if !g.importable || g.fx_class > 2 {
        return None;
    }
    let mu0 = g.armington_share0;
    let ratio = (q.landed_composite[good] / price.max(TINY)).clamp(0.5, 2.0);
    let sigma = [levers[l.imp_food_sigma], levers[l.imp_int_sigma], levers[l.imp_cap_sigma]][g.fx_class];
    let x = ratio.powf(-sigma.max(0.0));
    if g.fx_class == 0 {
        return Some(levers[l.imp_food_floor].clamp(0.0, 1.0) * mu0 * demand * x);
    }
    let sales = st.good_sales_ema[good].max(TINY);
    let s0 = st.book.good_sales0.get(good).copied().unwrap_or(0.0).max(TINY);
    let cov = good_cap[good] / sales;
    let cov0 = st.book.good_cap0.get(good).copied().unwrap_or(0.0) / s0;
    let floor = if g.fx_class == 1 { levers[l.imp_floor_int] } else { levers[l.imp_floor_mach] }.clamp(0.0, 1.0);
    let share = (mu0 - (cov - cov0).max(0.0)).max(floor * mu0);
    Some(share * demand * x)
}

/// Wanted imports by region (units) for one good. `demand` is domestic demand, `home` the domestic supply left for it
/// and `buffer` the stock the good aims to keep. `bonded` (Milestone 7.5) is the part of the need that inputs to
/// export orders make: it clears whatever the class's licence.
pub fn import_plan(
    cfg: &CompiledConfig,
    ws: &WorldState,
    q: &Quote,
    levers: &[f64],
    good: usize,
    price: f64,
    demand: f64,
    home: f64,
    buffer: f64,
    bonded: f64,
    input_share: f64,
    export_frac: f64,
    structural: Option<f64>,
) -> Vec<f64> {
    let w = &cfg.world;
    let nw = w.regions.len();
    let g = &cfg.goods[good];
    let mut out = vec![0.0; nw];
    let Some(c) = w.of_good[good].map(|i| &w.commodities[i]) else { return out };
    if !g.importable || demand <= TINY {
        return out;
    }
    let d = g.armington_share0;
    let m = d * q.landed_composite[good].max(TINY).powf(1.0 - g.armington_sigma);
    let h = (1.0 - d) * (price / g.base_price * g.base_price).max(TINY).powf(1.0 - g.armington_sigma);
    let share = m / (m + h).max(TINY);
    // A home glut displaces substitution imports: home supply beyond the part of demand it serves plus the buffer
    // (E-1: the test was against the whole of demand, so a wholly imported good kept a second month of stock).
    let substitution = (share * demand - (home - (1.0 - share) * demand - buffer).max(0.0)).max(0.0);
    // Milestone 6 (`engine.plan_net_of_imports`): the deficit includes restocking to the target, so a good mostly
    // imported keeps its stock instead of running it down and pricing scarcity.
    let deficit = if cfg.engine.plan_net_of_imports {
        (demand + buffer - home).max(0.0).min(g.max_deficit_import_share * demand + buffer)
    } else {
        (demand - home).max(0.0).min(g.max_deficit_import_share * demand)
    };
    // A19 (D-226): the structural rule replaces the residual (substitution) term for the food, intermediate and capital classes.
    let need = match structural {
        Some(s) => s.max(deficit),
        None => substitution.max(deficit),
    };
    // Milestone 9A.5B (D-159): the waterfall's tier 1 clears whatever the class's licence: export feedstocks in full,
    // energy up to the fuel survival floor.
    let (fuel_prio, ring) = priority_terms(cfg, ws, levers);
    let protected = if w.fx.waterfall_on {
        tier1_units(cfg, good, need, fuel_prio).max(export_frac.clamp(0.0, 1.0) * ring * need)
    } else {
        0.0
    };
    let free = bonded.max(protected).clamp(0.0, need);
    let wanted = free + (need - free) * licence_of(cfg, ws, good, input_share);
    if wanted <= TINY {
        return out;
    }
    let capped = good == w.quota_good;
    let mut placed = 0.0;
    // Milestone 9A.5B (D-164): purchases move between regions with their cross rates (`india.rupee`), as export sales do;
    // at the cutover (every cross rate 1) the split is the supply weights.
    let tilt: Vec<f64> =
        (0..nw)
            .map(|r| {
                c.supply_w[r]
                    * (q.region_fx[r] * border_friction(cfg, levers, r)).max(TINY).powf(-w.trade.region_choice_elast)
            })
            .collect();
    let tilt_sum: f64 = tilt.iter().sum::<f64>().max(TINY);
    for r in 0..nw {
        out[r] = tilt[r] / tilt_sum * wanted;
        if capped && r == w.quota_region {
            out[r] = out[r].min(levers[cfg.core.quota].max(0.0));
        }
        placed += out[r];
    }
    // What the quota refuses can move to other regions, within their spare capacity.
    let mut short = wanted - placed;
    if short > TINY {
        let mut order: Vec<usize> = (0..nw).filter(|&r| r != w.quota_region && c.supply_w[r] > 0.0).collect();
        order.sort_by(|&a, &b| q.landed[good][a].total_cmp(&q.landed[good][b]));
        for r in order {
            let extra = short.min(w.trade.import_spare_capacity * c.supply_w[r] * wanted);
            out[r] += extra;
            short -= extra;
        }
    }
    // Milestone 9.5 (D-178 fix): the maritime ceiling on rest-of-world rice, opened by the home price's premium.
    let share = levers[cfg.core.row_cap_share];
    if capped && share > 0.0 {
        let row: f64 = (0..nw).filter(|&r| r != w.quota_region).map(|r| out[r]).sum();
        let landed = (0..nw)
            .filter(|&r| r != w.quota_region && c.supply_w[r] > 0.0)
            .map(|r| q.landed[good][r])
            .fold(f64::INFINITY, f64::min);
        let prem = if landed.is_finite() && landed > TINY { (price.max(TINY) / landed).ln() } else { 0.0 };
        let open = (1.0 + levers[cfg.core.row_cap_gain] * (prem - levers[cfg.core.row_prem_free]).max(0.0))
            .clamp(1.0, levers[cfg.core.row_cap_mult_max].max(1.0));
        let cap = share * demand * open;
        if row > cap {
            let k = cap / row;
            for (r, x) in out.iter_mut().enumerate() {
                if r != w.quota_region {
                    *x *= k;
                }
            }
        }
    }
    out
}

#[derive(Clone, Debug)]
pub struct PortClearing {
    /// Port units that trade asked for.
    pub demand: f64,
    /// Share of maritime volume shipped: (food, other).
    pub food_ratio: f64,
    pub other_ratio: f64,
}

/// Maritime flows need port units; essential food is handled first (with the waterfall, D-159, every tier-1 import:
/// the fuel survival floor and export feedstocks too). Scales the flows in place.
pub fn clear_port(
    cfg: &CompiledConfig,
    exports: &mut [Vec<f64>],
    imports: &mut [Vec<f64>],
    port_available: f64,
    fuel_prio: f64,
) -> PortClearing {
    let w = &cfg.world;
    let ng = cfg.goods.len();
    // Share of each good's flow that goes first, for (exports, imports).
    let first = |g: usize, flows: &[f64], import: bool| -> f64 {
        if cfg.goods[g].fx_class == 0 {
            return 1.0;
        }
        let units: f64 = flows.iter().sum();
        if import && w.fx.waterfall_on && units > TINY { tier1_units(cfg, g, units, fuel_prio) / units } else { 0.0 }
    };
    let pri: Vec<[f64; 2]> =
        (0..ng).map(|g| [first(g, &exports[g], false), first(g, &imports[g], true)]).collect();
    let units = |flows: &[Vec<f64>], k: usize| -> (f64, f64) {
        let (mut food, mut other) = (0.0, 0.0);
        for (g, by_region) in flows.iter().enumerate() {
            let sea: f64 = by_region.iter().zip(&w.regions).map(|(x, r)| x * r.port_share).sum();
            let u = sea * cfg.goods[g].port_intensity;
            food += u * pri[g][k];
            other += u * (1.0 - pri[g][k]);
        }
        (food, other)
    };
    let (fx_, ox) = units(exports, 0);
    let (fm, om) = units(imports, 1);
    let (food, other) = (fx_ + fm, ox + om);
    let food_ratio = if food > TINY { (port_available / food).min(1.0).max(0.0) } else { 1.0 };
    let left = (port_available - food).max(0.0);
    let other_ratio = if other > TINY { (left / other).min(1.0) } else { 1.0 };
    for (k, flows) in [exports, imports].into_iter().enumerate() {
        for (g, by_region) in flows.iter_mut().enumerate() {
            let rho = pri[g][k] * food_ratio + (1.0 - pri[g][k]) * other_ratio;
            for (x, r) in by_region.iter_mut().zip(&w.regions) {
                // The land part of a region's trade does not pass the port.
                *x *= 1.0 - r.port_share * (1.0 - rho);
            }
        }
    }
    PortClearing { demand: food + other, food_ratio, other_ratio }
}

/// Rupee cost of imports (price, tariff excluded, region freight in) and export earnings of one month's flows.
fn flow_values(cfg: &CompiledConfig, q: &Quote, good: usize, region: usize, imported: f64, exported: f64) -> (f64, f64) {
    let reg = &cfg.world.regions[region];
    let border = q.fx_rate * reg.fx_rel_base * q.region_fx[region] * q.price[good];
    (imported * (border + reg.base_freight), exported * (border - reg.base_freight).max(0.0))
}

/// Milestone 9A (`india.rupee`): the value of the Indian rupee against the world unit, relative to the cutover
/// (June 1966: 0.6347). Indian costs are sticky in Indian rupees, so Indian goods' world-unit prices and the
/// earnings of exports sold in India move with it whenever Kerala's own rate does not follow.
/// Milestone 9D (D-178, `india.border_friction`): the markup India's goods carry over their cutover landed price for
/// border controls (the 1964-66 food zones); 1 for every other region and at the default 0.
pub fn border_friction(cfg: &CompiledConfig, levers: &[f64], region: usize) -> f64 {
    if cfg.world.regions[region].id == "india" {
        1.0 + levers[cfg.core.india_friction].max(0.0)
    } else {
        1.0
    }
}

pub fn region_fx(cfg: &CompiledConfig, levers: &[f64]) -> Vec<f64> {
    let india = levers[cfg.core.india_rupee].max(TINY);
    cfg.world.regions.iter().map(|r| if r.id == "india" { india } else { 1.0 }).collect()
}

/// Milestone 9A (`world.bilateral_clearing_on`): reserves the RBK can spend in convertible currency; a positive
/// rupee-trade clearing balance with the clearing region is not convertible.
pub fn usable_reserves(cfg: &CompiledConfig, ws: &WorldState, reserves: f64) -> f64 {
    let t = &cfg.world.trade;
    match (t.bilateral_clearing_on, t.clearing_signed) {
        // Milestone 9A.5 (D-157): a signed account: what Kerala owes on it is financed by the partner, not paid
        // from convertible reserves (v3's India settlement, V3-50).
        (true, true) => reserves - ws.clearing_bal,
        (true, false) => reserves - ws.clearing_bal.max(0.0),
        _ => reserves,
    }
}

/// Payments abroad that reserves can still cover without crossing the floor (infinite with the floor off).
pub fn fx_headroom(cfg: &CompiledConfig, reserves: f64) -> f64 {
    if cfg.world.fx.hard_floor_on {
        (reserves - cfg.world.fx.fx_hard_floor).max(0.0)
    } else {
        f64::INFINITY
    }
}

/// Milestone 9A.5B (D-159): units of a good's import of `total` that sit in the waterfall's tier 1: all of it for
/// essential food and the named export feedstocks, the fuel survival floor (a share of opening use) for energy.
pub fn tier1_units(cfg: &CompiledConfig, good: usize, total: f64, fuel_prio: f64) -> f64 {
    let g = &cfg.goods[good];
    if g.fx_class == 0 || cfg.world.tier1_good[good] {
        total
    } else if g.energy && fuel_prio > 0.0 {
        // 1963 builds W1 (D-217): with the priority waterfall emergency fuel is a share of the month's need, not of the opening use.
        (fuel_prio * total).clamp(0.0, total)
    } else if g.energy {
        (cfg.world.fx.fuel_survival_floor * g.armington_share0 * g.init_sales).clamp(0.0, total)
    } else {
        0.0
    }
}

/// 1963 builds W1 (D-217): (the share of each fuel import that clears free, the scale on the export-input share that clears
/// free) this month: (0, 1) unless `fx.priority_waterfall_on`.
pub fn priority_terms(cfg: &CompiledConfig, ws: &WorldState, levers: &[f64]) -> (f64, f64) {
    if levers[cfg.core.prio_on] > 0.5 {
        (levers[cfg.core.prio_fuel].clamp(0.0, 1.0), ws.retention_scale.clamp(0.0, 1.0))
    } else {
        (0.0, 1.0)
    }
}

/// 1963 builds W1 (D-217): the licence a class aims at for `months` of cover under the four-tier waterfall. Classes 1 and 2
/// (domestic intermediates and Plan capital goods, tier 3) are throttled linearly between `fx.tier3_zero_months` and
/// `fx.licence_trigger_months` (floor `fx.tier3_floor`); classes 3 and 4 (consumer goods, luxuries and gold, tier 4) fall by a
/// smoothstep from 1 at the trigger to `fx.tier4_floor` at `fx.tier4_floor_months`. The aid consortium's condition
/// (`fx.liberalise_step`) closes that share of the gap to 1.
pub fn priority_target(cfg: &CompiledConfig, levers: &[f64], class: usize, months: f64) -> f64 {
    if class == 0 {
        return 1.0;
    }
    let l = &cfg.core;
    let trigger = levers[l.prio_trigger].max(TINY);
    let base = if class <= 2 {
        let zero = levers[l.prio_t3_zero].min(trigger - 1e-6);
        let floor = levers[l.prio_t3_floor].clamp(0.0, 1.0);
        ((months - zero) / (trigger - zero)).clamp(floor, 1.0)
    } else {
        let m4 = levers[l.prio_t4_months].min(trigger - 1e-6);
        let floor = levers[l.prio_t4_floor].clamp(0.0, 1.0);
        let z = ((months - m4) / (trigger - m4)).clamp(0.0, 1.0);
        floor + (1.0 - floor) * z * z * (3.0 - 2.0 * z)
    };
    if levers[l.cons_on] > 0.5 {
        base + levers[l.liberalise].clamp(0.0, 1.0) * (1.0 - base)
    } else {
        base
    }
}

/// The licence on a good's imports. With the waterfall (D-159) the part that feeds production (`input_share` of its
/// home demand) is licensed as an intermediate whatever the good's class (farm tools are inputs, not consumer goods).
pub fn licence_of(cfg: &CompiledConfig, ws: &WorldState, good: usize, input_share: f64) -> f64 {
    let class = cfg.goods[good].fx_class;
    if cfg.world.fx.waterfall_on && class > 1 {
        let s = input_share.clamp(0.0, 1.0);
        s * ws.licence[1] + (1.0 - s) * ws.licence[class]
    } else {
        ws.licence[class]
    }
}

/// The waterfall tier (1-4) of a good's imports above its tier-1 part, by licence class.
fn class_tier(fx_class: usize) -> usize {
    match fx_class {
        0 => 1,
        1 => 2,
        2 => 3,
        _ => 4,
    }
}

/// Milestone 9A.5B (D-160, `india.rice_settle_share`): the part of this month's rice imports from India settled in
/// rupees (sales to India and central flows; v3's `transfer:india_settlement`, V3-50), Rs lakh at the border. It
/// draws on no convertible reserves: the floor leaves it out and the BoP posts an equal inflow from India.
pub fn india_settled(cfg: &CompiledConfig, q: &Quote, levers: &[f64], imports: &[Vec<f64>]) -> f64 {
    let share = levers[cfg.core.rice_settle].clamp(0.0, 1.0);
    match cfg.world.india_region {
        Some(r) if share > 0.0 => share * flow_values(cfg, q, cfg.world.quota_good, r, imports[cfg.world.quota_good][r], 0.0).0,
        _ => 0.0,
    }
}

/// Milestone 9A.5B (D-159): headroom for a payment made before this month's trade that ranks in waterfall `tier`
/// (2-4): reserves above the floor, less what last month's wanted bills of the tiers ahead of it need beyond last
/// month's export earnings. Plain `fx_headroom` with the waterfall off.
pub fn tier_headroom(cfg: &CompiledConfig, ws: &WorldState, reserves: f64, tier: usize) -> f64 {
    let room = fx_headroom(cfg, reserves);
    if !cfg.world.fx.waterfall_on || !room.is_finite() {
        return room;
    }
    let ahead: f64 = ws.fx_tier_bill[..tier.clamp(1, 4) - 1].iter().sum();
    room.min((room + ws.fx_earned_last - ahead).max(0.0))
}

/// Cuts this month's imports so that reserves plus export earnings less the import bill stay at or above the floor.
/// Without the waterfall essential food is cleared first and the other imports share what is left; with it
/// (`fx.waterfall_on`, D-159) the tiers are funded in order. India rice settled in rupees (D-160) and trade on a signed
/// clearing account are left out. Returns whether anything was cut.
#[allow(clippy::too_many_arguments)]
pub fn apply_fx_floor(
    cfg: &CompiledConfig,
    ws: &mut WorldState,
    q: &Quote,
    levers: &[f64],
    exports: &[Vec<f64>],
    imports: &mut [Vec<f64>],
    input_share: &[f64],
    export_frac: &[f64],
    restock_frac: &[f64],
    reserves: f64,
) -> bool {
    let ng = cfg.goods.len();
    let mut earned = 0.0;
    // Milestone 9A.5 (D-157): trade on a signed clearing account does not draw on convertible reserves.
    let t = &cfg.world.trade;
    let cleared = |r: usize| t.bilateral_clearing_on && t.clearing_signed && cfg.world.regions[r].id == t.clearing_region;
    let settle = levers[cfg.core.rice_settle].clamp(0.0, 1.0);
    // Convertible cost of each good's imports.
    let mut cost = vec![0.0; ng];
    for g in 0..ng {
        for r in 0..cfg.world.regions.len() {
            if cleared(r) {
                continue;
            }
            let (c, fob) = flow_values(cfg, q, g, r, imports[g][r], exports[g][r]);
            earned += fob;
            let settled = if g == cfg.world.quota_good && Some(r) == cfg.world.india_region { settle } else { 0.0 };
            cost[g] += c * (1.0 - settled);
        }
    }
    let waterfall = cfg.world.fx.waterfall_on;
    let (fuel_prio, ring) = priority_terms(cfg, ws, levers);
    let mut linked = 0.0;
    // Shares of each good's import by slot: 0 tier 1a (the FX earners: fuel survival floor, export inputs and
    // feedstocks), 1 tier 1b (essential food), 2 tier 2 (intermediates and any good's input use, D-159), 3 tier 3,
    // 4 tier 4. Without the waterfall: food first, then the rest (slots 1 and 2).
    let mut shares = vec![[0.0; 5]; ng];
    let mut bill = [0.0; 5];
    for g in 0..ng {
        let units: f64 = imports[g].iter().sum();
        if units <= TINY || cost[g] <= 0.0 {
            continue;
        }
        let class = cfg.goods[g].fx_class;
        let sh = &mut shares[g];
        if !waterfall {
            if class == 0 { sh[1] = 1.0 } else { sh[2] = 1.0 }
        } else {
            let earner = if class == 0 && !cfg.world.tier1_good[g] { 0.0 } else { tier1_units(cfg, g, units, fuel_prio) / units };
            let ef = export_frac.get(g).copied().unwrap_or(0.0).clamp(0.0, 1.0);
            linked += cost[g] * ef;
            sh[0] = earner.max(ef * ring);
            // Restocking final-use goods to the target buffer is stock-building: it ranks with machinery (tier 3).
            // Inputs are not: imports land after production, so their stock is next month's plant supply.
            let final_use = 1.0 - input_share.get(g).copied().unwrap_or(0.0).clamp(0.0, 1.0);
            sh[3] = (restock_frac.get(g).copied().unwrap_or(0.0) * final_use).clamp(0.0, 1.0 - sh[0]);
            let rest = 1.0 - sh[0] - sh[3];
            if class == 0 {
                sh[1] = rest;
            } else if class == 1 {
                sh[2] = rest;
            } else {
                sh[2] = rest * input_share.get(g).copied().unwrap_or(0.0).clamp(0.0, 1.0);
                sh[class_tier(class)] += rest - sh[2];
            }
        }
        for k in 0..5 {
            bill[k] += cost[g] * sh[k];
        }
    }
    ws.fx_tier_bill = [bill[0] + bill[1], bill[2], bill[3], bill[4]];
    ws.fx_earned_last = earned;
    // The ring-fence (D-217): next month the export-linked inputs clear free only up to `fx.export_input_retention` of what the
    // exporters earned this month.
    ws.retention_used = if earned > TINY { linked / earned } else { 0.0 };
    ws.retention_scale = if levers[cfg.core.prio_on] > 0.5 && linked > TINY {
        (levers[cfg.core.prio_retention].max(0.0) * earned / linked).min(1.0)
    } else {
        1.0
    };
    if !cfg.world.fx.hard_floor_on {
        return false;
    }
    let mut room = (reserves + earned - cfg.world.fx.fx_hard_floor).max(0.0);
    // A hair inside the headroom, so that rounding cannot take reserves through the floor.
    let share = |bill: f64, room: f64| if bill > room { (room / bill) * (1.0 - 1e-12) } else { 1.0 };
    let mut kept = [1.0; 5];
    // Milestone 9.5 (D-178 fix): food may not take reserves below `food_reserve_floor_months` of the import bill.
    let food_floor = (cfg.world.fx.food_reserve_floor_months.max(0.0) * ws.cif_ema.max(0.0)).min(room);
    for (slot, (k, b)) in kept.iter_mut().zip(bill).enumerate() {
        let avail = if slot == 1 { (room - food_floor).max(0.0) } else { room };
        *k = share(b, avail);
        room = (room - b * *k).max(0.0);
    }
    for (g, by_region) in imports.iter_mut().enumerate() {
        let scale: f64 = (0..5).map(|k| shares[g][k] * kept[k]).sum();
        if shares[g].iter().sum::<f64>() > 0.0 {
            for (r, x) in by_region.iter_mut().enumerate() {
                // Trade that draws on no convertible reserves is not cut: a signed clearing account, settled rice.
                let free = if cleared(r) {
                    1.0
                } else if g == cfg.world.quota_good && Some(r) == cfg.world.india_region {
                    settle
                } else {
                    0.0
                };
                *x *= free + (1.0 - free) * scale;
            }
        }
    }
    kept.iter().any(|k| *k < 1.0)
}

/// The rupee bill of this month's essential food imports.
pub fn food_bill(cfg: &CompiledConfig, q: &Quote, imports: &[Vec<f64>]) -> f64 {
    (0..cfg.goods.len())
        .filter(|&g| cfg.goods[g].fx_class == 0)
        .map(|g| (0..cfg.world.regions.len()).map(|r| flow_values(cfg, q, g, r, imports[g][r], 0.0).0).sum::<f64>())
        .sum()
}

#[derive(Clone, Copy, Debug, Default)]
pub struct Cover {
    pub months: f64,
    pub crisis: bool,
    /// Milestone 7.5: the licence squeeze flag, and the import-weighted mean non-food licence.
    pub squeeze: bool,
    pub mean_licence: f64,
}

/// End of month: the import bill average, reserve cover, next month's licences and any automatic devaluation.
pub fn close(cfg: &CompiledConfig, ws: &mut WorldState, levers: &[f64], exports: &[f64], cif: f64, reserves: f64) -> Cover {
    let f = &cfg.world.fx;
    for (g, x) in exports.iter().enumerate() {
        ws.export_last[g] = *x;
        if ws.export_ref[g] <= TINY {
            ws.export_ref[g] = *x;
        }
    }
    ws.cif_ema = if ws.cif_ema < 0.0 { cif } else { ws.cif_ema + f.cif_ema_alpha * (cif - ws.cif_ema) };
    let months = if ws.cif_ema > TINY { (reserves / ws.cif_ema).min(999.0) } else { 999.0 };
    // Classes lose licences from luxury down (`FxParams::licence_target`). Food holds while reserves last.
    ws.cover_last = months;
    let prio = levers[cfg.core.prio_on] > 0.5;
    for class in 1..FX_CLASSES {
        let target = if prio { priority_target(cfg, levers, class, months) } else { f.licence_target(class, months) };
        ws.licence[class] += f.licence_adjust.clamp(0.0, 1.0) * (target - ws.licence[class]);
    }
    // The squeeze: the non-food classes' licence weighted by their opening import bill (equal weights without one).
    let (mut num, mut den) = (0.0, 0.0);
    for class in 1..FX_CLASSES {
        let w = ws.licence_weights.get(class).copied().filter(|w| *w > TINY).unwrap_or(1.0);
        num += w * ws.licence[class];
        den += w;
    }
    let mean_licence = if den > TINY { num / den } else { 1.0 };
    ws.licence_low_months = if mean_licence < f.licence_halt_thresh { ws.licence_low_months + 1 } else { 0 };
    let squeeze = mean_licence < f.licence_halt_hard || ws.licence_low_months >= f.licence_halt_months.max(1);
    // With the hard floor on, food is rationed by the floor itself, which reads this month's export earnings.
    ws.licence[0] = if f.hard_floor_on || reserves > 0.0 { 1.0 } else { 0.0 };
    let crisis = months < f.cover_halt_months;
    // An automatic devaluation fires at the halt cover (`fx.cover_halt_months`; with the priority waterfall, the crisis trigger).
    let crisis = if prio { months < levers[cfg.core.crisis_months] } else { crisis };
    // With the priority waterfall one automatic step is followed by a year's pause (`fx.auto_devalue_gap_months`), as a 1960s
    // parity change was; without it the step repeats every month the cover stays low (the 9A rule).
    ws.devalue_wait = ws.devalue_wait.saturating_sub(1);
    if crisis && levers[cfg.core.fx_auto_on] > 0.5 && (!prio || ws.devalue_wait == 0) {
        ws.peg_step *= 1.0 + levers[cfg.core.fx_auto_step].max(0.0);
        if prio {
            ws.devalue_wait = levers[cfg.core.devalue_gap].max(0.0).round() as u32;
        }
    }
    Cover { months, crisis, squeeze, mean_licence }
}
