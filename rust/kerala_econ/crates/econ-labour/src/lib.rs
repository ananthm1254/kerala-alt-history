//! Labour market and productivity (Milestone 5): working-age population by occupational division (external
//! demography or a standalone drift), participation, public posts claimed first, plant demand with hoarding,
//! construction crews, the educated queue and informal absorption, directed mobility and re-skilling with
//! training lags, Lewis and skill wages, and endogenous TFP.
//!
//! Persons are counted from wage bills: a recipe's wage per unit of output, split by its `labour_mix`, divided by
//! the division's monthly wage per person (`base_wage_rs x wage_rel`).
use econ_config::CompiledConfig;
use econ_types::*;

const TINY: f64 = 1e-12;
const LAKH: f64 = 1e5;

/// Persons a recipe employs per unit of output and division at the cutover, `[recipe * n_div + div]`.
pub fn persons_per_unit(cfg: &CompiledConfig) -> Vec<f64> {
    let nk = cfg.labour.divisions.len();
    let mut v = vec![0.0; cfg.recipes.len() * nk];
    for (r, rec) in cfg.recipes.iter().enumerate() {
        for &(k, share) in &rec.labour_mix {
            v[r * nk + k.ix()] = rec.wage_per_unit * share * LAKH / person_wage(cfg, k.ix());
        }
    }
    v
}

/// Rs a month earned by one person of a division at the cutover.
pub fn person_wage(cfg: &CompiledConfig, k: usize) -> f64 {
    cfg.labour.p.base_wage_rs * cfg.labour.divisions[k].wage_rel
}

/// Persons the public payroll employs by division.
pub fn public_posts(cfg: &CompiledConfig, bill: f64, pay_index: f64) -> Vec<f64> {
    let l = &cfg.labour;
    (0..l.divisions.len())
        .map(|k| bill * l.public_mix[k] * LAKH / (person_wage(cfg, k) * l.p.public_wage_premium * pay_index.max(TINY)))
        .collect()
}

fn urban_share(cfg: &CompiledConfig, persons: &[f64]) -> f64 {
    let total: f64 = persons.iter().sum();
    let urban: f64 = persons.iter().enumerate().filter(|(i, _)| cell_dims(*i).1 == cfg.labour.p.urban_set).map(|x| x.1).sum();
    urban / total.max(TINY)
}

fn educated_share(cfg: &CompiledConfig, lf: &[f64]) -> f64 {
    let total: f64 = lf.iter().sum();
    let ed: f64 = lf.iter().zip(&cfg.labour.divisions).filter(|x| x.1.educated).map(|x| x.0).sum();
    ed / total.max(TINY)
}

/// The cutover labour market. `rec_output` is the opening output of every recipe.
pub fn init(cfg: &CompiledConfig, rec_output: &[f64], persons: &[f64]) -> LabourState {
    let l = &cfg.labour;
    let (nk, nr) = (l.divisions.len(), cfg.recipes.len());
    let ppu = persons_per_unit(cfg);
    let hoard: Vec<f64> = (0..nr * nk).map(|i| rec_output[i / nk] * ppu[i]).collect();
    let public = public_posts(cfg, cfg.cells.opening_public, 1.0);
    let people: f64 = persons.iter().sum();
    let mut pop = vec![0.0; nk];
    let mut lf = vec![0.0; nk];
    for (k, d) in l.divisions.iter().enumerate() {
        let data = people * l.p.working_age_share * d.share_1961;
        let demand: f64 = (0..nr).map(|r| hoard[r * nk + k]).sum::<f64>() + public[k];
        // lf_mode 2 (Milestone 7.5, D-115): the general divisions from the data, the educated from demand.
        let from_demand = l.p.lf_mode == 0 || (l.p.lf_mode == 2 && d.educated);
        if from_demand && demand > 0.0 {
            lf[k] = demand / (1.0 - l.p.u0_raw[d.educated as usize]);
            pop[k] = lf[k] / d.lfpr0;
        } else {
            pop[k] = data;
            lf[k] = data * d.lfpr0;
        }
    }
    LabourState {
        edu_idx0: educated_share(cfg, &lf),
        urban0: urban_share(cfg, persons),
        lfpr: l.divisions.iter().map(|d| d.lfpr0).collect(),
        wage: vec![1.0; nk],
        emp_public: public,
        emp_formal: vec![0.0; nk],
        emp_construction: vec![0.0; nk],
        informal: vec![0.0; nk],
        unemployed: vec![0.0; nk],
        rho: vec![1.0; nk],
        pipeline: l.edges.iter().map(|e| vec![0.0; e.lag]).collect(),
        tfp: vec![1.0; nr],
        tfp_ref: Vec::new(),
        skill_cap: vec![1.0; nr],
        tfp_growth: 0.0,
        export_share: vec![0.0; cfg.goods.len()],
        edge_ratio0: Vec::new(),
        months: 0,
        entrant_share: {
            let total: f64 = pop.iter().sum();
            pop.iter().map(|p| p / total.max(TINY)).collect()
        },
        pop,
        lf,
        hoard,
        women_add: Vec::new(),
    }
}

/// What the month's market clearing reads.
pub struct MonthInputs<'a> {
    pub external: Option<&'a LabourInput>,
    /// Plant capacity and smoothed utilisation by recipe: the plan behind desired employment.
    pub capacity: &'a [f64],
    pub util_ema: &'a [f64],
    pub public_bill: f64,
    pub pay_index: f64,
    /// Persons construction crews ask for, by division.
    pub crew: &'a [f64],
    /// Each recipe's output price over its base price.
    pub out_price: &'a [f64],
    pub cpi: f64,
    pub pi_year: f64,
    pub persons: &'a [f64],
}

/// The month's population, matching, informal absorption, mobility and wages. Called before production; it sets
/// `skill_cap` and `rho`.
/// D-247 (user 2026-12-06; Neon answer 3, section 4.1): who sends women to paid work, by community (as the household cells: savarna,
/// avarna, dalit and tribal, Christian, Muslim) and by kind of work. Outdoor and traditional manual work (paddy, coir, headload,
/// building sites): dalit and avarna women already worked for wages; landed Syrian Christian, Nair and Muslim households held their women
/// back. Clean light factories (garments, gloves, electronics, food packing): respectable indoor work drew women from every community, as
/// young Malay women in Penang showed. Office, school, hospital and professional work: Christian and Nair women first, Ezhava women
/// catching up. ESTIMATES (Census 1961 and CDS Trivandrum studies, Neon's matrix).
const OPEN_OUTDOOR: [f64; 5] = [0.15, 0.85, 1.0, 0.35, 0.15];
const OPEN_FACTORY: [f64; 5] = [0.45, 0.95, 0.9, 0.75, 0.25];
const OPEN_OFFICE: [f64; 5] = [0.9, 0.7, 0.45, 1.0, 0.25];
/// Kerala's people by community, 1961: Census of India 1961 (Hindus 60.83%, Christians 21.22%, Muslims 17.91%, SC 8.49% and ST 1.26%),
/// the Hindu split from the Kerala Socio-Economic Survey 1968 (Nair, Ambalavasi and Brahmin 18.4%; Ezhava and other backward castes
/// 32.7%). Neon answer 3, section 1.
const COMMUNITY_POP: [f64; 5] = [0.184, 0.327, 0.0975, 0.2122, 0.1791];
/// How over- or under-represented each community is in each kind of work (ESTIMATES: dalit and avarna households in field, headload and
/// craft work; avarna women in cashew and coir sheds; savarna and Christian households in clerical, teaching and nursing posts).
const TILT_OUTDOOR: [f64; 5] = [0.5, 1.2, 1.6, 0.9, 1.0];
const TILT_FACTORY: [f64; 5] = [0.8, 1.2, 1.2, 1.0, 0.8];
const TILT_OFFICE: [f64; 5] = [2.0, 0.7, 0.3, 1.4, 0.4];

/// The kind of work of a labour division: 0 outdoor and traditional manual, 1 clean factory, 2 office and professional; retail and
/// hospitality half factory, half office (returned as 3).
pub fn work_kind(id: &str, educated: bool) -> usize {
    // By id first: the engine's `educated` flag (literacy required) also covers craft, operator and shop work.
    if id.starts_with("retail") {
        3
    } else if id.starts_with("plant_operators") || id.starts_with("industrial_craft") {
        1
    } else if id.starts_with("agri") || id.starts_with("elementary") || id.starts_with("traditional") || id.starts_with("construction") {
        0
    } else if educated {
        2
    } else {
        0
    }
}

/// A15 (D-282): a division whose work is informal in Kerala's 1961 economy (own-account and casual: farm and fishing labour, headload, artisans,
/// petty shops and building labour). Organised work is public posts and the industrial and plant divisions.
pub fn informal_work(id: &str) -> bool {
    id.starts_with("agri") || id.starts_with("elementary") || id.starts_with("traditional") || id.starts_with("construction") || id.starts_with("retail")
}

/// A division's openness to women's entry: its workers' communities (population times the tilt of its kind of work) weighted by each
/// community's openness to that kind of work.
pub fn women_open(id: &str, educated: bool) -> f64 {
    let side = |open: &[f64; 5], tilt: &[f64; 5]| {
        let w: Vec<f64> = (0..5).map(|c| COMMUNITY_POP[c] * tilt[c]).collect();
        let total: f64 = w.iter().sum();
        (0..5).map(|c| w[c] * open[c]).sum::<f64>() / total.max(TINY)
    };
    let kinds = [side(&OPEN_OUTDOOR, &TILT_OUTDOOR), side(&OPEN_FACTORY, &TILT_FACTORY), side(&OPEN_OFFICE, &TILT_OFFICE)];
    match work_kind(id, educated) {
        3 => 0.5 * (kinds[1] + kinds[2]),
        k => kinds[k],
    }
}

pub fn clear(cfg: &CompiledConfig, ls: &mut LabourState, levers: &[f64], m: &MonthInputs) {
    let l = &cfg.labour;
    let c = &cfg.core;
    let (nk, nr) = (l.divisions.len(), cfg.recipes.len());
    let ext = m.external;
    ls.months += 1;

    // D49: a pipeline for each edge added after a snapshot (the factory-entry routes).
    while ls.pipeline.len() < l.edges.len() {
        ls.pipeline.push(vec![0.0; l.edges[ls.pipeline.len()].lag]);
    }
    // Supply: arrivals from training, then population and participation.
    for (e, edge) in l.edges.iter().enumerate() {
        let ring = &mut ls.pipeline[e];
        let arrived = ring.remove(0);
        ring.push(0.0);
        ls.pop[edge.to] += arrived;
    }
    match ext.filter(|x| x.working_age_by_div.len() == nk) {
        Some(x) => ls.pop.copy_from_slice(&x.working_age_by_div),
        None => {
            let growth = if levers[c.pop_growth] >= 0.0 { levers[c.pop_growth] } else { l.p.pop_growth_annual };
            let total: f64 = ls.pop.iter().sum();
            let attrition: f64 = ls.pop.iter().zip(&l.divisions).map(|(p, d)| p * d.attrition_annual / 12.0).sum();
            let entrants = (total * ((1.0 + growth).max(0.0).powf(1.0 / 12.0) - 1.0) + attrition).max(0.0);
            // Educated divisions gain weight among new entrants year by year.
            let years = ls.months as f64 / 12.0;
            // Entrants keep the cutover make-up of the labour force, tilted towards the educated divisions.
            let w: Vec<f64> = l
                .divisions
                .iter()
                .zip(&ls.entrant_share)
                .map(|(d, s)| s * if d.educated { (l.p.entrant_edu_drift * years).exp() } else { 1.0 })
                .collect();
            let wsum: f64 = w.iter().sum();
            let gulf = levers[c.gulf_rate].max(0.0) / 12.0;
            let gw: f64 = l.divisions.iter().map(|d| d.gulf_propensity * d.share_1961).sum();
            for (k, d) in l.divisions.iter().enumerate() {
                let out = ls.pop[k] * d.attrition_annual / 12.0;
                // Emigration: the lever's annual rate of all working-age, spread by propensity.
                let emig = match ext.filter(|x| x.net_emigration_by_div.len() == nk) {
                    Some(x) => x.net_emigration_by_div[k],
                    None if gw > 0.0 => gulf * total * d.gulf_propensity * d.share_1961 / gw,
                    None => 0.0,
                };
                ls.pop[k] = (ls.pop[k] - out - emig + entrants * w[k] / wsum.max(TINY)).max(0.0);
            }
        }
    }
    let health = ext.map_or(1.0, |x| x.health_work_cap).clamp(0.7, 1.1);
    let edu_gap = educated_share(cfg, &ls.lf) - ls.edu_idx0;
    // D-247 (`labour.women_on`): women join as each market tightens (last month's unemployment: the general pool's, or the educated
    // tier's), at the division's openness, up to the cap; what they gained stays when the market slackens.
    if levers[c.women_on] > 0.5 {
        if ls.women_add.len() != nk {
            ls.women_add.resize(nk, 0.0);
        }
        let (_, u_gen, u_edu) = rates(cfg, ls);
        let (hi, lo) = (levers[c.women_u_hi], levers[c.women_u_lo]);
        let (rate, cap) = (levers[c.women_rate].max(0.0), levers[c.women_cap].max(0.0));
        for (k, d) in l.divisions.iter().enumerate() {
            let u = if d.educated { u_edu } else { u_gen };
            let tight = if hi > lo { ((hi - u) / (hi - lo)).clamp(0.0, 1.0) } else { 0.0 };
            ls.women_add[k] = (ls.women_add[k] + rate / 12.0 * tight * women_open(&d.id, d.educated)).min(cap);
        }
    }
    for (k, d) in l.divisions.iter().enumerate() {
        let real = (ls.wage[k] / m.cpi.max(TINY)).max(TINY).ln();
        let beta = if d.educated { l.p.lfpr_edu_beta } else { 0.0 };
        let women = ls.women_add.get(k).copied().unwrap_or(0.0);
        ls.lfpr[k] = (d.lfpr0 + beta * edu_gap + l.p.lfpr_wage_gamma * real + women).clamp(0.25, 0.90);
        ls.lf[k] = ls.pop[k] * ls.lfpr[k] * health;
    }

    // Demand: public posts first, then plant (hoarded towards this month's plan) and construction crews.
    let ppu = persons_per_unit(cfg);
    let lambda = l.p.hoard_lambda;
    let agg = agglomeration(cfg, ls, m.persons);
    let eps = l.p.demand_wage_elast;
    // 1962 builds R4 (D-216): only this share (in the exponent) of a plant's productivity gain cuts the staff it needs.
    let mut emp_e = levers[c.emp_elast].max(0.0);
    // D-246 (`labour.share_fade`): work-sharing fades as the general pool's slack is absorbed.
    // Neon answer 3, section 4.2: sharing holds while all three hold: general unemployment above `share_u_lo`, the general pool's
    // informal share above `share_inf_lo`, and real wages near their opening level; it is (u - lo)/(hi - lo) x (inf - inf_lo)/inf_band x
    // (real wage / opening)^-w_elast, each clipped to [0, 1].
    if levers[c.share_fade] > 0.5 && emp_e < 1.0 {
        let (hi, lo) = (levers[c.share_u_hi], levers[c.share_u_lo]);
        let u_part = if hi > lo { ((rates(cfg, ls).1 - lo) / (hi - lo)).clamp(0.0, 1.0) } else { 1.0 };
        let (mut inf, mut glf, mut rw, mut n) = (0.0_f64, 0.0_f64, 0.0_f64, 0.0_f64);
        let by_work = levers[c.share_inf_def] > 0.5;
        for (k, d) in l.divisions.iter().enumerate().filter(|x| !x.1.educated) {
            inf += if by_work && informal_work(&d.id) { (ls.lf[k] - ls.emp_public[k]).max(0.0) } else { ls.informal[k] + ls.unemployed[k] };
            glf += ls.lf[k];
            rw += ls.wage[k] / m.cpi.max(TINY);
            n += 1.0;
        }
        let band = levers[c.share_inf_band].max(TINY);
        let inf_part = ((inf / glf.max(TINY) - levers[c.share_inf_lo]) / band).clamp(0.0, 1.0);
        let wage_part = (rw / n.max(1.0)).max(TINY).powf(-levers[c.share_w_elast].max(0.0)).min(1.0);
        let sharing = u_part * inf_part * wage_part;
        emp_e += (1.0 - emp_e) * (1.0 - sharing);
    }
    if ls.tfp_ref.len() != nr {
        ls.tfp_ref = ls.tfp.clone();
    }
    for r in 0..nr {
        let plan = m.capacity[r] * m.util_ema[r];
        let own = if (emp_e - 1.0).abs() < 1e-12 {
            ls.tfp[r]
        } else {
            let base = ls.tfp_ref[r].max(TINY);
            base * (ls.tfp[r].max(TINY) / base).powf(emp_e)
        };
        let tfp = (own * agg).max(TINY);
        for k in 0..nk {
            let i = r * nk + k;
            let dear = (ls.wage[k] / m.out_price[r].max(TINY)).max(TINY).powf(-eps);
            ls.hoard[i] = (1.0 - lambda) * ls.hoard[i] + lambda * plan * ppu[i] / tfp * dear;
        }
    }
    let public = match ext.filter(|x| x.public_posts_by_div.len() == nk) {
        Some(x) => x.public_posts_by_div.clone(),
        None => public_posts(cfg, m.public_bill, m.pay_index),
    };
    let general_lf: f64 = ls.lf.iter().zip(&l.divisions).filter(|x| !x.1.educated).map(|x| x.0).sum();
    let general_inf: f64 = ls.informal.iter().zip(&l.divisions).filter(|x| !x.1.educated).map(|x| x.0).sum();
    let crowd = general_inf / general_lf.max(TINY) / l.p.informal_cap;
    let absorb = l.p.informal_absorb_base * (1.0 - crowd).max(0.0);
    let mut avail = vec![0.0; nk];
    let mut wanted = vec![0.0; nk];
    for k in 0..nk {
        ls.emp_public[k] = public[k].min(ls.lf[k]);
        avail[k] = ls.lf[k] - ls.emp_public[k];
        wanted[k] = (0..nr).map(|r| ls.hoard[r * nk + k]).sum::<f64>() + m.crew[k];
    }
    let (filled, raw_left) = fill(cfg, &avail, &wanted, &ls.lf);
    for (k, d) in l.divisions.iter().enumerate() {
        ls.rho[k] = if wanted[k] > TINY { filled[k] / wanted[k] } else { 1.0 };
        ls.emp_formal[k] = filled[k];
        ls.emp_construction[k] = m.crew[k] * ls.rho[k];
        let raw = raw_left[k];
        ls.informal[k] = if d.educated {
            d.spillover * raw
        } else {
            absorb * (raw - l.p.u_fric * ls.lf[k]).max(0.0)
        };
        ls.unemployed[k] = raw - ls.informal[k];
    }
    // The scarcest skill a recipe depends on caps its output.
    for r in 0..nr {
        ls.skill_cap[r] = cfg.recipes[r]
            .labour_mix
            .iter()
            .filter(|x| x.1 >= l.p.cap_min_share)
            .map(|x| ls.rho[x.0.ix()])
            .fold(1.0, f64::min);
    }

    // Mobility: the surplus of a division (unemployed and informal) moves along its edges.
    let rate = |k: usize| ls.unemployed[k] / ls.lf[k].max(TINY);
    let expected = |k: usize| (ls.wage[k] * (1.0 - rate(k)).max(TINY)).ln();
    if ls.edge_ratio0.is_empty() {
        ls.edge_ratio0 = l.edges.iter().map(|e| expected(e.to) - expected(e.from)).collect();
    }
    // D49: edges added after a snapshot (the factory-entry routes) take their baseline and pipeline when first seen; the old ones keep theirs.
    while ls.edge_ratio0.len() < l.edges.len() {
        let e = &l.edges[ls.edge_ratio0.len()];
        ls.edge_ratio0.push(expected(e.to) - expected(e.from));
    }

    // A1 (D-304, `construction.mason_flow`): while construction wages lead elementary wages by the trigger ratio, the routes into the
    // construction trades may carry up to the lever's share a month (on-site helper-to-mason upgrading).
    let mason = levers[cfg.b64[econ_config::bl::CONS_MASON_FLOW]];
    let div = |id: &str| l.divisions.iter().position(|d| d.id == id);
    let mason_to = match (div("construction_trades"), div("elementary_headload")) {
        (Some(c), Some(e)) if mason > 0.0 && ls.wage[c] > levers[cfg.b64[econ_config::bl::CONS_MASON_TRIG]] * ls.wage[e] => Some(c),
        _ => None,
    };
    let mut leaving = vec![0.0; nk];
    let mut moves = vec![0.0; l.edges.len()];
    for (e, edge) in l.edges.iter().enumerate() {
        let x = expected(edge.to) - expected(edge.from) - ls.edge_ratio0[e];
        let pull = l.p.mobility_base + edge.elast * x + l.p.shortage_pull * (1.0 - ls.rho[edge.to]);
        let scale = if edge.factory {
            levers[c.factory_entry].max(0.0)
        } else if edge.upgrading {
            levers[c.train_scale].max(0.0)
        } else {
            1.0
        };
        let max_flow = if mason_to == Some(edge.to) { edge.max_flow.max(mason) } else { edge.max_flow };
        moves[e] = max_flow * pull.clamp(0.0, 1.0) * scale;
        leaving[edge.from] += moves[e];
    }
    for (e, edge) in l.edges.iter().enumerate() {
        let k = edge.from;
        let surplus = ls.unemployed[k] + ls.informal[k];
        // Shares above one are scaled down so a division never sends more than its surplus.
        let share = moves[e] / leaving[k].max(1.0);
        let movers = (share * surplus).min(ls.pop[k]);
        ls.pop[k] -= movers;
        let last = ls.pipeline[e].len() - 1;
        ls.pipeline[e][last] += movers;
    }

    // Wages: Lewis for the general pool (its pooled u), own-tier tightness for the educated divisions.
    let p = &l.p;
    let militancy = levers[c.militancy] + ext.map_or(0.0, |x| x.union_militancy);
    let u_gen = rates(cfg, ls).1;
    // Milestone 9.5 (D-212): indexation tapers in deep slack (off when `u_index_damp_start` is 0).
    let damp = if p.u_index_damp_start > 0.0 {
        (1.0 / (1.0 + p.u_index_damp_slope * (u_gen - p.u_index_damp_start).max(0.0))).max(p.u_index_damp_floor)
    } else {
        1.0
    };
    for (k, d) in l.divisions.iter().enumerate() {
        let u = if d.educated { rate(k) } else { u_gen };
        let thr = d.u_threshold;
        let psi = 1.0 / (1.0 + (p.kappa * (u - thr)).exp());
        let tight = psi * p.phi_u * (thr / u.max(0.015) - 1.0).max(0.0);
        let g = (p.phi_pi * levers[c.index_scale].max(0.0) * damp * m.pi_year + p.g_surp0 + tight + p.phi_tfp * ls.tfp_growth
            + p.phi_union * militancy * d.union_baseline)
            / 12.0;
        // A1 (D-303, `labour.wage_guard`): wage growth held to inflation plus productivity plus the margin.
        let guard = levers[cfg.b64[econ_config::bl::WAGE_GUARD]];
        let g = if guard > 0.0 { g.min((m.pi_year.max(0.0) + ls.tfp_growth.max(0.0) + guard) / 12.0) } else { g };
        ls.wage[k] = (ls.wage[k] * (1.0 + g)).max(levers[c.min_wage_rel] * m.cpi);
    }
}

/// Matching within the month. A division's own workers fill its jobs first. The general pool is one market: its
/// surplus above frictional unemployment fills any general division's shortage. An educated division's shortage
/// is filled by the surplus of educated divisions paid at least as much (over-qualified workers take the job).
/// Returns the jobs filled by division and each division's workers left without a job.
fn fill(cfg: &CompiledConfig, avail: &[f64], wanted: &[f64], lf: &[f64]) -> (Vec<f64>, Vec<f64>) {
    let divs = &cfg.labour.divisions;
    let nk = divs.len();
    let fric = cfg.labour.p.u_fric;
    let mut filled: Vec<f64> = (0..nk).map(|k| wanted[k].min(avail[k])).collect();
    let mut left: Vec<f64> = (0..nk).map(|k| avail[k] - filled[k]).collect();
    let spare = |k: usize, left: &[f64]| (left[k] - fric * lf[k]).max(0.0);
    // General pool.
    let short: f64 = (0..nk).filter(|&k| !divs[k].educated).map(|k| wanted[k] - filled[k]).sum();
    let surplus: f64 = (0..nk).filter(|&k| !divs[k].educated).map(|k| spare(k, &left)).sum();
    let moved = short.min(surplus);
    if moved > TINY {
        let give: Vec<f64> = (0..nk).map(|k| if divs[k].educated { 0.0 } else { moved * spare(k, &left) / surplus }).collect();
        for k in (0..nk).filter(|&k| !divs[k].educated) {
            filled[k] += moved * (wanted[k] - filled[k]) / short;
            left[k] -= give[k];
        }
    }
    // Educated divisions, best paid first; donors are paid at least as much.
    let mut order: Vec<usize> = (0..nk).filter(|&k| divs[k].educated).collect();
    order.sort_by(|a, b| divs[*b].wage_rel.total_cmp(&divs[*a].wage_rel));
    for &k in &order {
        let need = wanted[k] - filled[k];
        if need <= TINY {
            continue;
        }
        let donors: Vec<usize> =
            order.iter().copied().filter(|&j| j != k && divs[j].wage_rel >= divs[k].wage_rel).collect();
        let pool: f64 = donors.iter().map(|&j| spare(j, &left)).sum();
        let moved = need.min(pool);
        if moved <= TINY {
            continue;
        }
        let gives: Vec<(usize, f64)> = donors.iter().map(|&j| (j, moved * spare(j, &left) / pool)).collect();
        for (j, g) in gives {
            left[j] -= g;
        }
        filled[k] += moved;
    }
    (filled, left)
}

/// Urban agglomeration factor on productivity.
pub fn agglomeration(cfg: &CompiledConfig, ls: &LabourState, persons: &[f64]) -> f64 {
    let u = urban_share(cfg, persons);
    if ls.urban0 > TINY && u > TINY {
        (1.0 + cfg.labour.p.agglomeration * (u / ls.urban0).ln()).max(0.5)
    } else {
        1.0
    }
}

/// Steps productivity by recipe from base drift, education, foreign ownership and exporting. `fdi_share` is the
/// foreign-owned share of each recipe's capacity.
/// D-221: the month index (for the frontier), imported machinery as a share of capital a year and the development bank's lending as a
/// share of a year's GDP.
#[derive(Clone, Copy, Debug, Default)]
pub struct TfpIn {
    pub month: f64,
    pub mach_rate: f64,
    pub dfi_gdp: f64,
}

pub fn step_tfp(cfg: &CompiledConfig, ls: &mut LabourState, levers: &[f64], fdi_share: &[f64], output: &[f64], x: &TfpIn) {
    let c = &cfg.core;
    let p = &cfg.labour.p;
    let h_tech = educated_share(cfg, &ls.lf);
    let edu = h_tech - ls.edu_idx0;
    let bounded = levers[c.tfp_bounded] > 0.5;
    let (mut num, mut den) = (0.0, 0.0);
    for (r, rec) in cfg.recipes.iter().enumerate() {
        let s = cfg.sectors[cfg.goods[rec.output].sector.ix()].legacy;
        let base = p.tfp_g_base[s] * levers[c.tfp_base];
        let (e_t, f_t, l_t) = (
            p.tfp_beta_edu[s] * edu * levers[c.tfp_edu],
            p.tfp_beta_fdi[s] * fdi_share[r] * levers[c.tfp_fdi],
            p.tfp_beta_lbd[s] * ls.export_share[rec.output].clamp(0.0, 1.0) * levers[c.tfp_lbd],
        );
        // A19 (D-230): v3's education and land cores. `tfp.edu_feed` is the year-on-year rise in the mean years of schooling (the education
        // core's cohorts: the Plan's schools and teachers raise it), worth 0.04 of TFP growth per year of schooling gained (a Mincer return of
        // 7-10% less half for what the labour force's own educated share already carries); `tfp.land_feed` the rise in the share of land
        // under secure tenure, worth 0.25 of agricultural TFP growth per unit (Operation Barga: +28% rice yield for tenants reaching about
        // a third of the land; ESTIMATE). Both enter before the bound, so `gmax` still caps them.
        let feeds = (if levers[c.edu_feed_on] > 0.5 { 0.04 * levers[c.edu_feed] } else { 0.0 })
            + (if levers[c.land_feed_on] > 0.5 && s < 6 { 0.25 * levers[c.land_feed] } else { 0.0 });
        let mut g = e_t + f_t + l_t + feeds;
        if bounded {
            // class: 0 agriculture (legacy sectors 0-5), 1 manufacturing (6-8), 2 services and utilities (9-12).
            let class = if s < 6 { 0 } else if s < 9 { 1 } else { 2 };
            let (b_mach, b_lic) = [(0.02, 0.004), (0.06, 0.012), (0.03, 0.006)][class];
            g += levers[c.tfp_tech] * h_tech * (b_mach * x.mach_rate + b_lic * levers[c.tech_licence].clamp(0.0, 1.0));
            if class == 1 {
                // Disciplined directed credit (export test) adds, patronage subtracts: at 2% of GDP, +0.4% and -0.13% a year.
                g += levers[c.tfp_dfi] * 0.004 / 1.5 * (x.dfi_gdp / 0.02) * (2.0 * levers[c.dfi_test].clamp(0.0, 1.0) - 0.5);
            }
            let (a0, gmax) = [(levers[c.tfp_a0_other], levers[c.tfp_gmax_agri]), (levers[c.tfp_a0_mfg], levers[c.tfp_gmax_mfg]), (levers[c.tfp_a0_other], levers[c.tfp_gmax_serv])][class];
            let ratio = a0 * ls.tfp[r] / (1.0 + levers[c.tfp_front]).powf(x.month / 12.0);
            // The base drift stays as the 9B engine had it (so the neutral baseline is unchanged); the policy-linked terms are
            // bounded, and the total never passes gmax.
            g = (base + (1.0 - ratio).clamp(0.0, 1.0) * gmax * (g / gmax.max(TINY)).tanh()).min(gmax);
        } else {
            g = base + e_t + f_t + l_t + feeds;
        }
        ls.tfp[r] *= 1.0 + g / 12.0;
        num += g * output[r] * cfg.goods[rec.output].base_price;
        den += output[r] * cfg.goods[rec.output].base_price;
    }
    ls.tfp_growth = if den > TINY { num / den } else { 0.0 };
}

/// Effective productivity of each recipe: level times agglomeration.
pub fn effective_tfp(cfg: &CompiledConfig, ls: &LabourState, persons: &[f64]) -> Vec<f64> {
    let agg = agglomeration(cfg, ls, persons);
    ls.tfp.iter().map(|t| t * agg).collect()
}

/// Wage cost per unit of output and its split by division (shares of the unit wage).
pub fn unit_wages(cfg: &CompiledConfig, ls: &LabourState, tfp: &[f64]) -> (Vec<f64>, Vec<Vec<(LabourId, f64)>>) {
    let mut unit = Vec::with_capacity(cfg.recipes.len());
    let mut split = Vec::with_capacity(cfg.recipes.len());
    for (r, rec) in cfg.recipes.iter().enumerate() {
        let parts: Vec<(LabourId, f64)> =
            rec.labour_mix.iter().map(|&(k, s)| (k, s * ls.wage[k.ix()])).collect();
        let total: f64 = parts.iter().map(|x| x.1).sum();
        unit.push(rec.wage_per_unit * total / tfp[r].max(TINY));
        split.push(parts.iter().map(|&(k, x)| (k, x / total.max(TINY))).collect());
    }
    (unit, split)
}

/// Open unemployment rates: all, general pool, educated pool.
pub fn rates(cfg: &CompiledConfig, ls: &LabourState) -> (f64, f64, f64) {
    let (mut u, mut lf) = ([0.0; 2], [0.0; 2]);
    for (k, d) in cfg.labour.divisions.iter().enumerate() {
        u[d.educated as usize] += ls.unemployed[k];
        lf[d.educated as usize] += ls.lf[k];
    }
    let r = |a: f64, b: f64| if b > TINY { a / b } else { 0.0 };
    (r(u[0] + u[1], lf[0] + lf[1]), r(u[0], lf[0]), r(u[1], lf[1]))
}

/// Employment-weighted mean wage index (plant, construction and informal work).
pub fn mean_wage(ls: &LabourState) -> f64 {
    let w: f64 = ls.emp_formal.iter().zip(&ls.wage).map(|(e, w)| e * w).sum();
    let e: f64 = ls.emp_formal.iter().sum();
    if e > TINY { w / e } else { 1.0 }
}
