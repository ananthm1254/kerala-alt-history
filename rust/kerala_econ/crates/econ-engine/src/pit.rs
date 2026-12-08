//! 1965 builds A11 (V3-475, D-305): the five-slab progressive personal income tax (the Kerala Income Tax (Reform) Act, 1965; user
//! 2026-12-07, Gemini's Option B). Design: `gemini-narrative/1964-halt-06-resp.md`, add-on sections 2-3.
//!
//! The taxable incomes are the engine's own realised flows, not assumed brackets (user: "wire the real wages and jobs into this"):
//! - private earners: each labour division's employed persons (plant and construction jobs) at the division's annual wage
//!   (12 x `base_wage_rs` x `wage_rel` x the division's wage index), less the employee Provident Fund contribution where the engine
//!   levies it (organised divisions, `finance.pf_formal`), deductible at `tax.pit.pf_deduct_share` up to `tax.pit.pf_cap_share` of
//!   income and `tax.pit.pf_cap_rs` a year;
//! - public employees: the payroll's posts by division (`econ_labour::public_posts`) at public pay (person wage x public premium x the
//!   pay index);
//! - business, property and estate income: each cell's surplus income a household (`tax.pit.hh_persons` persons a household).
//!   With `tax.pit.merge_ait` 0 the landowner class's surplus stays on its own agricultural income tax schedule (the legacy class rate).
//!
//! Within each group income is lognormal with the A11 poverty spreads (`pov.sigma_class0`: worker for plant jobs, middle for educated
//! and public posts, the cell's class for surplus). The expected annual tax a unit is closed form:
//! E[T] = eta x sum_k dr_k [Y Phi(z1_k) - t_k Phi(z2_k)], z2_k = (ln Y - sigma^2/2 - ln t_k)/sigma, z1_k = z2_k + sigma.
//! eta (`tax.pit.compliance`, 0 = calibrated) is set at the first month from `tax.pit.calib_ym` so that the slabs carry
//! `tax.pit.legacy_share` of the legacy flat yield, but never above `tax.pit.eta_max` (1: full compliance); what they cannot carry stays
//! as other direct taxes on the old flat class rates, so the month's total equals the legacy yield (D-305: on the engine's 1962 incomes
//! the slabs at full compliance raise about 2% of it). `tax.pit.sigma_mult` scales the spreads (income is more unequal than the
//! consumption the A11 spreads were fitted to). Employees' tax is spread over the cells by each cell's own slab tax on its wage and public income a
//! household (the incidence shape); surplus tax falls on its own cell. Only `inc.tax` moves the ledger, so stock-flow closure holds.
use econ_config::CompiledConfig;
use econ_types::{cell_dims, EconState, MonthlyOutput, N_CELLS, N_CLS};

const TINY: f64 = 1e-12;
const LAKH: f64 = 1e5;
pub(crate) const N_SLAB: usize = 5;

/// The schedule in force: thresholds (Rs a year) and marginal rates.
pub(crate) struct Schedule {
    pub t: [f64; N_SLAB],
    pub r: [f64; N_SLAB],
}

/// Annual tax a unit with mean taxable income `y` (Rs a year) and log spread `sigma`, by slab, and the share of units above each
/// threshold. Exact for a lognormal: the tax in slab k is r_k (E[(Y - t_k)+] - E[(Y - t_{k+1})+]).
pub(crate) fn slab_tax(y: f64, sigma: f64, s: &Schedule) -> ([f64; N_SLAB], [f64; N_SLAB]) {
    let (mut tax, mut above) = ([0.0; N_SLAB], [0.0; N_SLAB]);
    if y <= TINY {
        return (tax, above);
    }
    let sigma = sigma.max(1e-6);
    let mu = y.ln() - 0.5 * sigma * sigma;
    let mut excess = [0.0; N_SLAB + 1];
    for k in 0..N_SLAB {
        let t = s.t[k].max(TINY);
        let z2 = (mu - t.ln()) / sigma;
        above[k] = econ_households::normal_cdf(z2);
        excess[k] = (y * econ_households::normal_cdf(z2 + sigma) - t * above[k]).max(0.0);
    }
    for k in 0..N_SLAB {
        tax[k] = s.r[k].max(0.0) * (excess[k] - excess[k + 1]).max(0.0);
    }
    (tax, above)
}

fn lv(cfg: &CompiledConfig, levers: &[f64], name: &str, default: f64) -> f64 {
    cfg.lever_id(name).map_or(default, |i| levers[i])
}

/// The schedule from the levers (`tax.pit.t1..t5`, `tax.pit.r1..r5`).
pub(crate) fn schedule(cfg: &CompiledConfig, levers: &[f64]) -> Schedule {
    const T0: [f64; N_SLAB] = [4000.0, 10000.0, 20000.0, 40000.0, 75000.0];
    const R0: [f64; N_SLAB] = [0.06, 0.15, 0.25, 0.35, 0.45];
    let mut s = Schedule { t: T0, r: R0 };
    for k in 0..N_SLAB {
        s.t[k] = lv(cfg, levers, &format!("tax.pit.t{}", k + 1), T0[k]);
        s.r[k] = lv(cfg, levers, &format!("tax.pit.r{}", k + 1), R0[k]);
    }
    s
}

/// Each cell's legacy flat tax (the class rate x `tax.pit_scale` on its earned income), Rs lakh.
pub(crate) fn legacy_cells(cfg: &CompiledConfig, levers: &[f64], parts: &[[f64; 3]]) -> Vec<f64> {
    let scale = levers[cfg.core.pit_scale];
    (0..N_CELLS)
        .map(|i| {
            let earned: f64 = parts[i].iter().sum();
            earned * (cfg.buffer.by_class.pit_rate[cell_dims(i).3] * scale).clamp(0.0, 1.0)
        })
        .collect()
}

/// The month's slab tax: each cell's tax (Rs lakh), or none when the tax is off and not yet in its calibration window. Writes the
/// telemetry into `out` and calibrates `st.b65b.pit_eta`.
pub(crate) fn step(
    cfg: &CompiledConfig,
    st: &mut EconState,
    levers: &[f64],
    parts: &[[f64; 3]],
    labour_on: bool,
    out: &mut MonthlyOutput,
) -> Option<Vec<f64>> {
    let on = lv(cfg, levers, "tax.pit.slab_on", 0.0) > 0.5;
    let ym = f64::from(st.year) * 100.0 + f64::from(st.month);
    let calib_ym = lv(cfg, levers, "tax.pit.calib_ym", 196412.0);
    if !on && ym + 0.5 < calib_ym {
        return None;
    }
    let s = schedule(cfg, levers);
    let sig = &cfg.households.pov.sigma_class0;
    let b = &cfg.buffer;
    let scale = levers[cfg.core.pit_scale];
    let merge_ait = lv(cfg, levers, "tax.pit.merge_ait", 0.0) > 0.5;
    let hh_size = lv(cfg, levers, "tax.pit.hh_persons", 5.6).max(1.0);
    let ded_share = lv(cfg, levers, "tax.pit.pf_deduct_share", 1.0).clamp(0.0, 1.0);
    let cap_share = lv(cfg, levers, "tax.pit.pf_cap_share", 0.15).max(0.0);
    let cap_rs = lv(cfg, levers, "tax.pit.pf_cap_rs", 4500.0).max(0.0);
    let smult = lv(cfg, levers, "tax.pit.sigma_mult", 1.0).max(0.05);
    let c = &cfg.core;
    let pf_ee = if levers[c.pf_formal] > 0.5 && levers[c.pf_is_debt] > 0.5 && levers[c.plan_ledger] > 0.5 {
        0.5 * levers[c.pf_rate].clamp(0.0, 0.5)
    } else {
        0.0
    };

    // The legacy flat yield, and the agricultural income tax kept on its own schedule.
    let (mut legacy, mut ait, mut flat) = (0.0, vec![0.0; N_CELLS], vec![0.0; N_CELLS]);
    for i in 0..N_CELLS {
        let k = cell_dims(i).3;
        let rate = (b.by_class.pit_rate[k] * scale).clamp(0.0, 1.0);
        legacy += parts[i].iter().sum::<f64>() * rate;
        if !merge_ait && k == 0 {
            ait[i] = parts[i][1] * rate;
        }
        // The cell's legacy flat tax outside the agricultural schedule: what the residue of other direct taxes is levied on.
        flat[i] = parts[i].iter().sum::<f64>() * rate - ait[i];
    }
    let ait_total: f64 = ait.iter().sum();

    // Raw (eta = 1) slab tax, Rs lakh a month, with taxpayers (units) and tax by slab.
    let (mut n_slab, mut t_slab) = ([0.0; N_SLAB], [0.0; N_SLAB]);
    let mut groups = [0.0; 6]; // taxpayers above t1, then tax, for: private earners, public posts, surplus
    let mut add = |n: f64, y: f64, sigma: f64, g: usize, n_slab: &mut [f64; N_SLAB], t_slab: &mut [f64; N_SLAB]| -> f64 {
        if n <= TINY || y <= TINY {
            return 0.0;
        }
        let (tax, above) = slab_tax(y, sigma * smult, &s);
        let mut tot = 0.0;
        for k in 0..N_SLAB {
            let next = if k + 1 < N_SLAB { above[k + 1] } else { 0.0 };
            n_slab[k] += n * (above[k] - next).max(0.0);
            let x = n * tax[k] / 12.0 / LAKH;
            t_slab[k] += x;
            tot += x;
        }
        groups[g] += n * above[0];
        groups[3 + g] += tot;
        tot
    };
    // Employees.
    let ls = &st.labour;
    let nk = cfg.labour.divisions.len();
    let mut emp_raw = 0.0;
    let by_div = labour_on && ls.emp_formal.len() == nk && ls.emp_public.len() == nk && ls.wage.len() == nk;
    if by_div {
        let p = &cfg.labour.p;
        for (k, d) in cfg.labour.divisions.iter().enumerate() {
            let w_idx = ls.wage[k].max(0.0);
            let jobs = ls.emp_formal[k].max(0.0) + ls.emp_construction.get(k).copied().unwrap_or(0.0).max(0.0);
            let y = 12.0 * p.base_wage_rs * d.wage_rel * w_idx;
            let ded = if econ_labour::informal_work(&d.id) { 0.0 } else { (pf_ee * ded_share).min(cap_share) };
            let y_tax = y - (ded * y).min(cap_rs);
            let sigma = if d.educated { sig[4] } else { sig[3] };
            emp_raw += add(jobs, y_tax, sigma, 0, &mut n_slab, &mut t_slab);
            let y_pub = 12.0 * p.base_wage_rs * d.wage_rel * p.public_wage_premium * st.fiscal.pay_index.max(TINY);
            emp_raw += add(ls.emp_public[k].max(0.0), y_pub, sig[4], 1, &mut n_slab, &mut t_slab);
        }
    }
    // Incidence shape over the cells (and the employees' tax itself when the labour module is off): the cell's slab tax on its wage
    // and public income a household.
    let mut shape = vec![0.0; N_CELLS];
    let mut surplus_raw = vec![0.0; N_CELLS];
    for i in 0..N_CELLS {
        let k = cell_dims(i).3;
        let hh = st.hh_persons[i].max(0.0) / hh_size;
        if hh <= TINY {
            continue;
        }
        let wp = parts[i][0] + parts[i][2];
        let (tax, _) = slab_tax(12.0 * wp * LAKH / hh, sig[k] * smult, &s);
        shape[i] = hh * tax.iter().sum::<f64>() / 12.0 / LAKH;
        if !by_div {
            emp_raw += add(hh, 12.0 * wp * LAKH / hh, sig[k], 0, &mut n_slab, &mut t_slab);
        }
        if merge_ait || k != 0 {
            surplus_raw[i] = add(hh, 12.0 * parts[i][1] * LAKH / hh, sig[k], 2, &mut n_slab, &mut t_slab);
        }
    }
    let raw = emp_raw + surplus_raw.iter().sum::<f64>();

    // Calibration, once, at the first month from calib_ym (or the first month on): the slabs take over `tax.pit.legacy_share` of the
    // legacy flat yield outside the agricultural schedule, at a compliance eta no higher than `tax.pit.eta_max`; what they cannot carry
    // stays as a residue of other direct taxes on the old flat class rates (`pit_resid`, a share of those rates). The month's total
    // is then exactly the legacy yield.
    let l_flat = (legacy - ait_total).max(0.0);
    if st.b65b.pit_cal < 0.5 && (ym + 0.5 >= calib_ym || on) {
        let target = lv(cfg, levers, "tax.pit.legacy_share", 1.0).clamp(0.0, 1.0) * l_flat;
        let eta_max = lv(cfg, levers, "tax.pit.eta_max", 1.0).max(0.0);
        st.b65b.pit_eta = if raw > TINY { (target / raw).min(eta_max) } else { 0.0 };
        st.b65b.pit_resid = if l_flat > TINY { ((l_flat - st.b65b.pit_eta * raw) / l_flat).max(0.0) } else { 0.0 };
        st.b65b.pit_cal = 1.0;
    }
    let fixed = lv(cfg, levers, "tax.pit.compliance", 0.0);
    let eta = if fixed > 0.0 { fixed } else { st.b65b.pit_eta };
    let resid = st.b65b.pit_resid;

    // Cell taxes.
    let shape_tot: f64 = shape.iter().sum();
    let wp_tot: f64 = parts.iter().map(|p| p[0] + p[2]).sum();
    let mut cell = vec![0.0; N_CELLS];
    for i in 0..N_CELLS {
        let w = if shape_tot > TINY { shape[i] / shape_tot } else if wp_tot > TINY { (parts[i][0] + parts[i][2]) / wp_tot } else { 0.0 };
        let earned: f64 = parts[i].iter().sum();
        cell[i] = (eta * (emp_raw * w + surplus_raw[i]) + ait[i] + resid * flat[i]).clamp(0.0, earned.max(0.0));
    }
    // Telemetry.
    let total: f64 = cell.iter().sum();
    out.pit_on = if on { 1.0 } else { 0.0 };
    out.pit_eta = eta;
    out.pit_yield = eta * raw;
    out.pit_other_direct = resid * flat.iter().sum::<f64>();
    out.pit_hh_tax = total;
    out.pit_legacy_yield = legacy;
    out.pit_ait = ait_total;
    out.pit_taxpayers = groups[0] + groups[1] + groups[2];
    out.pit_taxpayers_by_group = groups[..3].to_vec();
    out.pit_tax_by_group = groups[3..].iter().map(|x| x * eta).collect();
    out.pit_slab_units = n_slab.to_vec();
    out.pit_slab_tax = t_slab.iter().map(|x| x * eta).collect();
    let mut by_cls = vec![[0.0; 2]; N_CLS];
    for i in 0..N_CELLS {
        let k = cell_dims(i).3;
        by_cls[k][0] += cell[i];
        by_cls[k][1] += parts[i].iter().sum::<f64>();
    }
    out.pit_eff_rate_by_class = by_cls.iter().map(|x| if x[1] > TINY { x[0] / x[1] } else { 0.0 }).collect();
    on.then_some(cell)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn opt_b() -> Schedule {
        Schedule { t: [4000.0, 10000.0, 20000.0, 40000.0, 75000.0], r: [0.06, 0.15, 0.25, 0.35, 0.45] }
    }

    #[test]
    fn closed_form_matches_point_schedule_at_small_sigma() {
        // Gemini's table, Option B: Rs 15,000 pays 1,110; Rs 100,000 pays 30,360 (gross, before the PF deduction).
        let s = opt_b();
        for (y, want) in [(15000.0, 1110.0), (100000.0, 30360.0), (4000.0, 0.0), (6000.0, 120.0)] {
            let (t, _) = slab_tax(y, 1e-4, &s);
            let got: f64 = t.iter().sum();
            assert!((got - want).abs() < 15.0, "y {y}: {got} vs {want}");
        }
    }

    #[test]
    fn closed_form_matches_monte_carlo() {
        let s = opt_b();
        let (y, sigma) = (9000.0_f64, 0.6_f64);
        let (t, above) = slab_tax(y, sigma, &s);
        let mu = y.ln() - 0.5 * sigma * sigma;
        // Deterministic quadrature over the standard normal.
        let (mut mc, mut a, mut wsum) = (0.0, 0.0, 0.0);
        let n = 20000;
        for j in 0..n {
            let z = -8.0 + 16.0 * (j as f64 + 0.5) / n as f64;
            let w = (-0.5 * z * z).exp();
            let inc = (mu + sigma * z).exp();
            let mut tax = 0.0;
            for k in 0..N_SLAB {
                let hi = if k + 1 < N_SLAB { s.t[k + 1] } else { f64::INFINITY };
                tax += s.r[k] * (inc.min(hi) - s.t[k]).max(0.0);
            }
            mc += w * tax;
            a += w * f64::from(u8::from(inc > s.t[0]));
            wsum += w;
        }
        let got: f64 = t.iter().sum();
        assert!((got - mc / wsum).abs() / (mc / wsum) < 1e-3, "{got} vs {}", mc / wsum);
        assert!((above[0] - a / wsum).abs() < 1e-3);
    }

    #[test]
    fn bracket_creep_raises_buoyancy() {
        let s = opt_b();
        let t0: f64 = slab_tax(5000.0, 0.48, &s).0.iter().sum();
        let t1: f64 = slab_tax(5500.0, 0.48, &s).0.iter().sum();
        // Incomes up 10%: tax up by much more (buoyancy above 1).
        assert!((t1 / t0 - 1.0) / 0.1 > 1.3);
    }
}
