//! Construction (Milestone 5): projects built from `[[archetype]]` blueprints in four streams, each month asking
//! for real materials (its bill of materials), a crew by labour division, design services and imported machinery,
//! and advancing at the Leontief speed of the tightest of money, foreign exchange, materials and crew. Finished
//! projects become plant, dwellings or public works. Dwellings by tier are the housing stock behind rents.
//!
//! This crate holds the physical rules; the engine moves the money.
use econ_config::{CompiledConfig, Stream};
use econ_types::*;

const TINY: f64 = 1e-12;
const LAKH: f64 = 1e5;

/// Opens a project of `value` Rs lakh at today's prices. `months` 0 takes the archetype's build time.
#[allow(clippy::too_many_arguments)]
pub fn new_project(
    cfg: &CompiledConfig,
    archetype: usize,
    owner: u8,
    company: usize,
    recipe: Option<usize>,
    value: f64,
    months: usize,
    price: &[f64],
    wage: &[f64],
) -> Project {
    let a = &cfg.construction.archetypes[archetype];
    let months = if months == 0 { a.build_months } else { months };
    let monthly = value / months as f64;
    let home = (a.materials - a.fx_share).max(0.0);
    Project {
        archetype,
        owner,
        company,
        recipe,
        value,
        months,
        mat_units: a.bom.iter().map(|&(g, s)| monthly * home * s / price[g].max(TINY)).collect(),
        crew_wage0: a.crew.iter().map(|&(k, _)| wage[k.ix()]).collect(),
        ..Default::default()
    }
}

/// One month of a project at full speed, at today's prices and wages.
#[derive(Clone, Debug, Default)]
pub struct Parts {
    /// Rs lakh: materials, crew wages, design services, imported machinery.
    pub materials: f64,
    pub crew: f64,
    pub design: f64,
    pub fx: f64,
}

impl Parts {
    pub fn total(&self) -> f64 {
        self.materials + self.crew + self.design + self.fx
    }
}

pub fn parts(cfg: &CompiledConfig, p: &Project, price: &[f64], wage: &[f64]) -> Parts {
    let a = &cfg.construction.archetypes[p.archetype];
    let monthly = p.value / p.months as f64;
    let crew: f64 = a
        .crew
        .iter()
        .zip(&p.crew_wage0)
        .map(|(&(k, s), w0)| monthly * a.labour * s * wage[k.ix()] / w0.max(TINY))
        .sum();
    Parts {
        materials: a.bom.iter().zip(&p.mat_units).map(|(&(g, _), u)| u * price[g]).sum(),
        crew,
        design: monthly * a.design,
        fx: monthly * a.fx_share,
    }
}

/// Persons a project's crew needs at full speed, by division (added into `out`).
pub fn crew_persons(cfg: &CompiledConfig, p: &Project, out: &mut [f64]) {
    let a = &cfg.construction.archetypes[p.archetype];
    let monthly = p.value / p.months as f64;
    for (&(k, s), w0) in a.crew.iter().zip(&p.crew_wage0) {
        // The crew is real: the person count is fixed at the start's wage.
        let rs = cfg.labour.p.base_wage_rs * cfg.labour.divisions[k.ix()].wage_rel * w0.max(TINY);
        out[k.ix()] += monthly * a.labour * s * LAKH / rs;
    }
}

/// Is the project taking part this month (running, not mothballed, not done)?
pub fn active(p: &Project) -> bool {
    !p.mothballed && p.progress < 1.0 - 1e-12
}

/// Speed the crew allows: the scarcest division it needs (labour `rho`).
pub fn crew_speed(cfg: &CompiledConfig, p: &Project, rho: &[f64]) -> f64 {
    cfg.construction.archetypes[p.archetype].crew.iter().map(|x| rho[x.0.ix()]).fold(1.0, f64::min)
}

/// Speed the delivered materials allow: the scarcest good of the BoM (market fill ratios).
pub fn material_speed(cfg: &CompiledConfig, p: &Project, ratio: &[f64]) -> f64 {
    let min = cfg.construction.p.speed_min_share;
    let soft = cfg.construction.p.services_soft;
    cfg.construction.archetypes[p.archetype]
        .bom
        .iter()
        .filter(|x| x.1 >= min)
        // D-99: a short month of freight or power (goods that cannot be stocked) slows a site in proportion to its
        // share of the bill instead of stopping it.
        .map(|x| if soft && !cfg.goods[x.0].storable { 1.0 - x.1 * (1.0 - ratio[x.0]).clamp(0.0, 1.0) } else { ratio[x.0] })
        .fold(1.0, f64::min)
        .clamp(0.0, 1.0)
}

/// Housing services of the stock.
pub fn housing_services(cfg: &CompiledConfig, cs: &ConstructionState) -> f64 {
    cs.housing.iter().zip(&cfg.construction.rent_per_dwelling).map(|(h, r)| h * r).sum()
}

/// Housing services over the cutover (1 when the loop has no opening stock).
pub fn housing_rel(cfg: &CompiledConfig, cs: &ConstructionState) -> f64 {
    if cs.housing_services0 > TINY {
        housing_services(cfg, cs) / cs.housing_services0
    } else {
        1.0
    }
}

pub fn init(cfg: &CompiledConfig) -> ConstructionState {
    let mut cs = ConstructionState {
        housing: cfg.construction.housing_stock0.clone(),
        completed: vec![0.0; cfg.construction.archetypes.len()],
        ..Default::default()
    };
    cs.housing_services0 = housing_services(cfg, &cs);
    cs
}

/// Month end: dwellings wear out.
pub fn depreciate(cfg: &CompiledConfig, cs: &mut ConstructionState) {
    for (h, d) in cs.housing.iter_mut().zip(&cfg.construction.housing_dep) {
        *h -= *h * d / 12.0;
    }
}

/// What a finished project becomes, for the engine to carry out.
pub enum Finished {
    /// Plant of a company's recipe, real value at cutover prices.
    Plant { company: usize, recipe: usize, real: f64, taluk: Option<u16> },
    /// Plant of a recipe for its state operator.
    PublicPlant { recipe: usize, real: f64, taluk: Option<u16> },
    Dwellings,
    Works,
}

/// Records a finished project and says what it becomes.
pub fn finish(cfg: &CompiledConfig, cs: &mut ConstructionState, p: &Project) -> Finished {
    let a = &cfg.construction.archetypes[p.archetype];
    cs.completed[p.archetype] += p.real_spent;
    match (a.stream, p.recipe, a.capacity_recipe) {
        (Stream::Industrial, Some(r), _) if p.owner == 0 => {
            Finished::Plant { company: p.company, recipe: r, real: p.real_spent, taluk: p.taluk }
        }
        (Stream::Residential, _, _) => {
            let t = a.housing_tier.unwrap_or(0);
            cs.housing[t] += p.real_spent / cfg.construction.dwelling_cost[t];
            Finished::Dwellings
        }
        (_, _, Some(r)) => Finished::PublicPlant { recipe: r, real: p.real_spent, taluk: p.taluk },
        _ => Finished::Works,
    }
}

/// Private residential starts this month, Rs lakh: a share of household income and remittances, moved by the real
/// rent against the cutover.
pub fn residential_starts(cfg: &CompiledConfig, levers: &[f64], resources: f64, real_rent: f64) -> f64 {
    let p = &cfg.construction.p;
    if cfg.construction.res_mix.is_empty() {
        return 0.0;
    }
    p.res_income_share * levers[cfg.core.res_scale].max(0.0) * resources.max(0.0) * real_rent.max(TINY).powf(p.res_rent_elast)
}
