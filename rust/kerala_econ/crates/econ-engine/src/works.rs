//! The money side of construction projects (`econ-construction` holds the physical rules).
//!
//! Before income: each running project's crew and money set the speed it can work at this month (`v_lab`); the
//! crew is paid at that speed, imported machinery is paid abroad and design fees go to the pool company, and the
//! materials at that speed join final demand. After clearing: the scarcest material sets the speed achieved
//! (`v`); materials are paid for at that speed and what was delivered beyond it goes back to stock. A project
//! under the stall threshold makes no progress and takes no materials. Finished projects become plant, dwellings
//! or public works.
use econ_config::CompiledConfig;
use econ_construction as cons;
use econ_firms as firms;
use econ_types::*;
use econ_world as world;

use crate::shocks;
use crate::capital::Month;
use crate::external_flow;

const TINY: f64 = 1e-12;
use Institution::*;
use Instrument::*;

/// The month's construction payments by flow, posted to the ledger in one entry each (many small postings would
/// pile up rounding in the instrument rows).
#[derive(Default)]
struct Postings {
    firm_hh: f64,
    gov_hh: f64,
    gov_firm: f64,
    hh_firm: f64,
    abroad_firm: f64,
    abroad_gov: f64,
    abroad_hh: f64,
    hh_paid: f64,
}

impl Postings {
    fn post(self, st: &mut EconState) {
        st.ledger.transfer(Firm, Hh, Dep, self.firm_hh);
        st.ledger.transfer(Gov, Hh, Dep, self.gov_hh);
        st.ledger.transfer(Gov, Firm, Dep, self.gov_firm);
        st.ledger.transfer(Hh, Firm, Dep, self.hh_firm);
        external_flow(st, Firm, -self.abroad_firm);
        external_flow(st, Gov, -self.abroad_gov);
        external_flow(st, Hh, -self.abroad_hh);
        hh_pay(st, self.hh_paid);
    }
}

#[derive(Default)]
pub(crate) struct Works {
    /// The engine's seed (Milestone 9D project execution shocks).
    pub seed: u64,
    /// Material units the projects asked for at their crew speed, by good.
    pub units: Vec<f64>,
    /// Paid this month, Rs lakh, and of it by the government.
    pub spend: f64,
    pub gov_spend: f64,
    /// Direct turnkey payments abroad.
    pub fx: f64,
    pub real_work: f64,
    pub stalled: usize,
    pub mothballed: usize,
    pub scrapped: usize,
    pub scrapped_value: f64,
    /// D-240: bridging loans drawn this month (Rs lakh).
    pub bridged: f64,
    pub material_fill: f64,
    /// D-232: `construction.company_plant_fix` is on this month.
    pub company_plant: bool,
    /// D-240: `construction.bridge_loan` is on this month.
    pub bridge: bool,
    /// A14 (`credit.cap_all`): each bank's capped room for the bridge loans (empty = no limit).
    pub bridge_room: Vec<f64>,
    /// A1 (D-304, `construction.mob_advance`): the advance share on new projects; and advances paid and worked off this month.
    pub mob_adv: f64,
    pub adv_paid: f64,
    pub adv_recouped: f64,
}

/// Persons the running projects' crews need at full speed.
pub(crate) fn crew_demand(cfg: &CompiledConfig, st: &EconState) -> Vec<f64> {
    let mut out = vec![0.0; cfg.labour.divisions.len()];
    for p in st.construction.projects.iter().filter(|p| cons::active(p)) {
        cons::crew_persons(cfg, p, &mut out);
    }
    out
}

/// Takes `amount` from a household-owned project's payers: cells' wealth, pro rata to what is positive.
fn hh_pay(st: &mut EconState, amount: f64) {
    let total: f64 = st.hh_wealth.iter().map(|w| w.max(0.0)).sum();
    for w in &mut st.hh_wealth {
        *w -= amount * w.max(0.0) / total.max(TINY);
    }
}

/// Before income: speeds the crew and money allow, crew wages, machinery imports and design fees.
pub(crate) fn start_month(cfg: &CompiledConfig, st: &mut EconState, m: &mut Month, w: &mut Works) {
    let ng = cfg.goods.len();
    w.units = vec![0.0; ng];
    w.material_fill = 1.0;
    let pool = firms::pool_index(cfg, &st.finance.companies);
    let burn = cfg.construction.p.overhead_burn_rate;
    let cp = &cfg.construction.p;
    let lifecycle = cp.lifecycle_on;
    let mut headroom = if cfg.world.fx.waterfall_on {
        world::tier_headroom(cfg, &st.world, world::usable_reserves(cfg, &st.world, st.ledger.get(Rbk, Fx)), 3)
    } else {
        (world::fx_headroom(cfg, world::usable_reserves(cfg, &st.world, st.ledger.get(Rbk, Fx))) - st.food_import_bill).max(0.0)
    };
    // Money each company has left for its projects this month.
    let mut cash: Vec<f64> = st.finance.companies.iter().map(|c| c.deposits.max(0.0)).collect();
    let mut hh_cash = st.ledger.get(Hh, Dep).max(0.0);
    let projects = std::mem::take(&mut st.construction.projects);
    let mut kept = Vec::with_capacity(projects.len());
    let mut post = Postings::default();
    for mut p in projects {
        p.v_lab = 0.0;
        p.v = 0.0;
        if !cons::active(&p) {
            if p.mothballed {
                if lifecycle {
                    p.mothball_age += 1;
                    if p.mothball_age > cp.scrap_after_mothball {
                        // Scrapped: the work done is written off (it was paid for as it went; nothing is owed).
                        w.scrapped += 1;
                        w.scrapped_value += p.real_spent;
                        continue;
                    }
                }
                // A mothballed project restarts once its owner can pay a month of it (and, under the
                // lifecycle, once its materials are to be had).
                let parts = cons::parts(cfg, &p, &st.good_price, &st.labour.wage);
                let need = parts.total();
                let can = match p.owner {
                    0 => cash[p.company] >= need,
                    2 => hh_cash >= need,
                    _ => true,
                };
                if can && (!lifecycle || p.last_fill >= cp.restart_fill) {
                    p.mothballed = false;
                    p.no_money_months = 0;
                    p.mothball_age = 0;
                    p.stall_months = 0;
                } else {
                    if lifecycle {
                        // A watchman's share of the crew stays on the books; materials orders are released.
                        let want = parts.crew * cp.mothball_overhead;
                        let pay = match p.owner {
                            0 => want.min(cash[p.company].max(0.0)),
                            2 => want.min(hh_cash.max(0.0)),
                            _ => want,
                        };
                        match p.owner {
                            0 => {
                                st.finance.companies[p.company].deposits -= pay;
                                cash[p.company] -= pay;
                                post.firm_hh += pay;
                                m.companies[p.company].capex += pay;
                            }
                            1 => {
                                post.gov_hh += pay;
                                w.gov_spend += pay;
                            }
                            _ => {
                                post.hh_paid += pay;
                                hh_cash -= pay;
                            }
                        }
                        m.construction_wages += pay;
                        p.spent += pay;
                        w.spend += pay;
                        m.investment += pay;
                    }
                    w.mothballed += 1;
                    kept.push(p);
                    continue;
                }
            } else {
                kept.push(p);
                continue;
            }
        }
        let mut parts = cons::parts(cfg, &p, &st.good_price, &st.labour.wage);
        // Milestone 9D: a cost overrun scales the month's crew, design and machinery (and the materials, when paid).
        if shocks::project_on(cfg) {
            let ex = shocks::exec(cfg, w.seed, st.month_idx, &p);
            parts.crew *= ex.cost;
            parts.design *= ex.cost;
            parts.fx *= ex.cost;
        }
        let full = parts.total();
        let mut v = cons::crew_speed(cfg, &p, &st.labour.rho).min(1.0);
        // After a stall only part of the crew is kept on site.
        if p.stall_months > 0 {
            v = v.min(burn);
        }
        // D-240 (`construction.bridge_loan`): a company short of a month's cost for a project under way borrows the gap as a term loan,
        // the work done standing as collateral (its plant and the project's spend, times its leverage cap, less its debts). Without it a
        // new company (no plant yet) cannot borrow, and a project 99% done is mothballed and scrapped for want of 1%.
        if w.bridge && p.owner == 0 && cash[p.company] < full {
            let c = &st.finance.companies[p.company];
            let room = c.max_leverage * (firms::capital_value(cfg, c) * st.cpi.max(TINY) + p.spent) - c.wc_loan - c.term_loan;
            let mut need = (full - cash[p.company]).min(room.max(0.0));
            let b = c.bank;
            if let Some(r) = w.bridge_room.get(b) {
                need = need.min(r.max(0.0));
            }
            if need > 1e-9 {
                crate::capital::lend(st, p.company, need, true);
                if let Some(r) = w.bridge_room.get_mut(b) {
                    *r -= need;
                }
                cash[p.company] += need;
                w.bridged += need;
            }
        }
        let funds = match p.owner {
            0 => cash[p.company],
            2 => hh_cash,
            _ => f64::INFINITY,
        };
        let fin = (funds / full.max(TINY)).min(1.0);
        if fin < 1e-9 {
            p.no_money_months += 1;
            if p.no_money_months >= cfg.construction.p.mothball_months {
                p.mothballed = true;
                w.mothballed += 1;
            }
            kept.push(p);
            continue;
        }
        p.no_money_months = 0;
        v = v.min(fin);
        if parts.fx > TINY {
            let fx = (headroom / (parts.fx * v).max(TINY)).min(1.0);
            if fx < 1.0 {
                m.fx_bound = true;
            }
            v *= fx;
        }
        p.v_lab = v;
        let (crew, design, fx) = (parts.crew * v, parts.design * v, parts.fx * v);
        headroom -= fx;
        w.fx += fx;
        // A1 (D-304, `construction.mob_advance`): at a project's first month of work its owner pays the contractors (the pool company)
        // the advance share of its value, as far as its money allows after the month's bill (the Treasury always can). The contractors
        // then pay a share of each month's bill out of the advances they hold (the advance share of the whole bill, materials included,
        // drawn on the crew, design and machinery part) until the advances are worked off; with the lever off, the rest at once.
        let bill = crew + design + fx;
        let own = p.owner == 0 && p.company == pool;
        if w.mob_adv > 0.0 && !own && p.spent <= TINY && p.progress <= TINY {
            let left = match p.owner {
                0 => (cash[p.company] - bill - parts.materials * v).max(0.0),
                2 => (hh_cash - bill - parts.materials * v).max(0.0),
                _ => f64::INFINITY,
            };
            let adv = (w.mob_adv * p.value).min(left);
            if adv > TINY {
                match p.owner {
                    0 => {
                        st.finance.companies[p.company].deposits -= adv;
                        cash[p.company] -= adv;
                    }
                    1 => {
                        post.gov_firm += adv;
                        w.gov_spend += adv;
                    }
                    _ => {
                        post.hh_firm += adv;
                        post.hh_paid += adv;
                        hh_cash -= adv;
                    }
                }
                st.finance.companies[pool].deposits += adv;
                st.b65.cons_advance += adv;
                w.adv_paid += adv;
            }
        }
        let f = if st.b65.cons_advance > TINY && bill > TINY && !own {
            let rate = if w.mob_adv > 0.0 { w.mob_adv } else { 1.0 };
            let s = (rate * parts.total() * v).min(bill).min(st.b65.cons_advance);
            st.b65.cons_advance -= s;
            w.adv_recouped += s;
            st.finance.companies[pool].deposits -= s;
            s / bill
        } else {
            0.0
        };
        let g = 1.0 - f;
        // Design fees go to the pool company (professional services); machinery is paid abroad.
        match p.owner {
            0 => {
                let c = &mut st.finance.companies[p.company];
                c.deposits -= bill * g;
                cash[p.company] -= bill * g + parts.materials * v;
                post.firm_hh += crew;
                post.abroad_firm += fx;
                m.companies[p.company].capex += bill;
            }
            1 => {
                post.gov_hh += crew * g;
                post.gov_firm += design * g;
                post.abroad_gov += fx * g;
                post.firm_hh += crew * f;
                post.abroad_firm += fx * f;
                w.gov_spend += bill * g;
            }
            _ => {
                post.hh_firm += design * g;
                post.abroad_hh += fx * g;
                post.hh_paid += bill * g;
                post.firm_hh += crew * f;
                post.abroad_firm += fx * f;
                hh_cash -= bill * g + parts.materials * v;
            }
        }
        // Within the Firm sector the fee moves no ledger money; from outside it was transferred above.
        st.finance.companies[pool].deposits += design;
        m.construction_wages += crew;
        m.construction_fees += design;
        p.spent += crew + design + fx;
        w.spend += crew + design + fx;
        m.investment += crew + design + fx;
        let a = &cfg.construction.archetypes[p.archetype];
        for ((g, _), u) in a.bom.iter().zip(&p.mat_units) {
            w.units[*g] += u * v;
        }
        kept.push(p);
    }
    st.construction.projects = kept;
    post.post(st);
}

/// After clearing: speed achieved, materials paid, progress, finished projects. Returns what home industry was
/// paid by owners outside the Firm sector plus what companies paid suppliers (it joins the sector's takings).
pub(crate) fn finish_month(cfg: &CompiledConfig, st: &mut EconState, m: &mut Month, w: &mut Works, ratio: &[f64]) -> f64 {
    let thr = cfg.construction.p.stall_threshold;
    let cp = &cfg.construction.p;
    let mut home = 0.0;
    let projects = std::mem::take(&mut st.construction.projects);
    let mut kept = Vec::with_capacity(projects.len());
    let mut post = Postings::default();
    for mut p in projects {
        // The market fill of a project's materials, watched even while it is idle (restart test).
        let fill = cons::material_speed(cfg, &p, ratio);
        p.last_fill = fill;
        if p.v_lab <= 0.0 {
            kept.push(p);
            continue;
        }
        w.material_fill = w.material_fill.min(fill);
        let mut v = p.v_lab * fill;
        if cp.lifecycle_on {
            if p.stall_months > 0 {
                // Stalled: resumes once its materials fill to `restart_fill`, else mothballs after a while.
                if fill >= cp.restart_fill {
                    p.stall_months = 0;
                } else {
                    v = 0.0;
                    p.stall_months += 1;
                    w.stalled += 1;
                    if p.stall_months >= cp.mothball_after_stall {
                        p.mothballed = true;
                        p.mothball_age = 0;
                    }
                }
            } else if v < thr {
                v = 0.0;
                p.stall_months = 1;
                w.stalled += 1;
            }
        } else if v < thr {
            v = 0.0;
            p.stall_months += 1;
            w.stalled += 1;
        } else {
            p.stall_months = 0;
        }
        // Milestone 9D: a delay slows the work achieved (the crew was paid for the full month).
        let exec = shocks::project_on(cfg).then(|| shocks::exec(cfg, w.seed, st.month_idx, &p));
        if let Some(ex) = &exec {
            v *= ex.speed;
        }
        p.v = v;
        let a = &cfg.construction.archetypes[p.archetype];
        let mut paid = 0.0;
        let min = cfg.construction.p.speed_min_share;
        for ((g, share), u) in a.bom.iter().zip(&p.mat_units) {
            let delivered = u * p.v_lab * ratio[*g];
            // Minor materials are used as far as they were delivered.
            let used = if *share >= min { u * v } else { (u * v).min(delivered) };
            paid += used * st.good_price[*g];
            if cfg.goods[*g].storable {
                st.good_inventory[*g] += (delivered - used).max(0.0) * (1.0 - cfg.goods[*g].spoilage_rate);
            }
        }
        match p.owner {
            0 => {
                st.finance.companies[p.company].deposits -= paid;
                m.companies[p.company].capex += paid;
            }
            1 => {
                post.gov_firm += paid;
                w.gov_spend += paid;
            }
            _ => {
                post.hh_firm += paid;
                post.hh_paid += paid;
            }
        }
        home += paid;
        p.spent += paid;
        w.spend += paid;
        m.investment += paid;
        let real = v / p.months as f64 * p.value / p.cpi0.max(TINY);
        p.real_spent += real;
        w.real_work += real;
        p.progress += v / p.months as f64;
        if p.progress >= 1.0 - 1e-12 {
            match cons::finish(cfg, &mut st.construction, &p) {
                cons::Finished::Plant { company, recipe, real, taluk } => {
                    crate::xinv::note_finished(cfg, st, recipe, real);
                    firms::push_project_at(cfg, &mut st.finance.companies[company], recipe, real, 1, taluk);
                }
                cons::Finished::PublicPlant { recipe, real, taluk } => {
                    // The state's operator of the recipe: the company with the largest state share that runs it.
                    let owner = st
                        .finance
                        .companies
                        .iter()
                        .enumerate()
                        .filter(|(_, c)| c.facilities.iter().any(|f| f.recipe == recipe) || c.can_expand.contains(&recipe))
                        .max_by(|a, b| a.1.ownership[0].total_cmp(&b.1.ownership[0]))
                        .map(|x| x.0);
                    if let Some(k) = owner {
                        firms::push_project_at(cfg, &mut st.finance.companies[k], recipe, real, 1, taluk);
                    }
                }
                cons::Finished::Works if w.company_plant && p.owner == 0 && p.recipe.is_some() => {
                    // D-232: a company's civil or civic project (port, grid, water, hotels, shops, private schools and hospitals) is its plant.
                    let recipe = p.recipe.unwrap();
                    crate::xinv::note_finished(cfg, st, recipe, p.real_spent);
                    firms::push_project_at(cfg, &mut st.finance.companies[p.company], recipe, p.real_spent, 1, p.taluk);
                }
                cons::Finished::Dwellings | cons::Finished::Works => {}
            }
        } else {
            kept.push(p);
        }
    }
    st.construction.projects = kept;
    post.post(st);
    // What companies still owe their projects is kept out of the funds they can commit again.
    for c in &mut st.finance.companies {
        c.committed = 0.0;
    }
    for p in st.construction.projects.iter().filter(|p| p.owner == 0) {
        st.finance.companies[p.company].committed += (p.value - p.spent).max(0.0);
    }
    home
}

/// Opens a project for an owner (`company` is read for owner 0).
pub(crate) fn open(
    cfg: &CompiledConfig,
    st: &mut EconState,
    archetype: usize,
    owner: u8,
    company: usize,
    recipe: Option<usize>,
    value: f64,
    months: usize,
) {
    open_at(cfg, st, archetype, owner, company, recipe, value, months, None)
}

/// `open` for a plant in a taluk (Milestone 8; None = with the recipe's other plant).
#[allow(clippy::too_many_arguments)]
pub(crate) fn open_at(
    cfg: &CompiledConfig,
    st: &mut EconState,
    archetype: usize,
    owner: u8,
    company: usize,
    recipe: Option<usize>,
    value: f64,
    months: usize,
    taluk: Option<u16>,
) {
    if value <= TINY {
        return;
    }
    let mut p =
        cons::new_project(cfg, archetype, owner, company, recipe, value, months, &st.good_price, &st.labour.wage);
    p.cpi0 = st.cpi;
    p.taluk = taluk;
    if owner == 0 {
        st.finance.companies[company].committed += value;
    }
    // D-91: a start of the same owner, recipe and archetype not yet begun this month takes the new value, so small
    // monthly starts do not fill the queue with one project each.
    if cfg.construction.p.merge_starts {
        if let Some(q) = st.construction.projects.iter_mut().rev().take(64).find(|q| {
            q.archetype == archetype && q.owner == owner && q.company == company && q.recipe == recipe
                && q.taluk == taluk && q.months == p.months && q.spent <= TINY && q.progress <= TINY && !q.mothballed
        }) {
            q.value += p.value;
            q.mat_units.iter_mut().zip(&p.mat_units).for_each(|(a, b)| *a += b);
            return;
        }
    }
    st.construction.projects.push(p);
}

/// The cutover pipeline (`construction.seed_pipeline`): for every flow the cutover keeps up (each company's
/// replacement of its plant, and households' houses), the projects started in each of the last build-time months,
/// part done and part paid. Their past spending happened before the cutover and posts nothing.
pub(crate) fn seed_pipeline(cfg: &CompiledConfig, st: &mut EconState, levers: &[f64]) {
    let c = &cfg.construction;
    let mut flows: Vec<(usize, u8, usize, Option<usize>, f64, usize)> = Vec::new();
    for (k, co) in st.finance.companies.iter().enumerate() {
        for (r, rec) in cfg.recipes.iter().enumerate() {
            let cap = co.capacity_of(r);
            if cap <= 0.0 || c.rent_good == Some(rec.output) {
                continue;
            }
            if let Some(a) = c.recipe_archetype[r] {
                let value = cap * firms::capital_per_unit(cfg, r) * rec.dep_annual / 12.0;
                flows.push((a, 0, k, Some(r), value, rec.build_months));
            }
        }
    }
    let income: f64 = cfg.cells.income0.iter().sum();
    let starts = cons::residential_starts(cfg, levers, income, 1.0);
    for &(a, s) in &c.res_mix {
        flows.push((a, 2, 0, None, starts * s, 0));
    }
    for (a, owner, k, recipe, value, months) in flows {
        seed_vintages(cfg, st, a, owner, k, recipe, value, months);
    }
}

/// One flow's steady-state vintages: the projects started in each of the last build-time months, part done and
/// part paid (their past spending happened before the cutover and posts nothing).
#[allow(clippy::too_many_arguments)]
fn seed_vintages(
    cfg: &CompiledConfig,
    st: &mut EconState,
    a: usize,
    owner: u8,
    k: usize,
    recipe: Option<usize>,
    value: f64,
    months: usize,
) {
    if value <= TINY {
        return;
    }
    let p0 = cons::new_project(cfg, a, owner, k, recipe, value, months, &st.good_price, &st.labour.wage);
    for j in 1..p0.months {
        let mut p = p0.clone();
        p.progress = j as f64 / p.months as f64;
        p.spent = value * p.progress;
        p.real_spent = p.spent;
        p.cpi0 = st.cpi;
        if owner == 0 {
            st.finance.companies[k].committed += value - p.spent;
        }
        st.construction.projects.push(p);
    }
}

/// Milestone 9.5 (D-207, `construction.seed_plan_pipeline`): the Plan works' steady-state pipeline at the first
/// month's Plan works (`value` a month, split by the mix), owned by the government.
pub(crate) fn seed_plan_pipeline(cfg: &CompiledConfig, st: &mut EconState, mix: &[(usize, f64)], value: f64) {
    for &(a, share) in mix {
        seed_vintages(cfg, st, a, 1, 0, None, value * share, 0);
    }
}

/// Splits a value over archetypes by a mix and opens the projects.
pub(crate) fn open_mix(cfg: &CompiledConfig, st: &mut EconState, mix: &[(usize, f64)], owner: u8, value: f64) {
    for &(a, share) in mix {
        open(cfg, st, a, owner, 0, None, value * share, 0);
    }
}
