//! A23 (1964 builds, D-270): industrial agglomeration, after `collab/core-v3/gemini/raw/neon-answers-6.md`; A19 (D-271): recipe variants.
//!
//! Off unless `cluster.on` (and taluk mode): then every hook returns at once and the engine is bit-identical to one without this file.
//! What it does when on: (1) a project of a manufacturing line with no fixed taluk is put where a conditional logit over the taluks
//! says (related plant within reach, upstream suppliers, wage, power, port, land and congestion, the starter capability, the Plan-halt
//! policies), placed by stride scheduling so that the shares come out at the logit's probabilities without a random draw; (2) a line's
//! productivity rises with the lagged mass of related plant around it (capped); (3) the starter capability stock cuts the capital cost and
//! build months of a new line in a taluk with related experience; (4) the five Plan-halt policies (estate, designation, site tax
//! holiday, anchor company, supplier programme) act on the logit, the Treasury and the lagged mass.
use econ_config::{CompiledConfig, Input};
use econ_types::*;

const TINY: f64 = 1e-12;

pub(crate) fn cal_month(year: i32, month: u8) -> i32 {
    year * 12 + month as i32 - 1
}

fn nz_of(cfg: &CompiledConfig) -> usize {
    cfg.spatial.taluks.len()
}

/// `out[q][z] = sum_j w[z][j] v[q][j]` for the recipes with any value.
fn smooth(w: &[f64], v: &[Vec<f64>], nz: usize) -> Vec<Vec<f64>> {
    v.iter()
        .map(|row| {
            if row.iter().all(|x| *x <= 0.0) {
                return vec![0.0; nz];
            }
            (0..nz).map(|z| (0..nz).map(|j| w[z * nz + j] * row[j]).sum()).collect()
        })
        .collect()
}

/// Port weight of a taluk this month: the 1960s limit on Mangalore (a seasonal lighterage port closed in the monsoon until the harbour
/// opens in May 1974); 1 elsewhere.
fn port_weight(cfg: &CompiledConfig, on: bool, cal: i32, taluk: usize) -> f64 {
    let t = &cfg.spatial.taluks[taluk];
    if !t.is_port_node {
        return 0.0;
    }
    let p = &cfg.cluster.p;
    if on && t.id == "mangalore" {
        if cal >= p.mangalore_open {
            return p.mangalore_after;
        }
        let monsoon = (5..=8).contains(&(cal % 12));
        return if monsoon { p.mangalore_monsoon } else { p.mangalore_port };
    }
    1.0
}

fn in_group(recipes: &[usize], r: usize, eligible: &[bool]) -> bool {
    if recipes.is_empty() {
        eligible[r]
    } else {
        recipes.contains(&r)
    }
}

/// The month's work: the mass and capability caches, maturation, localisation productivity. Called once a tick before production.
pub(crate) fn step(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64], year: i32, month: u8) {
    let cal = cal_month(year, month);
    st.cluster.cal = cal;
    st.cluster.active = cfg.spatial.on && levers[cfg.core.cl_on] > 0.5;
    if !st.cluster.active {
        return;
    }
    let c = &cfg.core;
    st.cluster.lv = [c.cl_mu, c.cl_beta_loc, c.cl_beta_sup, c.cl_beta_start, c.cl_theta_icor, c.cl_theta_build, c.cl_dfi_cut, c.corp_rate]
        .iter()
        .map(|&i| levers[i])
        .collect();
    let nz = nz_of(cfg);
    let nr = cfg.recipes.len();
    let ct = &cfg.cluster;
    let p = &ct.p;
    let tau = &st.spatial.tau;
    if tau.len() != nz * nz || st.spatial.recipe_taluk_share.len() != nr {
        st.cluster.active = false;
        return;
    }
    let w_loc: Vec<f64> = tau.iter().map(|t| (-p.lambda_loc * t).exp()).collect();
    let w_sup: Vec<f64> = tau.iter().map(|t| (-p.lambda_sup * t).exp()).collect();
    let loc = &st.spatial.recipe_taluk_share;
    let kref = ct.k_ref.max(TINY);
    // Plant in reference-plant units by (recipe, taluk), with the anchors' mandated pull; output likewise.
    let mut kv = vec![vec![0.0; nz]; nr];
    let mut qv = vec![vec![0.0; nz]; nr];
    let mut ks = vec![vec![0.0; nz]; nr];
    for q in 0..nr {
        if !ct.eligible[q] {
            continue;
        }
        let cap = st.rec_capacity[q] * ct.unit_value[q] / kref;
        let out = st.rec_output.get(q).copied().unwrap_or(0.0) * ct.unit_value[q] / kref;
        for z in 0..nz {
            kv[q][z] = cap * loc[q][z];
            qv[q][z] = out * loc[q][z];
            ks[q][z] = kv[q][z];
        }
    }
    for a in st.cluster.anchors.iter().filter(|a| a.mandate && cal >= a.start) {
        let al = p.anchor_alpha * (-p.anchor_decay * (cal - a.start) as f64).exp();
        ks[a.recipe][a.taluk as usize] *= 1.0 + al;
    }
    let tm = smooth(&w_loc, &ks, nz);
    let ts = smooth(&w_sup, &ks, nz);
    let tq = smooth(&w_loc, &qv, nz);
    let mut mass = vec![0.0; nr * nz];
    let mut supply = vec![0.0; nr * nz];
    let mut inflow = vec![0.0; nr * nz];
    for r in 0..nr {
        if !ct.eligible[r] {
            continue;
        }
        for &(q, v) in &ct.rel[r] {
            for z in 0..nz {
                mass[r * nz + z] += v * tm[q][z];
                inflow[r * nz + z] += v * tq[q][z];
            }
        }
        for &(q, v) in &ct.vup[r] {
            for z in 0..nz {
                supply[r * nz + z] += v * ts[q][z];
            }
        }
    }
    // Industrial land and congestion by taluk.
    let mut k_ind = vec![0.0; nz];
    for r in 0..nr {
        if ct.eligible[r] {
            for z in 0..nz {
                k_ind[z] += kv[r][z];
            }
        }
    }
    for e in st.cluster.estates.iter_mut().filter(|e| e.k0 < 0.0 && cal >= e.ready) {
        e.k0 = k_ind[e.taluk as usize];
    }
    let base_land = |z: usize| {
        let t = &cfg.spatial.taluks[z];
        t.pop_share.max(1e-6).powf(p.land_scale_exp) * (1.0 + 0.5 * f64::from(t.is_urban_pole))
    };
    if !st.cluster.init {
        let land: f64 = (0..nz).map(base_land).sum();
        st.cluster.land_scale = k_ind.iter().sum::<f64>() / (p.land_util0 * land).max(TINY);
        st.cluster.base = mass.clone();
        st.cluster.mature = mass.clone();
        st.cluster.capab = vec![0.0; nr * nz];
        st.cluster.base_flow = inflow.clone();
        st.cluster.acc = vec![0.0; nr * nz];
        st.cluster.a_loc = vec![1.0; nr];
        st.cluster.init = true;
    }
    let mut util = vec![0.0; nz];
    let mut land_price = vec![1.0; nz];
    let mut cong = vec![1.0; nz];
    for z in 0..nz {
        let mut l = st.cluster.land_scale * base_land(z);
        for e in st.cluster.estates.iter().filter(|e| e.taluk as usize == z && cal >= e.ready) {
            l += e.land;
        }
        util[z] = k_ind[z] / l.max(TINY);
        land_price[z] = 1.0 + p.zeta_ind * util[z].powf(p.gamma_land);
        cong[z] = 1.0 + p.cong_k1 * util[z].powf(p.cong_k2);
    }
    if st.cluster.cong0.len() != nz {
        st.cluster.cong0 = cong.clone();
    }
    // Power and port access.
    let elec: Vec<f64> = (0..nz)
        .map(|z| {
            let mut e = cfg.spatial.taluks[z].electrification;
            if st.cluster.estates.iter().any(|x| x.taluk as usize == z && cal >= x.ready) {
                e = e.max(0.92);
            }
            e.clamp(0.05, 1.0)
        })
        .collect();
    let era = levers[cfg.core.cl_era] > 0.5;
    let ports: Vec<(usize, f64)> = (0..nz).map(|z| (z, port_weight(cfg, era, cal, z))).filter(|x| x.1 > 0.0).collect();
    let port_acc: Vec<f64> = (0..nz)
        .map(|z| ports.iter().map(|&(j, w)| w * (-p.lambda_port * tau[z * nz + j]).exp()).sum::<f64>().max(0.05))
        .collect();
    // Maturation, capability and localisation productivity.
    let cap_loc = levers[cfg.core.cl_loc_cap];
    let mut sigma = vec![0.0; nr * nz];
    let mut a_loc = vec![1.0; nr];
    for r in 0..nr {
        if !ct.eligible[r] {
            continue;
        }
        let mut agg = 0.0;
        for z in 0..nz {
            let i = r * nz + z;
            let supp = st.cluster.supp.iter().any(|s| s.taluk as usize == z && cal >= s.ready && in_group(&s.recipes, r, &ct.eligible));
            let sp = if supp { 1.0 } else { 0.0 };
            let lam = (p.lambda_mat * (1.0 + p.supp_mat_boost * sp)).min(1.0);
            st.cluster.mature[i] += lam * (mass[i] - st.cluster.mature[i]);
            st.cluster.capab[i] = (1.0 - p.cap_decay) * st.cluster.capab[i] + (inflow[i] - st.cluster.base_flow[i]).max(0.0) / 12.0;
            sigma[i] = st.cluster.capab[i] / (st.cluster.capab[i] + p.e_half);
            let gain = ct.eps[r] * (1.0 + p.supp_eps_boost * sp) * ((1.0 + st.cluster.mature[i]) / (1.0 + st.cluster.base[i])).ln();
            let ln_a = gain.clamp(-p.loc_floor, cap_loc) - p.cong_prod_g * (cong[z] / st.cluster.cong0[z].max(TINY)).ln();
            agg += loc[r][z] * ln_a.exp();
        }
        a_loc[r] = agg;
    }
    st.cluster.a_loc = a_loc;
    st.cluster.mass = mass;
    st.cluster.supply = supply;
    st.cluster.sigma = sigma;
    st.cluster.land_price = land_price;
    st.cluster.cong = cong;
    st.cluster.port_acc = port_acc;
    st.cluster.elec = elec;
    st.cluster.k_ind = k_ind;
}

/// Multiplies each recipe's productivity by its localisation factor and by the variant in force (A19).
pub(crate) fn tfp_level(cfg: &CompiledConfig, st: &EconState, tfp: &mut [f64]) {
    for &(r, v) in &st.cluster.variants {
        tfp[r] *= cfg.cluster.variants[v].tfp_mult;
    }
    if st.cluster.active && st.cluster.init && st.cluster.a_loc.len() == tfp.len() {
        for (t, a) in tfp.iter_mut().zip(&st.cluster.a_loc) {
            *t *= a;
        }
    }
}

fn estate_avail(st: &EstateView, z: usize) -> f64 {
    st.avail[z]
}

struct EstateView {
    avail: Vec<f64>,
}

fn estate_view(cfg: &CompiledConfig, st: &EconState) -> EstateView {
    let nz = nz_of(cfg);
    let mut avail = vec![0.0_f64; nz];
    for e in st.cluster.estates.iter().filter(|e| st.cluster.cal >= e.ready) {
        let k = st.cluster.k_ind.get(e.taluk as usize).copied().unwrap_or(0.0);
        let occ = ((k - e.k0) / e.land.max(TINY)).clamp(0.0, 1.0);
        let a = (1.0 - occ).sqrt();
        avail[e.taluk as usize] = avail[e.taluk as usize].max(a);
    }
    EstateView { avail }
}

/// The taluk a new project of `recipe` goes to (stride scheduling over the logit's probabilities), or None (cluster off, a line the
/// module does not place, or a state it cannot read).
pub(crate) fn choose_taluk(cfg: &CompiledConfig, st: &mut EconState, recipe: usize) -> Option<u16> {
    let cl = &st.cluster;
    let nz = nz_of(cfg);
    if !cl.active || !cl.init || cl.mass.len() != cfg.recipes.len() * nz || !cfg.cluster.eligible[recipe] {
        return None;
    }
    let ct = &cfg.cluster;
    let p = &ct.p;
    let r = recipe;
    let ev = estate_view(cfg, st);
    let cal = cl.cal;
    let lv = cl.lv.clone();
    let corp = lv[7].clamp(0.0, 1.0);
    let wmean = {
        let (mut n, mut d) = (0.0, 0.0);
        for (z, t) in cfg.spatial.taluks.iter().enumerate() {
            let w = cl.wage_z.get(z).copied().unwrap_or(1.0);
            n += t.pop_share * w;
            d += t.pop_share;
        }
        (n / d.max(TINY)).max(TINY)
    };
    let lpm = {
        let (mut n, mut d) = (0.0, 0.0);
        for (z, t) in cfg.spatial.taluks.iter().enumerate() {
            n += t.pop_share * cl.land_price[z];
            d += t.pop_share;
        }
        (n / d.max(TINY)).max(TINY)
    };
    let phi_pwr = 0.4 + 4.0 * ct.a_elec[r];
    let mut u = vec![0.0; nz];
    for z in 0..nz {
        let i = r * nz + z;
        let t = &cfg.spatial.taluks[z];
        let wz = cl.wage_z.get(z).copied().unwrap_or(1.0).max(TINY);
        let mut v = p.beta_pop * (t.pop_share + 1e-6).ln()
            + lv[1] * (1.0 + cl.mass[i]).ln()
            + lv[2] * ct.a_mat[r] * (1.0 + cl.supply[i]).ln()
            - p.beta_w * ct.ell_cost[r] * (wz / wmean).ln()
            + p.beta_pwr * phi_pwr * cl.elec[z].ln()
            + p.beta_port * ct.x_port[r] * cl.port_acc[z].ln()
            - p.beta_land * (cl.land_price[z] / lpm).ln()
            - p.beta_cong * cl.cong[z].ln()
            + lv[3] * cl.sigma[i];
        // The policies.
        v += p.beta_est * estate_avail(&ev, z);
        for d in cl.designations.iter().filter(|d| cal >= d.start && d.taluks.contains(&(z as u16)) && in_group(&d.recipes, r, &ct.eligible)) {
            let _ = d;
            v += p.beta_dfi * lv[6] / 0.01;
        }
        for h in cl.holidays.iter().filter(|h| cal >= h.from && cal < h.until && h.taluks.contains(&(z as u16)) && in_group(&h.recipes, r, &ct.eligible)) {
            let rem = ((h.until - cal) as f64).min(120.0);
            let pv = (1.0 - (1.0 + p.tax_rho).powf(-rem)) / (1.0 - (1.0 + p.tax_rho).powf(-120.0));
            v += p.beta_tax * corp * pv;
        }
        u[z] = v;
    }
    let mu = lv[0].max(0.0);
    let umax = u.iter().cloned().fold(f64::NEG_INFINITY, f64::max);
    let ex: Vec<f64> = u.iter().map(|x| (mu * (x - umax)).exp()).collect();
    let sum: f64 = ex.iter().sum();
    let acc = &mut st.cluster.acc;
    let mut best = 0;
    for z in 0..nz {
        acc[r * nz + z] += ex[z] / sum;
        if acc[r * nz + z] > acc[r * nz + best] {
            best = z;
        }
    }
    acc[r * nz + best] -= 1.0;
    Some(best as u16)
}

/// What the starter capability and the estate do to a project of `recipe` in taluk `z`: (capital cost multiplier on the capacity it buys,
/// build months).
pub(crate) fn starter(cfg: &CompiledConfig, st: &EconState, recipe: usize, z: usize, months: usize) -> (f64, usize) {
    let cl = &st.cluster;
    let nz = nz_of(cfg);
    if !cl.active || !cl.init || !cfg.cluster.eligible[recipe] || cl.sigma.len() != cfg.recipes.len() * nz {
        return (1.0, months);
    }
    let s = cl.sigma[recipe * nz + z];
    let cap_mult = 1.0 / (1.0 - cl.lv[4].clamp(0.0, 0.9) * s);
    let est = estate_view(cfg, st).avail[z] > 0.0;
    let f = (1.0 - cl.lv[5].clamp(0.0, 0.9) * s) * (1.0 - if est { cfg.cluster.p.estate_build_cut } else { 0.0 });
    let tau = months as f64;
    let floor = (cfg.cluster.p.build_floor * tau).ceil();
    ((cap_mult), ((tau * f).round().max(floor) as usize).max(1))
}

/// The share of a company's plant that stands in a taluk and line under a site tax holiday this month.
pub(crate) fn holiday_share(cfg: &CompiledConfig, st: &EconState, c: &CompanyState) -> f64 {
    let cl = &st.cluster;
    if cl.holidays.is_empty() {
        return 0.0;
    }
    let (mut tot, mut hol) = (0.0, 0.0);
    for f in c.facilities.iter().filter(|f| !f.mothballed) {
        tot += f.capacity;
        let z = match f.taluk {
            Some(z) => z,
            None => continue,
        };
        if cl.holidays.iter().any(|h| cl.cal >= h.from && cl.cal < h.until && h.taluks.contains(&z) && in_group(&h.recipes, f.recipe, &cfg.cluster.eligible)) {
            hol += f.capacity;
        }
    }
    if tot > TINY {
        hol / tot
    } else {
        0.0
    }
}

/// Government purchases of the month for the policies: estate and programme works, their upkeep, and the anchors' purchases.
/// Returns the construction-good spend; the anchors' go into `gov_value` by their own good.
pub(crate) fn gov_spend(cfg: &CompiledConfig, st: &EconState, gov_value: &mut [f64]) {
    let cl = &st.cluster;
    let p = &cfg.cluster.p;
    let works = cfg.capex_goods.map_or(cfg.plan_good, |x| x.0);
    let cal = cl.cal;
    let mut x = 0.0;
    for e in &cl.estates {
        let tier = e.tier as usize;
        if cal < e.ready {
            x += p.estate_cost[tier] / ((e.ready - e.start).max(1) as f64);
        } else {
            x += p.estate_cost[tier] * p.estate_om / 12.0;
        }
    }
    for s in &cl.supp {
        if cal < s.ready {
            x += p.supp_cost / ((s.ready - s.start).max(1) as f64);
        } else {
            x += p.supp_om_pa / 12.0;
        }
    }
    gov_value[works] += x;
    for a in cl.anchors.iter().filter(|a| a.pref_lakh > 0.0 && cal >= a.start && cal < a.until) {
        gov_value[cfg.recipes[a.recipe].output] += a.pref_lakh;
    }
}

/// The Treasury pays the designated clusters' rate cut on the term loans of the companies' plant in the zone. Returns the sum paid.
pub(crate) fn pay_rate_cut(cfg: &CompiledConfig, st: &mut EconState) -> f64 {
    if st.cluster.designations.is_empty() || st.cluster.lv.len() < 8 {
        return 0.0;
    }
    let cut = st.cluster.lv[6] / 12.0;
    let cal = st.cluster.cal;
    let mut paid = 0.0;
    for k in 0..st.finance.companies.len() {
        let c = &st.finance.companies[k];
        if c.term_loan <= TINY {
            continue;
        }
        let (mut tot, mut des) = (0.0, 0.0);
        for f in c.facilities.iter().filter(|f| !f.mothballed) {
            let v = f.capacity + f.wip.iter().sum::<f64>();
            tot += v;
            if let Some(z) = f.taluk {
                if st.cluster.designations.iter().any(|d| cal >= d.start && d.taluks.contains(&z) && in_group(&d.recipes, f.recipe, &cfg.cluster.eligible)) {
                    des += v;
                }
            }
        }
        if tot <= TINY || des <= TINY {
            continue;
        }
        let x = c.term_loan * cut * des / tot;
        st.ledger.transfer(Institution::Gov, Institution::Firm, Instrument::Dep, x);
        st.finance.companies[k].deposits += x;
        paid += x;
    }
    paid
}

/// Applies (sign 1) or undoes (sign -1) a variant's changes to the recipe.
fn apply(cfg: &mut CompiledConfig, v: usize, sign: f64) {
    let var = cfg.cluster.variants[v].clone();
    let r = &mut cfg.recipes[var.recipe];
    r.wage_per_unit *= var.wage_mult.powf(sign);
    r.fx_capex_share += sign * var.fx_add;
    for (g, q) in &var.add_inputs {
        if let Some(i) = r.essential.iter_mut().find(|i| i.good == *g) {
            i.qty += sign * q;
        } else if sign > 0.0 && *q > 0.0 {
            r.essential.push(Input { good: *g, qty: *q });
        }
    }
    r.essential.retain(|i| i.qty > 1e-12);
}

/// Puts `recipe` on variant `to` (None = the modern recipe), undoing the one in force.
pub(crate) fn set_variant(cfg: &mut CompiledConfig, st: &mut EconState, recipe: usize, to: Option<usize>) {
    if let Some(i) = st.cluster.variants.iter().position(|x| x.0 == recipe) {
        let (_, v) = st.cluster.variants.remove(i);
        apply(cfg, v, -1.0);
    }
    if let Some(v) = to {
        apply(cfg, v, 1.0);
        st.cluster.variants.push((recipe, v));
    }
}

/// After a restore: the config is rebuilt from the files, so the variants in force are applied again.
pub(crate) fn reapply_variants(cfg: &mut CompiledConfig, st: &EconState) {
    for &(_, v) in &st.cluster.variants {
        apply(cfg, v, 1.0);
    }
}

/// Before a restore into an engine that has variants applied: puts the recipes back.
pub(crate) fn undo_variants(cfg: &mut CompiledConfig, st: &EconState) {
    for &(_, v) in &st.cluster.variants {
        apply(cfg, v, -1.0);
    }
}

/// Switches variants back to the modern recipe when their end month has come.
pub(crate) fn expire_variants(cfg: &mut CompiledConfig, st: &mut EconState, cal: i32) {
    let due: Vec<usize> = st.cluster.variants.iter().filter(|&&(_, v)| cfg.cluster.variants[v].until > 0 && cal >= cfg.cluster.variants[v].until).map(|x| x.0).collect();
    for r in due {
        set_variant(cfg, st, r, None);
    }
}
