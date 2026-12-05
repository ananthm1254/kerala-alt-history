//! 1963 builds W2 (V3-330, D-219): the Plan's project ledger (`plan.ledger_on`). The design's `econ-plan` module, kept inside the
//! engine crate. The Plan is stated as a share of GDP or as rupees (`plan.mode`); its money is allocated over nine project classes
//! (`plan.alloc.<class>`). Each month a class's share of the outlay splits into the part that builds (`quality / overrun`) and the
//! part lost to cost escalation and leakage, which is ordinary Plan demand. The building part is a Treasury grant to the state
//! operator of the class's recipe and starts a plant project there (`PendingProject`, gestation = the class's months), so the
//! existing capital machinery pays it, orders construction and imported machinery and commissions the capacity. Classes without a
//! recipe (irrigation, roads, schools, hospitals) are ordinary Plan works. Every class also keeps a ledger cohort that
//! commissions physical stock (MW, irrigated ha, road km, port kt, seats, beds) when its gestation ends.
//! Financing (design 1.4): tax and the Provident Fund first (`finance.pf_rate`), the banks' bond room, external credit, and the
//! Reserve Bank's monetisation within `plan.monetise_cap_gdp`: beyond it admissions slow (`rho_fin`).
use econ_config::CompiledConfig;
use econ_types::*;

use crate::capital::Month;

const TINY: f64 = 1e-12;

/// One project class: (id, ICOR, gestation months, base overrun, FX share, depreciation a year, recipes it builds, unit cost
/// Rs lakh per physical unit (1962 prices, ESTIMATE), unit). Design table 1.3 [SOURCED / ESTIMATE as there].
pub const CLASSES: [(&str, f64, f64, f64, f64, f64, &[&str], f64); 9] = [
    ("power_hydro", 6.2, 60.0, 1.35, 0.40, 0.025, &["grid_dist_industrial"], 25.0),            // MW
    ("power_thermal", 4.0, 24.0, 1.15, 0.45, 0.040, &["grid_dist_industrial"], 12.0),         // MW
    ("irrigation", 3.6, 36.0, 1.25, 0.05, 0.030, &[], 0.04),                                  // hectares
    ("roads_transport", 4.8, 30.0, 1.20, 0.08, 0.040, &[], 1.5),                              // surfaced km
    ("ports", 5.4, 36.0, 1.25, 0.35, 0.030, &["port_cochin_ops"], 0.45),                      // kt a year
    ("fertiliser_chem", 4.8, 36.0, 1.30, 0.42, 0.050, &["fact_fertiliser_chem"], 0.0),
    ("public_factories", 3.4, 24.0, 1.20, 0.32, 0.060, &["telk_transformers", "rubber_tyre_plant", "walayar_cement_kiln", "metal_fab_workshop"], 0.0),
    ("schools", 2.0, 18.0, 1.10, 0.03, 0.025, &[], 0.06),                                     // seats
    ("hospitals", 2.5, 24.0, 1.12, 0.10, 0.030, &[], 0.25),                                   // beds
];
pub const N_CLASS: usize = 9;

/// The per-class lever names (`plan.alloc.<class>`), in `CLASSES` order.
pub fn alloc_lever(i: usize) -> String {
    format!("plan.alloc.{}", CLASSES[i].0)
}

fn nominal_gdp_year(st: &EconState) -> f64 {
    12.0 * st.fiscal.nominal_gdp.max(0.0)
}

/// Plan outlay this month before the financing throttle, Rs lakh.
pub(crate) fn budget(cfg: &CompiledConfig, st: &EconState, levers: &[f64]) -> f64 {
    let l = &cfg.core;
    let scale = levers[l.plan_scale].max(0.0);
    let b = if levers[l.plan_mode] < 0.5 {
        levers[l.plan_share].max(0.0) * st.fiscal.nominal_gdp.max(0.0)
    } else {
        // rupees: Rs crore of 1962 over five years, phased by Plan year, at the price level (the consumer index stands in
        // for the capital-goods deflator).
        let years = ((st.month_idx as f64 - levers[l.plan_start]) / 12.0).floor().max(0.0) as usize;
        let phase = levers[l.plan_phase[years.min(4)]];
        levers[l.plan_envelope].max(0.0) * 100.0 * st.cpi.max(TINY) * phase / 12.0
    };
    b * scale
}

/// Overrun factor and the building share this month: (overrun, share that builds).
fn overrun(cfg: &CompiledConfig, st: &EconState, levers: &[f64], class: usize) -> (f64, f64) {
    let l = &cfg.core;
    let delay = 1.0 - st.world.licence[2].clamp(0.0, 1.0);
    let w = CLASSES[class].3 * levers[l.plan_overrun].max(0.1) * (1.0 + levers[l.plan_delay_gamma].max(0.0) * delay);
    (w, (levers[l.plan_quality] / w).clamp(0.0, 1.0))
}

/// The month's Plan: returns (total outlay, ordinary purchases), starts the building part as projects and records cohorts.
pub(crate) fn step(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64], m: &mut Month) -> (f64, f64) {
    let l = &cfg.core;
    let gdp = st.fiscal.nominal_gdp.max(0.0);
    let mut b = budget(cfg, st, levers);
    // Financing closure: the Reserve Bank's monetisation (last month's) against its ceiling. Over it, admissions slow.
    let cap = levers[l.plan_mon_cap].max(0.0) * gdp;
    let mon = st.plan.mon_ema;
    let rho_fin = if mon > cap && b > TINY { (1.0 - (mon - cap) / b).clamp(levers[l.plan_rho_min].clamp(0.0, 1.0), 1.0) } else { 1.0 };
    b *= rho_fin;
    st.plan.rho_fin = rho_fin;
    // FX room: new starts follow the licence on capital goods.
    let rho_fx = st.world.licence[2].clamp(levers[l.plan_rho_min].clamp(0.0, 1.0), 1.0);
    let alloc: Vec<f64> = (0..N_CLASS).map(|i| levers[l.plan_alloc[i]].max(0.0)).collect();
    let total: f64 = alloc.iter().sum::<f64>().max(TINY);
    let (mut grants, mut effective) = (0.0, 0.0);
    let now = st.month_idx as i32;
    let (_, term_rate) = econ_finance::lending_rates(cfg, levers, 0.0);
    for i in 0..N_CLASS {
        let spend = b * alloc[i] / total;
        if spend <= TINY {
            continue;
        }
        let (_, build_share) = overrun(cfg, st, levers, i);
        let tau = (CLASSES[i].2 * levers[l.plan_gest].max(0.1)).round().max(1.0);
        // The recipe's operator: the company with the largest state share that runs or may expand a recipe of the class.
        let target = CLASSES[i].6.iter().find_map(|name| {
            let r = cfg.recipes.iter().position(|x| x.id == *name)?;
            st.finance
                .companies
                .iter()
                .enumerate()
                .filter(|(_, c)| c.facilities.iter().any(|x| x.recipe == r) || c.can_expand.contains(&r))
                .max_by(|a, b| a.1.ownership[0].total_cmp(&b.1.ownership[0]))
                .map(|x| (x.0, r))
        });
        let started = match target {
            Some((k, r)) => {
                // Rotating over the class's recipes (public factories): the month picks one by index.
                let list = CLASSES[i].6;
                let pick = list.get(st.month_idx as usize % list.len()).and_then(|n| cfg.recipes.iter().position(|x| x.id == *n));
                let (k, r) = match pick.and_then(|pr| {
                    st.finance
                        .companies
                        .iter()
                        .enumerate()
                        .filter(|(_, c)| c.facilities.iter().any(|x| x.recipe == pr) || c.can_expand.contains(&pr))
                        .max_by(|a, b| a.1.ownership[0].total_cmp(&b.1.ownership[0]))
                        .map(|x| (x.0, pr))
                }) {
                    Some(x) => x,
                    None => (k, r),
                };
                let capex = spend * build_share * rho_fx;
                let own = econ_firms::own_funds(cfg, &st.finance.companies[k], term_rate);
                let grant = (capex - own).max(0.0);
                if grant > 0.0 {
                    st.ledger.transfer(Institution::Gov, Institution::Firm, Instrument::Dep, grant);
                    st.finance.companies[k].deposits += grant;
                    m.gov_grants += grant;
                    grants += grant;
                }
                st.finance.pending.push(PendingProject { company: k, recipe: r, capex, build_months: tau as usize, taluk: None });
                capex
            }
            None => spend * build_share * rho_fx,
        };
        effective += started;
        // The cohort: real capital that will commission when the gestation ends.
        st.plan.cohorts.push(PlanCohort { due: now + tau as i32, class: i as u8, k_real: started / st.cpi.max(TINY) });
        st.plan.spent_cum[i] += spend;
        st.plan.started_cum[i] += started;
    }
    // Commissioning: cohorts whose gestation has ended add to the physical stocks.
    let mut keep = Vec::with_capacity(st.plan.cohorts.len());
    for c in std::mem::take(&mut st.plan.cohorts) {
        if c.due <= now {
            let i = c.class as usize;
            let units = if CLASSES[i].7 > 0.0 { c.k_real / CLASSES[i].7 } else { 0.0 };
            st.plan.stock[i] += units;
            st.plan.commissioned_real[i] += c.k_real;
        } else {
            keep.push(c);
        }
    }
    st.plan.cohorts = keep;
    m.plan_project_grants = grants;
    m.plan_effective = effective;
    (b, (b - grants).max(0.0))
}

/// The Provident Fund (`finance.pf_rate`): a payroll contribution taken from households' disposable income as a direct tax is (so it
/// cuts their spending, not their deposits), held by the Treasury, with a memo balance that earns `finance.pf_interest`, paid into
/// the households' deposits. Called on the month's income before the direct tax moves.
pub(crate) fn provident_fund(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64], inc: &mut econ_households::Income, m: &mut Month) {
    let l = &cfg.core;
    let rate = levers[l.pf_rate].clamp(0.0, 0.5);
    let total: f64 = inc.disposable.iter().sum();
    let x = (rate * inc.by_source[0].max(0.0)).min(0.5 * total.max(0.0));
    if x > 0.0 && total > TINY {
        for d in inc.disposable.iter_mut() {
            *d -= x * *d / total;
        }
        inc.tax += x;
        st.plan.pf_fund += x;
    }
    let interest = levers[l.pf_interest].max(0.0) / 12.0 * st.plan.pf_fund;
    if interest > 0.0 {
        st.ledger.transfer(Institution::Gov, Institution::Hh, Instrument::Dep, interest);
        let w: Vec<f64> = st.hh_wealth.iter().map(|w| w.max(0.0)).collect();
        let t: f64 = w.iter().sum();
        if t > TINY {
            for (c, wi) in st.hh_wealth.iter_mut().zip(&w) {
                *c += interest * wi / t;
            }
        }
        m.gov_interest += interest;
    }
    m.pf_contrib = x;
}

/// 1963 builds W4 (D-221): the level gain in productivity from the Plan's commissioned infrastructure (design 2.2 channel 5): power,
/// surfaced roads and port capacity (and irrigated land in agriculture) against the 1961 stocks (190 MW, 30,000 km, 1,600 kt a year,
/// 377,000 ha), `exp(tfp.infra_scale x sum eps x min(ln(1 + added / stock), 1.2))`, by sector class. Only with `tfp.bounded_on`.
pub(crate) fn infra_mults(cfg: &CompiledConfig, st: &EconState, levers: &[f64]) -> [f64; 3] {
    let l = &cfg.core;
    if levers[l.tfp_bounded] < 0.5 {
        return [1.0; 3];
    }
    let z = |added: f64, stock: f64| (1.0 + added / stock).ln().min(1.2);
    let (zp, zr, zt, zi) = (z(st.plan.stock[0] + st.plan.stock[1], 190.0), z(st.plan.stock[3], 30000.0), z(st.plan.stock[4], 1600.0), z(st.plan.stock[2], 377000.0));
    let s = levers[l.tfp_infra].max(0.0);
    [(0.05 * zr + 0.08 * zi).max(0.0), 0.06 * zp + 0.04 * zr + 0.03 * zt, 0.03 * zp + 0.03 * zr].map(|x| (s * x).exp())
}

pub(crate) fn infra_level(cfg: &CompiledConfig, st: &EconState, levers: &[f64], tfp: &mut [f64]) {
    let l = &cfg.core;
    if levers[l.tfp_bounded] < 0.5 {
        return;
    }
    let z = |added: f64, stock: f64| (1.0 + added / stock).ln().min(1.2);
    let (zp, zr, zt, zi) = (z(st.plan.stock[0] + st.plan.stock[1], 190.0), z(st.plan.stock[3], 30000.0), z(st.plan.stock[4], 1600.0), z(st.plan.stock[2], 377000.0));
    let m = [
        (0.05 * zr + 0.08 * zi).max(0.0),
        0.06 * zp + 0.04 * zr + 0.03 * zt,
        0.03 * zp + 0.03 * zr,
    ];
    let s = levers[l.tfp_infra].max(0.0);
    for (r, rec) in cfg.recipes.iter().enumerate() {
        let sector = cfg.sectors[cfg.goods[rec.output].sector.ix()].legacy;
        let class = if sector < 6 { 0 } else if sector < 9 { 1 } else { 2 };
        tfp[r] *= (s * m[class]).exp();
    }
}
