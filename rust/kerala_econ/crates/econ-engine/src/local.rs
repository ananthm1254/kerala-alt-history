//! A1 (1964 builds, D-273): local-body finance as a sub-treasury inside the Government's deposits, after Neon's design
//! (`collab/core-v3/gemini/raw/neon-answers-7.md`), simplified. Off unless `lb.on`.
//!
//! Ten buckets (five divisions, panchayats and municipalities) each hold a personal-deposit balance inside `gov` deposits. Own revenue
//! is a tax on households (a real `hh -> gov` flow); grants and Treasury loans are moves inside `gov` (no ledger posting); spending is
//! bought as goods through the Government's purchase vector. A bucket never spends more than it holds: debt service first, then spending
//! out of the month's inflow and a quarter of the gap between its cash and its floor (cash above the floor is spent down, below it rebuilt). The ledger gets only the external legs, so it closes as before.
use econ_config::CompiledConfig;
use econ_types::*;

const TINY: f64 = 1e-12;
/// Municipal population share by division (travancore, cochin, south malabar, north malabar, south canara): ESTIMATES round the 1961 urban shares.
const MUNI: [f64; 5] = [0.16, 0.21, 0.13, 0.13, 0.17];
/// Own revenue per head of a municipality over a panchayat (ESTIMATE: municipal rates 15% against 6% of rental value, denser rents).
const MUNI_REV_RATIO: f64 = 3.0;
/// Functional shares of spending (panchayat, municipality) and the goods each buys (name, weight); the wage part is bought as a labour-intensive service.
const FUNCS: [(f64, f64, [(&str, f64); 3]); 5] = [
    (0.40, 0.25, [("construction_utilities", 0.6), ("bricks_tiles_glass", 0.2), ("timber_bamboo", 0.2)]),
    (0.18, 0.22, [("construction_utilities", 0.5), ("electricity_dom", 0.2), ("bricks_tiles_glass", 0.3)]),
    (0.18, 0.12, [("plywood_paper_furn", 0.35), ("svc_personal_repair", 0.65), ("", 0.0)]),
    (0.12, 0.28, [("electricity_dom", 0.3), ("svc_personal_repair", 0.7), ("", 0.0)]),
    (0.12, 0.13, [("construction_utilities", 0.5), ("svc_trade_retail", 0.5), ("", 0.0)]),
];

fn weights(cfg: &CompiledConfig) -> (Vec<f64>, Vec<f64>) {
    let mut pop = [0.0; N_DIV];
    for t in &cfg.spatial.taluks {
        pop[t.division] += t.pop_share;
    }
    let tot: f64 = pop.iter().sum::<f64>().max(TINY);
    let (mut own, mut grant) = (vec![0.0; N_DIV * 2], vec![0.0; N_DIV * 2]);
    for d in 0..N_DIV {
        let p = pop[d] / tot;
        let m = MUNI[d];
        own[d * 2] = p * (1.0 - m);
        own[d * 2 + 1] = p * m * MUNI_REV_RATIO;
        grant[d * 2] = p * (1.0 - m);
        grant[d * 2 + 1] = p * m;
    }
    let (so, sg) = (own.iter().sum::<f64>().max(TINY), grant.iter().sum::<f64>().max(TINY));
    (own.iter().map(|x| x / so).collect(), grant.iter().map(|x| x / sg).collect())
}

/// The month: collects own revenue, moves grants and loans, pays debt service, spends. `gov_value` is the month's purchase vector by good.
pub(crate) fn step(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64], gov_value: &mut [f64]) {
    st.cluster.local.month = [0.0; 6];
    if levers[cfg.core.lb_on] < 0.5 || !cfg.spatial.on {
        return;
    }
    let c = &cfg.core;
    let (w_own, w_grant) = weights(cfg);
    let nb = N_DIV * 2;
    let gdp = st.fiscal.nominal_gdp.max(TINY);
    let own_total = (levers[c.lb_own] * levers[c.lb_tax_mult] * gdp).max(0.0);
    let grant_total = (levers[c.lb_grant] * levers[c.lb_purp] * gdp).max(0.0);
    let loan_total = (levers[c.lb_loan] / 12.0).max(0.0);
    let match_rate = levers[c.lb_match].max(0.0);
    let (rate, term) = (levers[c.lb_rate].max(0.0) / 12.0, levers[c.lb_term].max(1.0));
    let floor_m = levers[c.lb_floor].max(0.0);
    if gdp < 1.0 {
        return;
    }
    if st.cluster.local.buckets.len() != nb {
        // First month: each bucket opens with its floor, a month of the spending its inflows would fund (a carve-out of the Treasury's float).
        st.cluster.local.buckets = (0..nb)
            .map(|b| {
                let s = (own_total * w_own[b] + grant_total * w_grant[b]) * (1.0 + match_rate * 0.2);
                LocalBucket { cash: floor_m * s, debt: 0.0, arrears: 0.0, spend_ema: s }
            })
            .collect();
    }
    // Own revenue: a tax on households (the cells' wealth falls as for any payment to the Treasury).
    let wealth: f64 = st.hh_wealth.iter().map(|w| w.max(0.0)).sum();
    let own_total = own_total.min(0.5 * wealth);
    st.ledger.transfer(Institution::Hh, Institution::Gov, Instrument::Dep, own_total);
    for w in &mut st.hh_wealth {
        *w -= own_total * w.max(0.0) / wealth.max(TINY);
    }
    let (mut grants, mut loans, mut ds_paid, mut spend_all) = (0.0, 0.0, 0.0, 0.0);
    let mut by_good = vec![0.0; gov_value.len()];
    for b in 0..nb {
        let tier = b % 2;
        let lb = &mut st.cluster.local.buckets[b];
        let own = own_total * w_own[b];
        let plan0 = own + grant_total * w_grant[b];
        // The matching grant on the capital works the bucket funds from its own revenue (roads, water, markets: the capital shares).
        let capital_share: f64 = FUNCS.iter().take(2).map(|f| if tier == 0 { f.0 } else { f.1 }).sum::<f64>() + if tier == 0 { FUNCS[4].0 } else { FUNCS[4].1 };
        let matched = match_rate * own * capital_share;
        let grant = grant_total * w_grant[b] + matched;
        let loan = loan_total * w_grant[b];
        // Debt service first, out of what the bucket holds and receives.
        let interest = lb.debt * rate;
        let amort = lb.debt / term;
        let avail0 = lb.cash + own + grant + loan;
        let ds = (interest + amort + lb.arrears).min(avail0);
        let due = interest + amort + lb.arrears;
        lb.arrears = (due - ds).max(0.0);
        let amort_paid = (ds - interest.min(ds)).max(0.0).min(amort);
        lb.debt = (lb.debt + loan - amort_paid).max(0.0);
        let avail = avail0 - ds;
        let floor = floor_m * lb.spend_ema;
        let spend = (own + grant + loan - ds + 0.25 * (lb.cash - floor)).clamp(0.0, avail);
        lb.cash = avail - spend;
        lb.spend_ema += 0.2 * (spend - lb.spend_ema);
        let _ = plan0;
        grants += grant;
        loans += loan;
        ds_paid += ds;
        spend_all += spend;
        for (f, sh) in FUNCS.iter().enumerate() {
            let w = if tier == 0 { sh.0 } else { sh.1 };
            let _ = f;
            let tot: f64 = sh.2.iter().filter(|g| !g.0.is_empty() && cfg.good_id(g.0).is_some()).map(|g| g.1).sum::<f64>().max(TINY);
            for (name, gw) in sh.2.iter().filter(|g| !g.0.is_empty()) {
                if let Some(g) = cfg.good_id(name) {
                    by_good[g] += spend * w * gw / tot;
                }
            }
        }
    }
    // The grants and loans are the Treasury's own: the central purchases give up what the Treasury hands over (`lb.carve`), so that
    // switching the local bodies on does not add the grants to the Treasury's spending. The rest of the local spending is the new tax.
    let central: f64 = gov_value.iter().sum();
    let carve = (levers[c.lb_carve].clamp(0.0, 1.0) * (grants + loans - ds_paid).max(0.0)).min(0.9 * central);
    if central > TINY && carve > 0.0 {
        let f = 1.0 - carve / central;
        gov_value.iter_mut().for_each(|x| *x *= f);
    }
    for (g, v) in by_good.iter().enumerate() {
        gov_value[g] += v;
    }
    let l = &mut st.cluster.local;
    l.cum[0] += own_total;
    l.cum[1] += grants;
    l.cum[2] += loans;
    l.cum[3] += ds_paid;
    l.cum[4] += spend_all;
    l.month = [own_total, grants, loans, ds_paid, spend_all, carve];
}

/// Cash, debt and arrears at month end.
pub(crate) fn report(st: &EconState) -> Vec<f64> {
    let l = &st.cluster.local;
    if l.buckets.is_empty() {
        return Vec::new();
    }
    let mut v = l.month.to_vec();
    v.push(l.buckets.iter().map(|b| b.cash).sum());
    v.push(l.buckets.iter().map(|b| b.debt).sum());
    v.push(l.buckets.iter().map(|b| b.arrears).sum());
    v
}
