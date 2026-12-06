//! D46 (D-231): export-led investment. Once a month, before the book's orders are made, `update` prices each open book line's export
//! margin and the pull it exerts on investment, moves the market-access ceiling A[r] (grows with a track record, atrophies without), takes
//! the export-pulled plant's cohorts into service and finds the lines that want a pioneer plant. `capital::invest` and
//! `capital::foreign_investment` read the results from `EconState.xinv`. Everything is behind `export.inv_on` (and the order book).
use econ_config::CompiledConfig;
use econ_firms as firms;
use econ_types::*;
use econ_world as world;

const TINY: f64 = 1e-12;

/// The line's pioneer plant size, units a month: `export.pioneer_units` or, at 0, `export.pioneer_capex_lakh` over the book value of a unit.
pub fn pioneer_units(cfg: &CompiledConfig, levers: &[f64], r: usize) -> f64 {
    let u = levers[cfg.core.xi_units];
    if u > 0.0 {
        u
    } else {
        levers[cfg.core.xi_capex].max(0.0) / firms::capital_per_unit(cfg, r).max(TINY)
    }
}

/// Access-ceiling growth a year of a book recipe's group before the fill ramp (cashew and coir: price makers, none).
fn access_growth(cfg: &CompiledConfig, levers: &[f64], group: usize) -> f64 {
    match group {
        2 => levers[cfg.core.xi_ag_prawn],
        3 => levers[cfg.core.xi_ag_light],
        _ => 0.0,
    }
}

/// Plant in every company's pipeline for the recipe, plus projects queued but not yet ordered (real units).
pub fn pipeline(cfg: &CompiledConfig, st: &EconState, r: usize) -> f64 {
    let piped: f64 = st.finance.companies.iter().flat_map(|c| &c.facilities).filter(|f| f.recipe == r).map(|f| f.wip.iter().sum::<f64>()).sum();
    let cpu = firms::capital_per_unit(cfg, r).max(TINY);
    let queued: f64 = st.finance.pending.iter().filter(|p| p.recipe == r).map(|p| p.capex / st.cpi.max(TINY) / cpu).sum();
    piped + queued
}

/// One month's update. `unit_cost` is the book's unit cost by recipe (live: the recipe at last month's input prices and the current wage,
/// which the production stage computes for every recipe, producing or not), `real_rate` the lending rate less expected inflation.
pub fn update(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64], q: &world::Quote, unit_cost: &[f64], real_rate: f64) {
    let nr = cfg.recipes.len();
    st.xinv.pioneers_now = 0.0;
    st.xinv.pull_capex_now = 0.0;
    if !world::xinv_on(cfg, st, levers) {
        return;
    }
    {
        let x = &mut st.xinv;
        if x.access.len() != nr {
            x.access = vec![0.0; nr];
            x.last_pioneer = vec![-1; nr];
            x.fill = vec![0.0; nr];
            x.low_months = vec![0; nr];
            x.kx = vec![0.0; nr];
            x.fdi_fail = vec![0; nr];
        }
        if x.xw.len() != nr {
            x.xw = vec![0.0; nr];
            x.xv = vec![0.0; nr];
        }
        x.cand = vec![false; nr];
        x.pnet = vec![0.0; nr];
        x.xmargin = vec![0.0; nr];
        x.profit_x = vec![0.0; nr];
        x.pull = vec![0.0; nr];
        x.gap = vec![0.0; nr];
        x.pioneer = vec![false; nr];
    }
    let now = st.month_idx as i32;
    // The export-pulled plant that came on stream, and the wear of what stands (kx cannot pass the plant added since the baseline).
    let mut due = Vec::new();
    st.xinv.xpipe.retain(|&(r, d, u)| {
        if d <= now {
            due.push((r as usize, u));
            false
        } else {
            true
        }
    });
    for (r, u) in due {
        st.xinv.kx[r] += u;
    }
    for r in 0..nr {
        let dk = (st.rec_capacity[r] - st.book.cap0[r]).max(0.0);
        let kx = st.xinv.kx[r] * (1.0 - cfg.recipes[r].dep_annual / 12.0);
        st.xinv.kx[r] = kx.clamp(0.0, dk);
    }
    let f = &cfg.firms;
    let l = &cfg.core;
    let u_t = f.target_utilisation;
    let u0 = cfg.world.trade.export_order_u0;
    let chi_i = levers[l.xi_chi].clamp(0.05, 1.0);
    let premium = f.risk_premium + levers[l.xi_risk];
    let hurdle = levers[l.xi_hurdle];
    let gate = world::book_gate(cfg, st, levers);
    for r in 0..nr {
        let Some((chi, group)) = world::book_row(cfg, levers, r) else { continue };
        if !st.unlocked.contains(&r) {
            continue;
        }
        let rec = &cfg.recipes[r];
        let g = rec.output;
        let cpu = firms::capital_per_unit(cfg, r).max(TINY);
        // Parity with the home profit (`firms::desired`): margin x 12 x utilisation over the book value of a unit.
        let uc = if unit_cost[r] > TINY { unit_cost[r] } else { cfg.goods[g].base_price / (1.0 + rec.markup) };
        let pnet = q.export_net[g];
        let xmargin = pnet - uc;
        let profit_x = xmargin * 12.0 * u_t / cpu;
        let pull = levers[l.xi_alpha].max(0.0) * f.alpha_profit * (profit_x - real_rate - premium);
        let taker = world::is_taker(cfg, g);
        let k = st.rec_capacity[r];
        let dk = (k - st.book.cap0[r]).max(0.0);
        let kx = st.xinv.kx[r].min(dk);
        let kexp_now = chi * (dk - kx) + chi_i * kx;
        let pu = pioneer_units(cfg, levers, r);
        let piped = pipeline(cfg, st, r);
        let clears = profit_x > real_rate + premium + hurdle;
        let floor = chi_i * pu * u0;
        // The access ceiling (price takers only).
        if taker {
            if st.xinv.access[r] <= 0.0 {
                if (k > TINY && clears) || kexp_now > TINY {
                    st.xinv.access[r] = floor.max(kexp_now * u0);
                    st.xinv.low_months[r] = 0;
                }
            } else {
                let fill = st.xinv.fill[r];
                let geff = access_growth(cfg, levers, group) * ((fill - 0.60) / 0.30).clamp(0.0, 1.0);
                st.xinv.access[r] *= 1.0 + geff / 12.0;
                if st.xinv.low_months[r] >= 6 {
                    st.xinv.access[r] = (st.xinv.access[r] * (1.0 - levers[l.xi_decay].max(0.0) / 12.0)).max(floor);
                }
            }
        }
        // The plant wanted: for a price taker the access ceiling projected over the build time at the growth the track record earns, on
        // incremental capacity at the export orientation; for a price maker its world price alone limits it (the cap below).
        let monthly_cap = {
            let c = k * levers[l.xi_maxg].max(0.0) / 12.0;
            if levers[l.xi_floor] > 0.5 && k < 2.5 * pu { c.max(pu / 12.0) } else { c }
        };
        let gap = if k <= TINY {
            0.0
        } else if taker {
            let a = st.xinv.access[r];
            if a <= 0.0 {
                0.0
            } else {
                let geff = access_growth(cfg, levers, group) * ((st.xinv.fill[r] - 0.60) / 0.30).clamp(0.0, 1.0);
                let a_proj = a * (1.0 + geff).powf(rec.build_months as f64 / 12.0);
                ((a_proj / u_t.max(TINY) - kexp_now - chi_i * piped) / chi_i).clamp(0.0, monthly_cap)
            }
        } else {
            monthly_cap
        };
        let pioneer = k <= TINY
            && piped <= TINY
            && clears
            && (st.xinv.last_pioneer[r] < 0 || (now - st.xinv.last_pioneer[r]) as f64 >= levers[l.xi_gap_m]);
        let x = &mut st.xinv;
        x.cand[r] = true;
        x.pnet[r] = pnet;
        x.xmargin[r] = xmargin;
        x.profit_x[r] = profit_x;
        x.pull[r] = pull;
        x.gap[r] = gap;
        x.pioneer[r] = pioneer;
    }
    // This month's fill: the book's offer before the ceiling over the ceiling (read by next month's growth and atrophy).
    for r in 0..nr {
        if !st.xinv.cand[r] {
            continue;
        }
        let a = st.xinv.access[r];
        let Some(row) = world::book_row(cfg, levers, r) else { continue };
        if a <= 0.0 || st.book.active_since[r] < 0 {
            st.xinv.fill[r] = 0.0;
            continue;
        }
        let (_, uncapped) = world::book_orders_split(cfg, st, levers, q, unit_cost, r, row, gate);
        let fill = (uncapped / a).clamp(0.0, 1.0);
        st.xinv.fill[r] = fill;
        st.xinv.low_months[r] = if fill < 0.25 { st.xinv.low_months[r] + 1 } else { 0 };
    }
}

/// Records export-pulled plant ordered: `units` (real, of the recipe's own plant) ready `months` from now.
pub fn note_units(st: &mut EconState, recipe: usize, units: f64, months: usize) {
    if units > TINY && !st.xinv.kx.is_empty() {
        st.xinv.xpipe.push((recipe as u32, st.month_idx as i32 + months.max(1) as i32, units));
    }
}

/// A project of the recipe starts as construction (`works_on`): `real` Rs lakh at cutover prices, `xfrac` of it export-pulled.
pub fn note_start(st: &mut EconState, recipe: usize, real: f64, xfrac: f64) {
    if st.xinv.xv.len() > recipe {
        st.xinv.xv[recipe] += real;
        st.xinv.xw[recipe] += real * xfrac;
    }
}

/// A construction project of the recipe finished with `real` Rs lakh of plant: its export-pulled share (the recipe's `xw / xv` of what is
/// under construction) joins the cohorts that come on stream with the plant, next month.
pub fn note_finished(cfg: &CompiledConfig, st: &mut EconState, recipe: usize, real: f64) {
    if st.xinv.xv.len() <= recipe {
        return;
    }
    let (xw, xv) = (st.xinv.xw[recipe], st.xinv.xv[recipe]);
    let share = if xv > TINY { (xw / xv.max(real)).clamp(0.0, 1.0) } else { 0.0 };
    st.xinv.xv[recipe] = (xv - real).max(0.0);
    st.xinv.xw[recipe] = (xw - real * share).max(0.0);
    note_units(st, recipe, real / firms::capital_per_unit(cfg, recipe).max(TINY) * share, 1);
}

/// D48 (D-235, `tfp.learn_on`): the experience anchor of a line, six months of one pioneer plant's output at normal utilisation
/// (Neon, `neon-answers-1.md` 1.1), or of its baseline plant if larger.
fn learn_q0(cfg: &CompiledConfig, st: &EconState, levers: &[f64], r: usize) -> f64 {
    6.0 * cfg.firms.target_utilisation * st.book.cap0.get(r).copied().unwrap_or(0.0).max(pioneer_units(cfg, levers, r)).max(TINY)
}

/// D48 (D-235): adds the month's output of each export line to its experience (after production).
pub fn learning_note(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64]) {
    if levers[cfg.core.learn_on] < 0.5 {
        return;
    }
    let nr = cfg.recipes.len();
    if st.learn_q.len() != nr {
        st.learn_q = vec![0.0; nr];
    }
    for r in 0..nr {
        if world::book_row(cfg, levers, r).is_some() {
            st.learn_q[r] += st.rec_output[r].max(0.0);
        }
    }
}

/// D48 (D-235, `tfp.learn_on`): the learning curve of each export (book) line, Wright's law on cumulative output: a level factor on its
/// labour productivity `((Q0 + Q) / Q0)^(-log2 tfp.learn_progress)`, capped at `tfp.learn_cap`; Q its output since the lever came on.
pub fn learning_level(cfg: &CompiledConfig, st: &EconState, levers: &[f64], tfp: &mut [f64]) {
    let l = &cfg.core;
    if levers[l.learn_on] < 0.5 || st.learn_q.len() != cfg.recipes.len() {
        return;
    }
    let b = -levers[l.learn_pr].clamp(0.5, 1.0).log2();
    let cap = levers[l.learn_cap].max(1.0);
    for r in 0..cfg.recipes.len() {
        if st.learn_q[r] > 0.0 && world::book_row(cfg, levers, r).is_some() {
            let q0 = learn_q0(cfg, st, levers, r);
            tfp[r] *= ((q0 + st.learn_q[r]) / q0).powf(b).min(cap);
        }
    }
}

/// D-248 (`tfp.trade_scale`): trade and transport (legacy sector 9) grow more productive as the economy's goods volume grows: (V/V0) to
/// the elasticity, at most (1 + cap) to the years since the opening. V is last month's output of the goods sectors (legacy 0-8) at base
/// prices; V0 the same at the 1962 opening (each recipe's opening capacity at the opening utilisation; supply-led recipes at capacity).
pub fn trade_scale_level(cfg: &CompiledConfig, st: &EconState, levers: &[f64], tfp: &mut [f64]) {
    let e = levers[cfg.core.trade_scale];
    if e <= 0.0 {
        return;
    }
    let legacy = |r: &econ_config::Recipe| cfg.sectors[cfg.goods[r.output].sector.ix()].legacy;
    let (mut v, mut v0) = (0.0, 0.0);
    for (i, r) in cfg.recipes.iter().enumerate() {
        if legacy(r) > 8 {
            continue;
        }
        let p = cfg.goods[r.output].base_price;
        v += st.rec_output[i] * p;
        let u0 = if r.mode == econ_config::Mode::SupplyLed { 1.0 } else { cfg.engine.init_utilisation };
        v0 += r.init_capacity * u0 * p;
    }
    if v0 <= TINY || v <= TINY {
        return;
    }
    let years = st.month_idx as f64 / 12.0;
    let m = (v / v0).powf(e).min((1.0 + levers[cfg.core.trade_scale_cap].max(0.0)).powf(years)).max(1.0);
    for (i, r) in cfg.recipes.iter().enumerate() {
        if legacy(r) == 9 {
            tfp[i] *= m;
        }
    }
}
