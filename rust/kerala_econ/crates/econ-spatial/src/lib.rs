//! The taluk economy (Milestone 5, `spatial_mode = "taluk"`): shortest-path travel times, plant by taluk, local
//! shocks to capacity, local clearing of bulky and unstorable goods with haulage between taluks, a port freight
//! wedge on traded goods, taluk consumer prices, and commuting that sets local labour tightness and wage premia.
//!
//! Hub aggregation keeps it fast: the state market clears first (econ-prod), then this layer splits supply and
//! demand over the taluks. It feeds back to the state through capacity (a local shock cuts the plant standing in
//! the taluk); taluk prices and wages are reported for the cells and Core v3.
use econ_config::{travel_times, CompiledConfig};
use econ_types::*;

const TINY: f64 = 1e-12;

pub fn init(cfg: &CompiledConfig) -> SpatialState {
    let mut ss = SpatialState { links: cfg.spatial.links.clone(), ..Default::default() };
    recompute(cfg, &mut ss);
    if cfg.spatial.on {
        ss.recipe_base_share = cfg.spatial.location.clone();
        ss.recipe_taluk_share = cfg.spatial.location.clone();
        ss.income_share = cfg.spatial.taluks.iter().map(|t| t.pop_share).collect();
    }
    ss
}

/// The location of each recipe's plant (`[recipe][taluk]`): the state's, else the config's.
pub fn location<'a>(cfg: &'a CompiledConfig, ss: &'a SpatialState) -> &'a [Vec<f64>] {
    if ss.recipe_taluk_share.len() == cfg.recipes.len() {
        &ss.recipe_taluk_share
    } else {
        &cfg.spatial.location
    }
}

/// Milestone 8: recomputes where each recipe's plant stands, by capacity: untargeted plant at the recipe's base
/// shares, a targeted facility in its taluk, `s_z = (K_untargeted base_z + sum K_f [z_f = z]) / K`.
pub fn relocate(cfg: &CompiledConfig, ss: &mut SpatialState, companies: &[CompanyState]) {
    if !cfg.spatial.on || ss.recipe_base_share.len() != cfg.recipes.len() {
        return;
    }
    let nz = cfg.spatial.taluks.len();
    let nr = cfg.recipes.len();
    let mut untargeted = vec![0.0; nr];
    let mut targeted = vec![vec![0.0; nz]; nr];
    let mut any = vec![false; nr];
    for f in companies.iter().flat_map(|c| &c.facilities).filter(|f| !f.mothballed) {
        match f.taluk {
            Some(z) if (z as usize) < nz => {
                targeted[f.recipe][z as usize] += f.capacity;
                any[f.recipe] = true;
            }
            _ => untargeted[f.recipe] += f.capacity,
        }
    }
    for r in 0..nr {
        let base = &ss.recipe_base_share[r];
        if !any[r] {
            ss.recipe_taluk_share[r].clone_from(base);
            continue;
        }
        let total = untargeted[r] + targeted[r].iter().sum::<f64>();
        ss.recipe_taluk_share[r] = if total > TINY {
            (0..nz).map(|z| (untargeted[r] * base[z] + targeted[r][z]) / total).collect()
        } else {
            base.clone()
        };
    }
}

/// Milestone 8: each taluk's share of purchasing power, `Y_z = sum_r W_r s_rz + W_pub s_pub_z + R s_rem_z`, from
/// the recipes' wage bills where their plant stands, the public payroll and remittances (by division, spread over its
/// taluks by population).
pub fn income_shares(cfg: &CompiledConfig, ss: &SpatialState, recipe_wages: &[f64], public: f64, remit_div: &[f64]) -> Vec<f64> {
    let sp = &cfg.spatial;
    let nz = sp.taluks.len();
    let loc = location(cfg, ss);
    let mut y = vec![0.0; nz];
    for (r, w) in recipe_wages.iter().enumerate() {
        for z in 0..nz {
            y[z] += w * loc[r][z];
        }
    }
    let mut div_pop = [0.0; N_DIV];
    for t in &sp.taluks {
        div_pop[t.division] += t.pop_share;
    }
    for (z, t) in sp.taluks.iter().enumerate() {
        y[z] += public * t.payroll_share;
        let d = t.division;
        if div_pop[d] > TINY {
            y[z] += remit_div.get(d).copied().unwrap_or(0.0) * t.pop_share / div_pop[d];
        }
    }
    let total: f64 = y.iter().sum();
    if total > TINY {
        y.iter().map(|v| v / total).collect()
    } else {
        sp.taluks.iter().map(|t| t.pop_share).collect()
    }
}

/// Milestone 8: where the consumer services would stand at this purchasing power, `Y^w pop^(1-w)` normalised.
pub fn cluster_target(cfg: &CompiledConfig, income: &[f64]) -> Vec<f64> {
    let w = cfg.spatial.p.cluster_income_weight.clamp(0.0, 1.0);
    let raw: Vec<f64> = cfg
        .spatial
        .taluks
        .iter()
        .zip(income)
        .map(|(t, y)| y.max(0.0).powf(w) * t.pop_share.max(0.0).powf(1.0 - w))
        .collect();
    let s: f64 = raw.iter().sum();
    raw.iter().map(|x| x / s.max(TINY)).collect()
}

/// Milestone 8: the untargeted plant of each income-clustered service moves `cluster_adj_monthly` of the way to the
/// target (rows still sum to 1).
pub fn drift_clusters(cfg: &CompiledConfig, ss: &mut SpatialState, target: &[f64]) {
    let lam = cfg.spatial.p.cluster_adj_monthly.clamp(0.0, 1.0);
    for (r, row) in ss.recipe_base_share.iter_mut().enumerate() {
        if !cfg.spatial.cluster.get(r).copied().unwrap_or(false) {
            continue;
        }
        for (s, t) in row.iter_mut().zip(target) {
            *s = (1.0 - lam) * *s + lam * t;
        }
        let sum: f64 = row.iter().sum();
        row.iter_mut().for_each(|s| *s /= sum.max(TINY));
    }
}

fn recompute(cfg: &CompiledConfig, ss: &mut SpatialState) {
    let n = cfg.spatial.taluks.len();
    ss.tau = travel_times(n, &ss.links);
    ss.tau_port = (0..n)
        .map(|z| {
            (0..n)
                .filter(|&j| cfg.spatial.taluks[j].is_port_node)
                .map(|j| ss.tau[z * n + j])
                .fold(f64::INFINITY, f64::min)
        })
        .map(|t| if t.is_finite() { t } else { 0.0 })
        .collect();
}

/// Sets the hours of a link (a road or rail upgrade; a new link if there was none) and recomputes travel times.
pub fn set_link(cfg: &CompiledConfig, ss: &mut SpatialState, a: usize, b: usize, hours: f64) {
    let key = (a.min(b), a.max(b));
    match ss.links.iter_mut().find(|l| (l.0, l.1) == key) {
        Some(l) => l.2 = hours,
        None => ss.links.push((key.0, key.1, hours)),
    }
    recompute(cfg, ss);
}

/// Each recipe's capacity factor from taluk multipliers: the share of its plant still working.
pub fn capacity_factor(cfg: &CompiledConfig, ss: &SpatialState, mult: &[f64]) -> Vec<f64> {
    location(cfg, ss).iter().map(|row| row.iter().zip(mult).map(|(l, m)| l * m).sum()).collect()
}

pub struct Inputs<'a> {
    pub mult: &'a [f64],
    pub output: &'a [f64],
    /// State demand and household (final) demand by good, units.
    pub demand: &'a [f64],
    pub final_demand: &'a [f64],
    /// State fill ratio of final demand and price by good.
    pub ratio: &'a [f64],
    pub price: &'a [f64],
    pub cpi_weights: &'a [f64],
    pub cpi: f64,
    /// Labour (None when the labour market is off).
    pub labour: Option<&'a LabourState>,
    /// Milestone 8: where the income-clustered services' demand stands (taluk shares), and the housing good.
    pub cluster_demand: Option<&'a [f64]>,
    pub rent_good: Option<usize>,
}

#[derive(Clone, Debug, Default)]
pub struct Out {
    pub output: Vec<f64>,
    pub cpi: Vec<f64>,
    pub wage: Vec<f64>,
    pub local_fill: Vec<f64>,
    pub wage_dispersion: f64,
    /// Milestone 8: each taluk's share of the income-clustered services' output at base prices.
    pub service_share: Vec<f64>,
}

/// Division roll-ups of a taluk series (population weights), for the household cells.
pub fn by_division(cfg: &CompiledConfig, taluk: &[f64]) -> Vec<f64> {
    let (mut num, mut den) = (vec![0.0; N_DIV], vec![0.0; N_DIV]);
    for (t, v) in cfg.spatial.taluks.iter().zip(taluk) {
        num[t.division] += t.pop_share * v;
        den[t.division] += t.pop_share;
    }
    num.iter().zip(&den).map(|(n, d)| if *d > TINY { n / d } else { 1.0 }).collect()
}

pub fn step(cfg: &CompiledConfig, ss: &SpatialState, x: &Inputs) -> Out {
    let sp = &cfg.spatial;
    let p = &sp.p;
    let (nz, nr, ng) = (sp.taluks.len(), cfg.recipes.len(), cfg.goods.len());
    let pop: Vec<f64> = sp.taluks.iter().map(|t| t.pop_share).collect();
    let reach = |h: f64| h <= p.max_hours;
    // Plant output by taluk: the working part of each recipe's plant.
    let loc = location(cfg, ss);
    let factor = capacity_factor(cfg, ss, x.mult);
    let mut out_rz = vec![0.0; nr * nz];
    let mut output = vec![0.0; nz];
    let mut service = vec![0.0; nz];
    let mut clustered_good = vec![false; ng];
    for r in 0..nr {
        let base = cfg.goods[cfg.recipes[r].output].base_price;
        let tagged = sp.cluster.get(r).copied().unwrap_or(false);
        if tagged {
            clustered_good[cfg.recipes[r].output] = true;
        }
        for z in 0..nz {
            let q = x.output[r] * loc[r][z] * x.mult[z] / factor[r].max(TINY);
            out_rz[r * nz + z] = q;
            output[z] += q * base;
            if tagged {
                service[z] += q * base;
            }
        }
    }
    let service_total: f64 = service.iter().sum();
    let service_share: Vec<f64> = service.iter().map(|v| v / service_total.max(TINY)).collect();
    let total_out: f64 = output.iter().sum();
    let activity: Vec<f64> = output.iter().map(|o| o / total_out.max(TINY)).collect();

    // Local goods: supply where the plant is, demand where people and industry are, haulage between them.
    let mut rel_price = vec![vec![1.0; ng]; nz];
    let mut local_fill = vec![1.0_f64; nz];
    for g in 0..ng {
        if !cfg.goods[g].local {
            for z in 0..nz {
                rel_price[z][g] = 1.0 + p.freight_wedge * ss.tau_port[z];
            }
            continue;
        }
        let supply: Vec<f64> =
            (0..nz).map(|z| (0..nr).filter(|&r| cfg.recipes[r].output == g).map(|r| out_rz[r * nz + z]).sum()).collect();
        let s_total: f64 = supply.iter().sum();
        if s_total <= TINY || x.demand[g] <= TINY {
            continue;
        }
        let h = (x.final_demand[g] / x.demand[g]).clamp(0.0, 1.0);
        // Milestone 8: households buy the income-clustered services where the purchasing power is (housing partly
        // by purchasing power, `housing_income_tilt`, partly by population).
        let home: Vec<f64> = match x.cluster_demand {
            Some(t) if clustered_good[g] => {
                let tilt = if x.rent_good == Some(g) { p.housing_income_tilt.clamp(0.0, 1.0) } else { 1.0 };
                (0..nz).map(|z| tilt * t[z] + (1.0 - tilt) * pop[z]).collect()
            }
            _ => pop.clone(),
        };
        // Demand scaled to what the state market allotted, so only the distribution is local.
        let demand: Vec<f64> = (0..nz).map(|z| s_total * (h * home[z] + (1.0 - h) * activity[z])).collect();
        let surplus: Vec<f64> = (0..nz).map(|z| (supply[z] - demand[z]).max(0.0)).collect();
        let deficit: Vec<f64> = (0..nz).map(|z| (demand[z] - supply[z]).max(0.0)).collect();
        let mut inflow = vec![0.0; nz];
        let mut haul_hours = vec![0.0; nz];
        for j in (0..nz).filter(|&j| surplus[j] > TINY) {
            let w: Vec<f64> = (0..nz)
                .map(|z| {
                    let t = ss.tau[j * nz + z];
                    if z != j && reach(t) { deficit[z] * (-p.lambda_ship * t).exp() } else { 0.0 }
                })
                .collect();
            let wsum: f64 = w.iter().sum();
            if wsum <= TINY {
                continue;
            }
            for z in 0..nz {
                let ship = surplus[j] * w[z] / wsum;
                inflow[z] += ship;
                haul_hours[z] += ship * ss.tau[j * nz + z];
            }
        }
        for z in 0..nz {
            let got = (supply[z] + inflow[z]).min(demand[z].max(supply[z]));
            let fill = if demand[z] > TINY { (got / demand[z]).min(1.0) } else { 1.0 };
            local_fill[z] = local_fill[z].min(fill * x.ratio[g]);
            let hauled = inflow[z].min((demand[z] - supply[z]).max(0.0));
            let avg_hours = if inflow[z] > TINY { haul_hours[z] / inflow[z] } else { 0.0 };
            let freight = p.freight_cost_per_hr * avg_hours * hauled / demand[z].max(TINY);
            rel_price[z][g] = (1.0 + p.shortage_price * (1.0 - fill)) * (1.0 + freight);
        }
    }
    let weights: Vec<f64> = (0..ng).map(|g| x.cpi_weights[g] * x.price[g] / cfg.goods[g].base_price).collect();
    let wsum: f64 = weights.iter().sum();
    let cpi: Vec<f64> =
        (0..nz).map(|z| x.cpi * (0..ng).map(|g| weights[g] * rel_price[z][g]).sum::<f64>() / wsum.max(TINY)).collect();

    // Labour: workers live by population and commute; plant needs staff where it stands.
    let mut wage = vec![1.0; nz];
    let mut dispersion = 0.0;
    if let Some(ls) = x.labour {
        let nk = ls.lf.len();
        let commute: Vec<f64> = (0..nz * nz)
            .map(|i| {
                let t = ss.tau[i];
                if reach(t) { (-p.lambda_comm * t).exp() } else { 0.0 }
            })
            .collect();
        let (mut bill, mut base_bill) = (vec![0.0; nz], vec![0.0; nz]);
        for k in 0..nk {
            let d_state: f64 = (0..nr).map(|r| ls.hoard[r * nk + k]).sum();
            if d_state <= TINY || ls.lf[k] <= TINY {
                continue;
            }
            let state_tight = d_state / ls.lf[k];
            let jobs: Vec<f64> = (0..nz)
                .map(|z| {
                    (0..nr).map(|r| ls.hoard[r * nk + k] * loc[r][z] * x.mult[z] / factor[r].max(TINY)).sum()
                })
                .collect();
            // Workers of each taluk spread over the jobs they can reach, nearer jobs weighing more.
            let reachable: Vec<f64> =
                (0..nz).map(|j| (0..nz).map(|z| jobs[z] * commute[j * nz + z]).sum::<f64>()).collect();
            for z in 0..nz {
                let d = jobs[z];
                let supply: f64 = (0..nz)
                    .filter(|&j| reachable[j] > TINY)
                    .map(|j| ls.lf[k] * pop[j] * jobs[z] * commute[j * nz + z] / reachable[j])
                    .sum();
                let tight = (d / supply.max(TINY)) / state_tight;
                let prem = (1.0 + p.wage_premium_elast * tight.max(TINY).ln()).clamp(1.0 - p.wage_band, 1.0 + p.wage_band);
                bill[z] += d * ls.wage[k] * prem;
                base_bill[z] += d * ls.wage[k];
            }
        }
        for z in 0..nz {
            wage[z] = if base_bill[z] > TINY { bill[z] / base_bill[z] } else { 1.0 };
        }
        let mean: f64 = (0..nz).map(|z| pop[z] * wage[z]).sum();
        let var: f64 = (0..nz).map(|z| pop[z] * (wage[z] - mean).powi(2)).sum();
        dispersion = var.sqrt() / mean.max(TINY);
    }
    Out { output, cpi, wage, local_fill, wage_dispersion: dispersion, service_share }
}
