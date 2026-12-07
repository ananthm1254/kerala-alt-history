//! Runtime directives (Milestone 6, `MonthlyInput.directives`): structural changes an Act or a steering file makes
//! mid-run, applied at the start of the tick before the month is resolved. Spawning a company and ordering a plant
//! use the engine's existing calls; nationalisation sets the company's state share for this month's resolution
//! (with its compensation share); unlocking a recipe (or a development path of recipes) opens it for investment,
//! FDI and substitution and orders a first plant for its investor.
use econ_config::CompiledConfig;
use econ_types::*;

use crate::Engine;

impl Engine {
    /// Applies the month's directives; returns the lever patches they add to the month (nationalisation's
    /// compensation share).
    pub(crate) fn apply_directives(&mut self, directives: &[Directive]) -> Result<Vec<LeverPatch>, EconError> {
        let bad = |m: String| EconError::BadInput(m);
        let mut patches = Vec::new();
        for d in directives {
            match d {
                Directive::SpawnCompany { toml } => self.spawn_company_toml(toml)?,
                Directive::AddFacilityProject { company_id, recipe_id, capex_lakh, build_months, taluk_id } => {
                    self.add_facility_project_at(company_id, recipe_id, *capex_lakh, *build_months, taluk_id.as_deref())?
                }
                Directive::FundCompany { company_id, equity_lakh, loan_lakh } => self.fund_company(company_id, *equity_lakh, *loan_lakh)?,
                Directive::SetLocation { recipe_id, shares } => self.set_location(recipe_id, shares)?,
                Directive::SeedPoverty { means, cost, urate } => {
                    let n = urate.len().min(econ_types::RING);
                    if self.st.pov.months == 0 && n > 0 && means.len() == n * econ_types::N_CELLS && cost.len() == means.len() {
                        let p = &mut self.st.pov;
                        p.means = vec![0.0; econ_types::N_CELLS * econ_types::RING];
                        p.cost = vec![0.0; econ_types::N_CELLS * econ_types::RING];
                        p.urate = vec![0.0; econ_types::RING];
                        // Months fill slots 0..n in order, as the ring would have; the next push goes to slot n % RING. A short window
                        // repeats its latest month in the free slots (as the first push of an empty ring does).
                        for s in 0..econ_types::RING {
                            let m = s.min(n - 1);
                            for i in 0..econ_types::N_CELLS {
                                p.means[i * econ_types::RING + s] = means[m * econ_types::N_CELLS + i];
                                p.cost[i * econ_types::RING + s] = cost[m * econ_types::N_CELLS + i];
                            }
                            p.urate[s] = urate[m];
                        }
                        p.months = n as u32;
                    }
                }
                Directive::SetRecipeVariant { recipe_id, variant } => {
                    let r = self.cfg.recipe_id(recipe_id).ok_or_else(|| bad(format!("unknown recipe {recipe_id}")))?;
                    let to = if variant.is_empty() {
                        None
                    } else {
                        Some(
                            self.cfg
                                .cluster
                                .variants
                                .iter()
                                .position(|v| v.id == *variant && v.recipe == r)
                                .ok_or_else(|| bad(format!("recipe {recipe_id} has no variant {variant}")))?,
                        )
                    };
                    crate::cluster::set_variant(&mut self.cfg, &mut self.st, r, to);
                }
                Directive::AddEstate { taluk_id, tier } => {
                    let z = self.taluk_ix(taluk_id)?;
                    if *tier > 2 {
                        return Err(bad("add_estate: tier is 0 (small), 1 (medium) or 2 (major)".into()));
                    }
                    let start = self.next_cal();
                    let months = self.cfg.cluster.p.estate_months[*tier as usize];
                    let land = self.cfg.cluster.p.estate_land[*tier as usize];
                    self.st.cluster.estates.push(Estate { taluk: z, tier: *tier, start, ready: start + months, k0: -1.0, land });
                }
                Directive::DesignateCluster { taluks, recipes } => {
                    let taluks = taluks.iter().map(|t| self.taluk_ix(t)).collect::<Result<Vec<_>, _>>()?;
                    let recipes = self.recipe_ixs(recipes)?;
                    let start = self.next_cal();
                    self.st.cluster.designations.push(Designation { taluks, recipes, start });
                }
                Directive::SetSiteTaxHoliday { taluks, recipes, months } => {
                    let taluks = taluks.iter().map(|t| self.taluk_ix(t)).collect::<Result<Vec<_>, _>>()?;
                    let recipes = self.recipe_ixs(recipes)?;
                    let from = self.next_cal();
                    self.st.cluster.holidays.push(Holiday { taluks, recipes, from, until: from + *months as i32 });
                }
                Directive::AddSupplierProg { taluk_id, recipes } => {
                    let taluk = self.taluk_ix(taluk_id)?;
                    let recipes = self.recipe_ixs(recipes)?;
                    let start = self.next_cal();
                    self.st.cluster.supp.push(SuppProg { taluk, recipes, start, ready: start + self.cfg.cluster.p.supp_months });
                }
                Directive::SetAnchor { recipe_id, taluk_id, mandate, pref_lakh, pref_months } => {
                    let recipe = self.cfg.recipe_id(recipe_id).ok_or_else(|| bad(format!("unknown recipe {recipe_id}")))?;
                    let taluk = self.taluk_ix(taluk_id)?;
                    if !(*pref_lakh >= 0.0 && pref_lakh.is_finite()) {
                        return Err(bad("set_anchor: pref_lakh must be non-negative".into()));
                    }
                    let start = self.next_cal();
                    let until = start + if *pref_months == 0 { 120 } else { *pref_months as i32 };
                    self.st.cluster.anchors.push(Anchor { recipe, taluk, start, mandate: *mandate, pref_lakh: *pref_lakh, until });
                }
                Directive::UnlockGood { good_id, target_availability, ramp_months } => {
                    let g = self.cfg.good_id(good_id).ok_or_else(|| bad(format!("unknown good {good_id}")))?;
                    if !(0.0..=1.0).contains(target_availability) {
                        return Err(bad(format!("unlock_good {good_id}: target_availability must be in [0, 1]")));
                    }
                    if !self.cfg.needs.iter().any(|n| n.goods.iter().any(|x| x.0 == g)) {
                        return Err(bad(format!("unlock_good {good_id}: no household need buys it")));
                    }
                    set_availability(&self.cfg, &mut self.st, g, *target_availability, *ramp_months as f64);
                }
                Directive::Nationalise { company_id, target_state_share, comp_share } => {
                    if !(0.0..=1.0).contains(target_state_share) || !(0.0..=1.0).contains(comp_share) {
                        return Err(bad(format!("nationalise {company_id}: shares must be in [0, 1]")));
                    }
                    let levers = self.levers.clone();
                    let cfg = &self.cfg;
                    let c = self
                        .st
                        .finance
                        .companies
                        .iter_mut()
                        .find(|c| c.id == *company_id)
                        .ok_or_else(|| bad(format!("unknown company {company_id}")))?;
                    // A boot company without levers of its own takes them over at their current values.
                    let mut own = econ_firms::company_levers(cfg, c, &levers);
                    own[3] = *target_state_share;
                    c.dynamic_levers = Some(own);
                    patches.push(LeverPatch { key: "own.comp_share".into(), value: *comp_share });
                }
                Directive::UnlockRecipe { recipe_id } => {
                    let r = self.cfg.recipe_id(recipe_id).ok_or_else(|| bad(format!("unknown recipe {recipe_id}")))?;
                    self.unlock(r);
                }
                Directive::UnlockPath { path_name } => {
                    let recipes = self
                        .cfg
                        .paths
                        .iter()
                        .find(|p| p.0 == *path_name)
                        .map(|p| p.1.clone())
                        .ok_or_else(|| bad(format!("unknown path {path_name}")))?;
                    for r in recipes {
                        self.unlock(r);
                    }
                }
            }
        }
        Ok(patches)
    }

    /// The calendar month of the tick the directives are applied in (the engine's next month).
    fn next_cal(&self) -> i32 {
        let (y, m) = if self.st.month == 12 { (self.st.year + 1, 1) } else { (self.st.year, self.st.month + 1) };
        crate::cluster::cal_month(y, m)
    }

    fn taluk_ix(&self, id: &str) -> Result<u16, EconError> {
        if !self.cfg.spatial.on {
            return Err(EconError::BadInput("cluster policies need spatial_mode taluk".into()));
        }
        self.cfg.spatial.taluks.iter().position(|t| t.id == id).map(|z| z as u16).ok_or_else(|| EconError::BadInput(format!("unknown taluk {id}")))
    }

    /// Recipe indices of a group named by ids (empty = every manufacturing line).
    fn recipe_ixs(&self, ids: &[String]) -> Result<Vec<usize>, EconError> {
        ids.iter().map(|n| self.cfg.recipe_id(n).ok_or_else(|| EconError::BadInput(format!("unknown recipe {n}")))).collect()
    }

    /// Opens a recipe once: the config side (see `open_recipe`), then a first plant of `firms.unlock_seed_capex`
    /// for its investor, built over the recipe's gestation.
    fn unlock(&mut self, r: usize) {
        if self.st.unlocked.contains(&r) {
            return;
        }
        self.st.unlocked.push(r);
        // Milestone 8: households take the good up over `households.unlock_ramp_months` (0 = at once).
        let g = self.cfg.recipes[r].output;
        let ramp = self.cfg.households.unlock_ramp_months as f64;
        let ramped = ramp > 0.0 && self.cfg.needs.iter().any(|n| n.goods.iter().any(|x| x.0 == g && x.2 <= 0.0));
        if ramped {
            init_availability(&self.cfg, &mut self.st);
        }
        let k = open_recipe(&mut self.cfg, &mut self.st, r);
        if ramped {
            set_availability(&self.cfg, &mut self.st, g, 1.0, ramp);
        } else if !self.st.good_avail_curr.is_empty() {
            set_availability(&self.cfg, &mut self.st, g, 1.0, 0.0);
        }
        let seed = self.cfg.firms.unlock_seed_capex;
        if seed > 0.0 {
            self.st.finance.pending.push(PendingProject {
                company: k,
                recipe: r,
                capex: seed,
                build_months: self.cfg.recipes[r].build_months.max(1),
                taluk: None,
            });
        }
    }

    /// After a restore: re-opens the recipes the snapshot had unlocked (the config is rebuilt from the files).
    pub(crate) fn reapply_unlocks(&mut self) {
        for r in self.st.unlocked.clone() {
            open_recipe(&mut self.cfg, &mut self.st, r);
        }
    }
}

/// Milestone 8: the availability ramps start from the config's availabilities (the highest over the needs that buy
/// a good), all complete.
pub(crate) fn init_availability(cfg: &CompiledConfig, st: &mut EconState) {
    if !st.good_avail_curr.is_empty() {
        return;
    }
    let ng = cfg.goods.len();
    let mut a = vec![0.0_f64; ng];
    for n in &cfg.needs {
        for x in &n.goods {
            a[x.0] = a[x.0].max(x.2);
        }
    }
    st.good_avail_curr = a.clone();
    st.good_avail_target = a.clone();
    st.good_avail_start = a;
    st.good_avail_progress = vec![1.0; ng];
    st.good_avail_ramp_months = vec![0.0; ng];
}

/// Milestone 8: starts good `g`'s ramp from its current availability to `target` over `months` (0 = at once).
pub(crate) fn set_availability(cfg: &CompiledConfig, st: &mut EconState, g: usize, target: f64, months: f64) {
    init_availability(cfg, st);
    st.good_avail_start[g] = st.good_avail_curr[g];
    st.good_avail_target[g] = target;
    st.good_avail_ramp_months[g] = months.max(0.0);
    if months <= 0.0 {
        st.good_avail_curr[g] = target;
        st.good_avail_progress[g] = 1.0;
    } else {
        st.good_avail_progress[g] = 0.0;
    }
}

/// Milestone 8: one month of every running ramp, along the smoothstep `3x^2 - 2x^3` of its progress.
pub(crate) fn step_availability(st: &mut EconState) {
    for g in 0..st.good_avail_curr.len() {
        let n = st.good_avail_ramp_months[g];
        if st.good_avail_progress[g] >= 1.0 || n <= 0.0 {
            continue;
        }
        let x = (st.good_avail_progress[g] + 1.0 / n).min(1.0);
        st.good_avail_progress[g] = x;
        let s = x * x * (3.0 - 2.0 * x);
        st.good_avail_curr[g] = st.good_avail_start[g] + (st.good_avail_target[g] - st.good_avail_start[g]) * s;
    }
}

/// Opens recipe `r`: its output gets weight in the household needs and the CES input groups that list it (the mean
/// of the open options' weights), FDI may flow to it, and the investor may expand it: the pool that expands a
/// recipe of the same legacy sector, else the pool company. Returns the investor.
pub(crate) fn open_recipe(cfg: &mut CompiledConfig, st: &mut EconState, r: usize) -> usize {
    let out = cfg.recipes[r].output;
    for need in &mut cfg.needs {
        for x in need.goods.iter_mut().filter(|x| x.0 == out) {
            x.2 = 1.0;
        }
    }
    let mut opened_in_ces = false;
    for rec in &mut cfg.recipes {
        for grp in &mut rec.ces {
            let open: Vec<f64> = grp.items.iter().filter(|x| x.1 > 0.0).map(|x| x.1).collect();
            let mean = if open.is_empty() { 1.0 } else { open.iter().sum::<f64>() / open.len() as f64 };
            for x in grp.items.iter_mut().filter(|x| x.0 == out && x.1 <= 0.0) {
                x.1 = mean;
                opened_in_ces = true;
            }
        }
    }
    // Milestone 9.5 (D-195 fix): a good nobody can import takes its CES weight only as its plants supply it.
    if opened_in_ces && !cfg.goods[out].importable && !cfg.ces_phased.contains(&out) {
        cfg.ces_phased.push(out);
    }
    if !cfg.fdi_recipes.contains(&r) {
        cfg.fdi_recipes.push(r);
    }
    // Milestone 7 (D-109): an opened export line sells mostly abroad from the start (`fdi.unlocked_cet_share`).
    let x = cfg.fdi.unlocked_cet_share;
    if x > 0.0 && cfg.goods[out].exportable {
        cfg.goods[out].cet_share0 = cfg.goods[out].cet_share0.max(x.min(0.95));
    }
    let legacy = |cfg: &CompiledConfig, i: usize| cfg.sectors[cfg.goods[cfg.recipes[i].output].sector.0 as usize].legacy;
    let sector = legacy(cfg, r);
    let companies = &mut st.finance.companies;
    let k = companies
        .iter()
        .position(|c| c.kind == 3 && c.can_expand.iter().any(|&i| legacy(cfg, i) == sector))
        .unwrap_or_else(|| econ_firms::pool_index(cfg, companies));
    if !companies[k].can_expand.contains(&r) {
        companies[k].can_expand.push(r);
    }
    if let Some(f) = companies.iter_mut().find(|c| c.id == cfg.fdi.company) {
        if !f.can_expand.contains(&r) {
            f.can_expand.push(r);
        }
    }
    k
}
