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
                Directive::AddFacilityProject { company_id, recipe_id, capex_lakh, build_months, taluk_id: _ } => {
                    self.add_facility_project(company_id, recipe_id, *capex_lakh, *build_months)?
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

    /// Opens a recipe once: the config side (see `open_recipe`), then a first plant of `firms.unlock_seed_capex`
    /// for its investor, built over the recipe's gestation.
    fn unlock(&mut self, r: usize) {
        if self.st.unlocked.contains(&r) {
            return;
        }
        self.st.unlocked.push(r);
        let k = open_recipe(&mut self.cfg, &mut self.st, r);
        let seed = self.cfg.firms.unlock_seed_capex;
        if seed > 0.0 {
            self.st.finance.pending.push(PendingProject {
                company: k,
                recipe: r,
                capex: seed,
                build_months: self.cfg.recipes[r].build_months.max(1),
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
    for rec in &mut cfg.recipes {
        for grp in &mut rec.ces {
            let open: Vec<f64> = grp.items.iter().filter(|x| x.1 > 0.0).map(|x| x.1).collect();
            let mean = if open.is_empty() { 1.0 } else { open.iter().sum::<f64>() / open.len() as f64 };
            for x in grp.items.iter_mut().filter(|x| x.0 == out && x.1 <= 0.0) {
                x.1 = mean;
            }
        }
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
