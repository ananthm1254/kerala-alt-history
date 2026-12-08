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

/// What the month's local bodies hand the rest of the tick (v2): their payroll (paid with the public bill) and the own-revenue heads the
/// households paid (credited against the Treasury's household tax when `lb.carve_own`).
#[derive(Default)]
pub(crate) struct LocalMonth {
    pub wages: f64,
    pub hh_credit: f64,
}

/// The month: collects own revenue, moves grants and loans, pays debt service, spends. `gov_value` is the month's purchase vector by good.
pub(crate) fn step(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64], gov_value: &mut [f64]) -> LocalMonth {
    st.cluster.local.month = [0.0; 6];
    st.b65b.lb_out.clear();
    if levers[cfg.core.lb_on] < 0.5 || !cfg.spatial.on {
        return LocalMonth::default();
    }
    if cfg.lever_id("lb.v2_on").is_some_and(|i| levers[i] > 0.5) {
        return step_v2(cfg, st, levers, gov_value);
    }
    step_v1(cfg, st, levers, gov_value);
    LocalMonth::default()
}

fn step_v1(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64], gov_value: &mut [f64]) {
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

fn lv(cfg: &CompiledConfig, levers: &[f64], name: &str, default: f64) -> f64 {
    cfg.lever_id(name).map_or(default, |i| levers[i])
}

/// 1965 builds A9 (V3-477, D-307): v2. Neon's design (`neon-answers-7.md`) with the numbers in `local_bodies.toml`:
/// - five own-revenue heads on the engine's own bases (house tax on rents, profession tax on the non-farm classes' last-month income, land
///   cess on farm output, entertainment tax, vehicle fees), scaled once at the first v2 month to `lb.own_gdp` of GDP (kappa), then moving
///   with their bases and rates; the motor vehicle tax compensation is a grant (inside `gov`);
/// - grants in three streams: the statutory basic-tax grant (protected), purpose grants and matching grants, the last two cut by the
///   squeeze (central cash below its floor) in that order; overdue debt service is attached from the grants first (Section 4);
/// - Treasury loans blocked while the debt-service or debt cap is breached; municipalities may borrow from banks (`lb.bank_borrow_on`,
///   GovBond held by the banks within their bond room; the centre pays the banks' bond interest, the bucket repays it inside `gov`);
/// - spending by function, each with its wage share paid as local payroll with the public bill, the rest bought as goods;
/// - corporation upgrades from their levers' months; the carve-out of the households' heads from the Treasury's household tax
///   (`lb.carve_own`) and of the Treasury's grants and own-funded spending from the central purchases (`lb.carve`), so that switching v2
///   on neither taxes the households twice nor adds to the Government's spending.
fn step_v2(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64], gov_value: &mut [f64]) -> LocalMonth {
    let p = &cfg.local_bodies;
    let c = &cfg.core;
    let nb = N_DIV * 2;
    let gdp = st.fiscal.nominal_gdp.max(TINY);
    if gdp < 1.0 {
        return LocalMonth::default();
    }
    let ym = f64::from(st.year) * 100.0 + f64::from(st.month);
    // Municipal shares with the corporations in force.
    let mut ms = p.muni_pop_share;
    let mut rate_mult = [1.0; N_DIV];
    for k in &p.corporation {
        if k.division < N_DIV && ym + 0.5 >= lv(cfg, levers, &k.from_lever, 999912.0) {
            ms[k.division] = (ms[k.division] + k.add_muni_share).clamp(0.0, 0.95);
            rate_mult[k.division] *= k.rate_mult.max(0.0);
        }
    }
    let mut pop = [0.0; N_DIV];
    for t in &cfg.spatial.taluks {
        pop[t.division] += t.pop_share;
    }
    let ptot: f64 = pop.iter().sum::<f64>().max(TINY);
    pop.iter_mut().for_each(|x| *x /= ptot);
    // Last month's output value by good list (Rs lakh).
    let val = |names: &[String]| -> f64 {
        names
            .iter()
            .filter_map(|n| cfg.good_id(n))
            .map(|g| st.good_prev_output.get(g).copied().unwrap_or(0.0).max(0.0) * st.good_price.get(g).copied().unwrap_or(0.0).max(0.0))
            .sum()
    };
    let (rent, farm, ent, trans, veh) = (val(&p.rent_goods), val(&p.farm_goods), val(&p.ent_goods), val(&p.transport_goods), val(&p.vehicle_goods));
    // Bucket weights: population by tier, rents and entertainment tilted to towns.
    let bw = |muni_w: f64| -> Vec<f64> {
        let v: Vec<f64> = (0..nb).map(|b| pop[b / 2] * if b % 2 == 0 { 1.0 - ms[b / 2] } else { ms[b / 2] * muni_w }).collect();
        let t: f64 = v.iter().sum::<f64>().max(TINY);
        v.iter().map(|x| x / t).collect()
    };
    let (w_pop, w_rent, w_ent) = (bw(1.0), bw(p.muni_rent_ratio), bw(p.ent_muni_weight));
    // Non-farm classes' last-month income by division and tier (settlement 0 = panchayat, towns and cities = municipality).
    let m = (st.month - 1) as usize;
    let slot = (m + RING - 1) % RING;
    let mut nonfarm = vec![0.0; nb];
    for i in 0..N_CELLS {
        let (d, set, _, k) = cell_dims(i);
        if k >= 3 {
            nonfarm[d * 2 + usize::from(set > 0)] += st.hh_inc_ring.get(i * RING + slot).copied().unwrap_or(0.0).max(0.0);
        }
    }
    let mut heads = vec![[0.0; 5]; nb];
    for b in 0..nb {
        let (d, t) = (b / 2, b % 2);
        let eff = p.coll_eff[t];
        let rm = if t == 1 { rate_mult[d] } else { 1.0 };
        heads[b][0] = p.house_rate[t] * rm * eff * rent * w_rent[b];
        heads[b][1] = p.prof_rate[t] * rm * eff * nonfarm[b];
        heads[b][2] = if t == 0 { p.land_cess_rate * p.land_rev_share * eff * farm * pop[d] } else { 0.0 };
        heads[b][3] = p.ent_rate * p.ent_base_share * eff * ent * w_ent[b];
        heads[b][4] = p.veh_fee_rate * eff * trans * w_pop[b];
    }
    let raw: f64 = heads.iter().map(|h| h.iter().sum::<f64>()).sum();
    let lb = &mut st.b65b;
    if lb.lb_kappa <= 0.0 && raw > TINY {
        lb.lb_kappa = levers[c.lb_own].max(0.0) * gdp / raw;
    }
    let kappa = lb.lb_kappa * levers[c.lb_tax_mult].max(0.0);
    // Own revenue: a tax on households, at most half their wealth.
    let wealth: f64 = st.hh_wealth.iter().map(|w| w.max(0.0)).sum();
    let own_raw = kappa * raw;
    let scale = if own_raw > TINY { own_raw.min(0.5 * wealth) / own_raw } else { 0.0 };
    let own_b: Vec<f64> = heads.iter().map(|h| kappa * scale * h.iter().sum::<f64>()).collect();
    let own_total: f64 = own_b.iter().sum();
    st.ledger.transfer(Institution::Hh, Institution::Gov, Instrument::Dep, own_total);
    for w in &mut st.hh_wealth {
        *w -= own_total * w.max(0.0) / wealth.max(TINY);
    }
    let mut head_tot = [0.0; 5];
    for h in &heads {
        for j in 0..5 {
            head_tot[j] += kappa * scale * h[j];
        }
    }
    // Motor vehicle tax compensation (intra-Government).
    let mvtc = p.mvtc_share * p.mvt_rate * (veh + trans);
    // Grants and the squeeze.
    let (_, w_grant) = weights(cfg);
    let grant_total = (levers[c.lb_grant] * levers[c.lb_purp] * gdp).max(0.0);
    let bucket_cash: f64 = st.cluster.local.buckets.iter().map(|b| b.cash).sum();
    let central_cash = st.ledger.get(Institution::Gov, Instrument::Dep) - bucket_cash;
    let floor = p.central_cash_floor_months.max(0.0) * gov_value.iter().sum::<f64>();
    let phi = if floor > TINY { ((floor - central_cash) / floor).clamp(0.0, 1.0) } else { 0.0 };
    let cut_max = p.squeeze_cut_max.clamp(0.0, 1.0);
    let (m_cut, p_cut) = (cut_max * (2.0 * phi).min(1.0), cut_max * (2.0 * phi - 1.0).max(0.0));
    let match_rate = levers[c.lb_match].max(0.0);
    let (rate, term) = (levers[c.lb_rate].max(0.0) / 12.0, levers[c.lb_term].max(1.0));
    let floor_m = levers[c.lb_floor].max(0.0);
    let loan_total = (levers[c.lb_loan] / 12.0).max(0.0);
    let bank_on = lv(cfg, levers, "lb.bank_borrow_on", 0.0) > 0.5;
    let bond_rate = econ_finance::rates(cfg, levers).bond.max(0.0) / 12.0;
    let mut bank_room = if bank_on { econ_finance::bond_room(cfg, &st.ledger, &st.finance, levers) } else { 0.0 };
    // Opening buckets (as v1) and the twelve-month rings.
    if st.cluster.local.buckets.len() != nb {
        st.cluster.local.buckets = (0..nb)
            .map(|b| {
                let s = (own_b[b] + grant_total * w_grant[b]) * (1.0 + match_rate * 0.2);
                LocalBucket { cash: floor_m * s, debt: 0.0, arrears: 0.0, spend_ema: s }
            })
            .collect();
    }
    let lb = &mut st.b65b;
    if lb.lb_ring.len() != nb * RING {
        lb.lb_ring = (0..nb * RING).map(|j| own_b[j / RING] + p.btg_share * grant_total * w_grant[j / RING]).collect();
        lb.lb_own_ring = (0..nb * RING).map(|j| own_b[j / RING]).collect();
        lb.lb_bank_debt = vec![0.0; nb];
    }
    let mut out = LocalMonth::default();
    let (mut grants, mut loans, mut ds_paid, mut spend_all, mut attached, mut bank_new, mut blocked) = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0);
    let mut by_good = vec![0.0; gov_value.len()];
    let mut mvtc_paid = 0.0;
    for b in 0..nb {
        let t = b % 2;
        let own = own_b[b];
        let shares = &p.func_share[t];
        let capital_share = shares[0] + shares[1] + shares[4];
        let btg = p.btg_share * grant_total * w_grant[b];
        let purp = (1.0 - p.btg_share) * grant_total * w_grant[b] * (1.0 - p_cut);
        let matched = match_rate * own * capital_share * (1.0 - m_cut);
        let tier_w: f64 = (0..nb).filter(|j| j % 2 == t).map(|j| w_pop[j]).sum::<f64>().max(TINY);
        let mv = mvtc * if t == 1 { p.mvtc_muni } else { 1.0 - p.mvtc_muni } * w_pop[b] / tier_w;
        let bucket = &mut st.cluster.local.buckets[b];
        // The attachment: overdue debt service comes out of the grants before they reach the bucket.
        let gross = btg + purp + matched + mv;
        let att = bucket.arrears.min(gross);
        bucket.arrears -= att;
        let grant = gross - att;
        attached += att;
        // Caps on new borrowing: annual debt service against 12 months' own revenue and statutory grants; debt against own revenue.
        let rev12: f64 = lb.lb_ring[b * RING..(b + 1) * RING].iter().sum();
        let own12: f64 = lb.lb_own_ring[b * RING..(b + 1) * RING].iter().sum();
        let debt_all = bucket.debt + lb.lb_bank_debt[b];
        let ds_year = 12.0 * (bucket.debt * rate + bucket.debt / term + lb.lb_bank_debt[b] * (bond_rate + 1.0 / term));
        let capped = ds_year > p.ds_cap_share * rev12 || debt_all > p.debt_rev_cap * own12;
        let loan = if capped { 0.0 } else { loan_total * w_grant[b] };
        if capped {
            blocked += 1.0;
        }
        let bank = if bank_on && t == 1 && !capped {
            let want = p.bank_capex_share * capital_share * bucket.spend_ema;
            let x = want.min(bank_room).max(0.0);
            bank_room -= x;
            x
        } else {
            0.0
        };
        if bank > 0.0 {
            st.ledger.issue(Institution::Bank, Institution::Gov, Instrument::GovBond, bank);
            st.ledger.issue(Institution::Gov, Institution::Bank, Instrument::Dep, bank);
            lb.lb_bank_debt[b] += bank;
            bank_new += bank;
        }
        // Debt service first: Treasury loans, then the bank debt (interest repaid to the centre, principal to the banks).
        let interest = bucket.debt * rate;
        let amort = bucket.debt / term;
        let (b_int, b_amort) = (lb.lb_bank_debt[b] * bond_rate, lb.lb_bank_debt[b] / term);
        let avail0 = bucket.cash + own + grant + loan + bank;
        let due = interest + amort + bucket.arrears;
        let ds = due.min(avail0);
        bucket.arrears = (due - ds).max(0.0);
        let amort_paid = (ds - interest.min(ds)).max(0.0).min(amort);
        bucket.debt = (bucket.debt + loan - amort_paid).max(0.0);
        let bank_ds = (b_int + b_amort).min((avail0 - ds).max(0.0));
        let bank_amort_paid = (bank_ds - b_int.min(bank_ds)).max(0.0);
        if bank_amort_paid > 0.0 {
            st.ledger.issue(Institution::Bank, Institution::Gov, Instrument::GovBond, -bank_amort_paid);
            st.ledger.issue(Institution::Gov, Institution::Bank, Instrument::Dep, -bank_amort_paid);
            lb.lb_bank_debt[b] = (lb.lb_bank_debt[b] - bank_amort_paid).max(0.0);
        }
        let ds_all = ds + bank_ds;
        let avail = avail0 - ds_all;
        let fl = floor_m * bucket.spend_ema;
        let spend = (own + grant + loan + bank - ds_all + 0.25 * (bucket.cash - fl)).clamp(0.0, avail);
        bucket.cash = avail - spend;
        bucket.spend_ema += 0.2 * (spend - bucket.spend_ema);
        grants += grant;
        mvtc_paid += mv;
        loans += loan + bank;
        ds_paid += ds_all;
        spend_all += spend;
        // Functions: wages with the public bill, the rest goods.
        for (f, sh) in shares.iter().enumerate() {
            let x = spend * sh;
            let wage = x * p.func_wage[f].clamp(0.0, 1.0);
            out.wages += wage;
            let goods = p.func_goods.get(f).map(|v| v.as_slice()).unwrap_or(&[]);
            let tot: f64 = goods.iter().filter(|g| cfg.good_id(&g.0).is_some()).map(|g| g.1).sum::<f64>();
            if tot <= TINY {
                out.wages += x - wage;
                continue;
            }
            for (name, gw) in goods {
                if let Some(g) = cfg.good_id(name) {
                    by_good[g] += (x - wage) * gw / tot;
                }
            }
        }
        // The rings.
        let slot = (lb.lb_ring_n as usize) % RING;
        lb.lb_ring[b * RING + slot] = own + btg;
        lb.lb_own_ring[b * RING + slot] = own;
    }
    lb.lb_ring_n = lb.lb_ring_n.wrapping_add(1);
    // The carve-out: the central purchases give up the Treasury's own money handed over (grants, compensation, loans net of debt
    // service) and, with `lb.carve_own`, the own-revenue heads the 1961 consolidated budget already held; the households' Treasury tax
    // is credited with the heads they paid. Bank borrowing is new money and stays.
    let carve_own = lv(cfg, levers, "lb.carve_own", 1.0).clamp(0.0, 1.0);
    let central: f64 = gov_value.iter().sum();
    let treasury_net = (grants + (loans - bank_new) - ds_paid).max(0.0) + carve_own * own_total;
    let carve = (levers[c.lb_carve].clamp(0.0, 1.0) * treasury_net).min(0.9 * central);
    if central > TINY && carve > 0.0 {
        let f = 1.0 - carve / central;
        gov_value.iter_mut().for_each(|x| *x *= f);
    }
    for (g, v) in by_good.iter().enumerate() {
        gov_value[g] += v;
    }
    out.hh_credit = carve_own * own_total;
    let l = &mut st.cluster.local;
    l.cum[0] += own_total;
    l.cum[1] += grants;
    l.cum[2] += loans;
    l.cum[3] += ds_paid;
    l.cum[4] += spend_all;
    l.month = [own_total, grants, loans, ds_paid, spend_all, carve];
    let bank_debt: f64 = st.b65b.lb_bank_debt.iter().sum();
    st.b65b.lb_out = vec![
        head_tot[0], head_tot[1], head_tot[2], head_tot[3], head_tot[4], mvtc_paid, attached, phi, blocked, bank_new, bank_debt, out.wages,
        out.hh_credit, st.b65b.lb_kappa,
    ];
    out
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
