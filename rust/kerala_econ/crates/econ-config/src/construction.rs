//! Construction schema: `[[archetype]]` project blueprints (four streams) and the `[construction]` block of the
//! housing loop and the public works programme.
use std::collections::BTreeMap;

use econ_types::LabourId;
use serde::Deserialize;

use crate::ConfigError;

#[derive(Copy, Clone, Debug, PartialEq, Eq, serde::Serialize, serde::Deserialize)]
pub enum Stream {
    Residential,
    Industrial,
    CivilInfra,
    CommercialCivic,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
pub struct RawArchetype {
    pub id: String,
    /// Res, Ind, Civil or Civic (the long names are accepted too).
    pub stream: String,
    pub build_months: usize,
    pub cost_share_materials: f64,
    pub cost_share_labour: f64,
    pub cost_share_design_prof_services: f64,
    /// Share of the project's value that is imported machinery.
    pub fx_share: f64,
    #[serde(default)]
    pub depreciation_annual: f64,
    #[serde(default)]
    pub output_stock_unit: String,
    /// Material cost split by good (shares of the materials cost).
    pub materials_bom: BTreeMap<String, f64>,
    /// Labour cost split by labour division.
    pub labour_crew: BTreeMap<String, f64>,
    /// Housing tier a finished residential project adds to (default: by order of `[construction] tiers`).
    #[serde(default)]
    pub housing_tier: Option<usize>,
    /// A finished civil project adds capacity to this recipe, at its state-owned operator.
    #[serde(default)]
    pub capacity_recipe: Option<String>,
}

fn d_stall() -> f64 {
    0.20
}
fn d_speed_share() -> f64 {
    0.05
}
fn d_burn() -> f64 {
    0.25
}
fn d_true() -> bool {
    true
}
fn d_mothball() -> u32 {
    3
}
fn d_restart() -> f64 {
    0.45
}
fn d_overhead() -> f64 {
    0.03
}
fn d_scrap() -> u32 {
    12
}
fn d_tiers() -> Vec<String> {
    vec!["basic_kutcha".into(), "standard_pucca".into(), "modern_urban".into()]
}
fn d_res_share() -> f64 {
    0.03
}
fn d_rent_elast() -> f64 {
    1.0
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct ConstructionParams {
    /// Progress speed under which a project stalls: no progress, its crew paid `overhead_burn_rate` of their bill.
    #[serde(default = "d_stall")]
    pub stall_threshold: f64,
    #[serde(default = "d_burn")]
    pub overhead_burn_rate: f64,
    /// A material limits a project's speed only if it is at least this share of the materials bill (smaller
    /// items are bought at whatever fill the market gives).
    #[serde(default = "d_speed_share")]
    pub speed_min_share: f64,
    /// Months without money after which a project is mothballed.
    #[serde(default = "d_mothball")]
    pub mothball_months: u32,
    /// The project lifecycle (Milestone 5.5): Active -> Stalled (speed under `stall_threshold`) -> Mothballed after
    /// `mothball_after_stall` stalled months (crew cut to `mothball_overhead` of its bill, no materials ordered) ->
    /// Scrapped after `scrap_after_mothball` mothballed months (the sunk work is written off). A stalled or
    /// mothballed project restarts when the market fill of its materials reaches `restart_fill`. Off = the
    /// Milestone 5 rule (stalled crews at `overhead_burn_rate`, restart only above the stall threshold).
    #[serde(default)]
    pub lifecycle_on: bool,
    #[serde(default = "d_restart")]
    pub restart_fill: f64,
    #[serde(default = "d_mothball")]
    pub mothball_after_stall: u32,
    #[serde(default = "d_overhead")]
    pub mothball_overhead: f64,
    #[serde(default = "d_scrap")]
    pub scrap_after_mothball: u32,
    /// Opens the cutover with the steady-state pipeline of replacement and housing projects under way (one
    /// vintage a month over each build time), so that plant retired from month 1 is matched by plant finished.
    #[serde(default = "d_true")]
    pub seed_pipeline: bool,
    /// Milestone 9.5 (D-207): in the first month, the Plan's capital works open with the steady-state pipeline of
    /// projects under way (one vintage a month over each archetype's build time, at that month's Plan works), so
    /// the Treasury pays for the earlier Plans' works in progress from month 1. Off = the pipeline fills from zero.
    #[serde(default)]
    pub seed_plan_pipeline: bool,
    /// Archetype of a company's capital spending on a recipe, unless the recipe names its own.
    #[serde(default)]
    pub default_industrial: Option<String>,
    /// Archetype by legacy 13-sector name, over `default_industrial` and under `recipe_archetype` (D-88).
    #[serde(default)]
    pub default_by_sector: BTreeMap<String, String>,
    /// The archetype's `fx_share` is its whole import content; the direct FX charge is net of what its BoM
    /// already imports through the market (D-88). Off: both channels charge.
    #[serde(default)]
    pub fx_net_of_bom: bool,
    /// Archetype by recipe id.
    #[serde(default)]
    pub recipe_archetype: BTreeMap<String, String>,
    /// The good of design and professional services; none = paid to the pool company.
    #[serde(default)]
    pub design_good: Option<String>,
    /// Housing tiers, and per tier: real cost of a dwelling (Rs lakh at cutover prices), annual depreciation,
    /// housing services a dwelling yields, opening stock (dwellings).
    #[serde(default = "d_tiers")]
    pub tiers: Vec<String>,
    #[serde(default)]
    pub dwelling_cost: Vec<f64>,
    #[serde(default)]
    pub housing_dep_annual: Vec<f64>,
    #[serde(default)]
    pub rent_per_dwelling: Vec<f64>,
    #[serde(default)]
    pub housing_stock0: Vec<f64>,
    /// The good of housing services (rent); its producers' capacity follows the housing stock.
    #[serde(default)]
    pub rent_good: Option<String>,
    /// Private residential starts: share of household disposable income and remittances, raised or cut by the
    /// real rent relative to the cutover with this elasticity, split over the archetypes by `res_mix`.
    #[serde(default = "d_res_share")]
    pub res_income_share: f64,
    #[serde(default = "d_rent_elast")]
    pub res_rent_elast: f64,
    /// Boot calibration solves `res_income_share` so the opening starts replace the dwellings that wear out and add
    /// `housing_growth_annual` of the stock (households grow with the population) (D-90).
    #[serde(default)]
    pub res_share_solve: bool,
    /// Same-month starts of one owner, recipe and archetype merge into one project (D-91).
    #[serde(default)]
    pub merge_starts: bool,
    /// D-99: non-storable BoM goods (freight, power) slow a site by their share of the bill, not stop it.
    #[serde(default)]
    pub services_soft: bool,
    #[serde(default = "d_housing_growth")]
    pub housing_growth_annual: f64,
    #[serde(default)]
    pub res_mix: BTreeMap<String, f64>,
    /// Public works: the share of the plan envelope spent on projects, and its split over archetypes.
    #[serde(default)]
    pub plan_capital_share: f64,
    #[serde(default)]
    pub plan_mix: BTreeMap<String, f64>,
    /// The archetype of public low-cost housing (lever `construction.pub_housing_budget`).
    #[serde(default)]
    pub public_housing: Option<String>,
}

fn d_housing_growth() -> f64 {
    0.022
}

impl Default for ConstructionParams {
    fn default() -> Self {
        toml::from_str("").expect("all keys have defaults")
    }
}

#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct Archetype {
    pub id: String,
    pub stream: Stream,
    pub build_months: usize,
    pub materials: f64,
    pub labour: f64,
    pub design: f64,
    pub fx_share: f64,
    pub depreciation_annual: f64,
    pub output_stock_unit: String,
    /// (good, share of materials cost).
    pub bom: Vec<(usize, f64)>,
    /// (division, share of labour cost).
    pub crew: Vec<(LabourId, f64)>,
    pub housing_tier: Option<usize>,
    pub capacity_recipe: Option<usize>,
}

#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct ConstructionCfg {
    pub archetypes: Vec<Archetype>,
    /// Archetype of each recipe's capital spending (None: the Phase 4.5 path).
    pub recipe_archetype: Vec<Option<usize>>,
    pub design_good: Option<usize>,
    pub rent_good: Option<usize>,
    pub n_tiers: usize,
    pub dwelling_cost: Vec<f64>,
    pub housing_dep: Vec<f64>,
    pub rent_per_dwelling: Vec<f64>,
    pub housing_stock0: Vec<f64>,
    pub res_mix: Vec<(usize, f64)>,
    pub plan_mix: Vec<(usize, f64)>,
    pub public_housing: Option<usize>,
    pub p: ConstructionParams,
}

pub(crate) fn compile_construction(
    raw: &[RawArchetype],
    p: ConstructionParams,
    good: &dyn Fn(&str) -> Option<usize>,
    division: &dyn Fn(&str) -> Option<usize>,
    recipe_ids: &[String],
    recipe_legacy: &[String],
    import_share: &[f64],
) -> Result<ConstructionCfg, ConfigError> {
    let bad = |m: String| ConfigError::Invalid(m);
    let nt = p.tiers.len();
    let mut archetypes = Vec::new();
    for a in raw {
        let stream = match a.stream.as_str() {
            "Res" | "Residential" => Stream::Residential,
            "Ind" | "Industrial" => Stream::Industrial,
            "Civil" | "CivilInfra" => Stream::CivilInfra,
            "Civic" | "CommercialCivic" => Stream::CommercialCivic,
            s => return Err(bad(format!("archetype {}: stream {s}", a.id))),
        };
        let shares = a.cost_share_materials + a.cost_share_labour + a.cost_share_design_prof_services;
        if (shares - 1.0).abs() > 1e-6 || a.build_months == 0 || !(0.0..=1.0).contains(&a.fx_share) {
            return Err(bad(format!("archetype {}: cost shares, build months or fx_share", a.id)));
        }
        // Imported machinery is part of the materials bill; what the BoM names is the home part.
        if a.fx_share > a.cost_share_materials + 1e-9 {
            return Err(bad(format!("archetype {}: fx_share exceeds the materials share", a.id)));
        }
        let split = |m: &BTreeMap<String, f64>, what: &str| -> Result<(), ConfigError> {
            let s: f64 = m.values().sum();
            if m.is_empty() || (s - 1.0).abs() > 1e-6 || m.values().any(|x| *x < 0.0) {
                return Err(ConfigError::InvalidShareSum(format!("archetype {} {what} sums to {s}", a.id)));
            }
            Ok(())
        };
        split(&a.materials_bom, "materials_bom")?;
        split(&a.labour_crew, "labour_crew")?;
        let bom = a
            .materials_bom
            .iter()
            .map(|(g, s)| good(g).map(|g| (g, *s)).ok_or_else(|| bad(format!("archetype {}: unknown good {g}", a.id))))
            .collect::<Result<Vec<_>, _>>()?;
        let crew = a
            .labour_crew
            .iter()
            .map(|(k, s)| {
                division(k)
                    .map(|k| (LabourId(k as u8), *s))
                    .ok_or_else(|| bad(format!("archetype {}: unknown labour division {k}", a.id)))
            })
            .collect::<Result<Vec<_>, _>>()?;
        if a.housing_tier.is_some_and(|t| t >= nt) {
            return Err(bad(format!("archetype {}: housing_tier", a.id)));
        }
        let capacity_recipe = match &a.capacity_recipe {
            Some(r) => Some(
                recipe_ids.iter().position(|x| x == r).ok_or_else(|| bad(format!("archetype {}: recipe {r}", a.id)))?,
            ),
            None => None,
        };
        // D-88: with `fx_net_of_bom` the direct FX charge is only the turnkey part the BoM does not already import
        // through the market: fx + (materials - fx) * m = fx_share, m the BoM's opening import share.
        let fx_share = if p.fx_net_of_bom {
            let m: f64 = bom.iter().map(|&(g, s)| s * import_share[g]).sum();
            ((a.fx_share - a.cost_share_materials * m) / (1.0 - m).max(1e-6)).max(0.0)
        } else {
            a.fx_share
        };
        archetypes.push(Archetype {
            id: a.id.clone(),
            stream,
            build_months: a.build_months,
            materials: a.cost_share_materials,
            labour: a.cost_share_labour,
            design: a.cost_share_design_prof_services,
            fx_share,
            depreciation_annual: a.depreciation_annual,
            output_stock_unit: a.output_stock_unit.clone(),
            bom,
            crew,
            housing_tier: a.housing_tier,
            capacity_recipe,
        });
    }
    // Residential archetypes without a tier take one in file order.
    let mut next = 0;
    for a in archetypes.iter_mut().filter(|a| a.stream == Stream::Residential) {
        if a.housing_tier.is_none() {
            a.housing_tier = Some(next.min(nt.saturating_sub(1)));
            next += 1;
        }
    }
    let arch = |id: &str| archetypes.iter().position(|a| a.id == id).ok_or_else(|| bad(format!("unknown archetype {id}")));
    let mut recipe_archetype = vec![None; recipe_ids.len()];
    if let Some(dflt) = &p.default_industrial {
        let a = arch(dflt)?;
        recipe_archetype.iter_mut().for_each(|x| *x = Some(a));
    }
    for (r, sector) in recipe_legacy.iter().enumerate() {
        if let Some(a) = p.default_by_sector.get(sector) {
            recipe_archetype[r] = Some(arch(a)?);
        }
    }
    for (r, a) in &p.recipe_archetype {
        let i = recipe_ids.iter().position(|x| x == r).ok_or_else(|| bad(format!("construction: recipe {r}")))?;
        recipe_archetype[i] = Some(arch(a)?);
    }
    let mix = |m: &BTreeMap<String, f64>, what: &str| -> Result<Vec<(usize, f64)>, ConfigError> {
        let s: f64 = m.values().sum();
        if !m.is_empty() && (s - 1.0).abs() > 1e-6 {
            return Err(ConfigError::InvalidShareSum(format!("construction.{what} sums to {s}")));
        }
        m.iter().map(|(a, x)| Ok((arch(a)?, *x))).collect()
    };
    let res_mix = mix(&p.res_mix, "res_mix")?;
    let plan_mix = mix(&p.plan_mix, "plan_mix")?;
    let per_tier = |v: &[f64], dflt: f64, what: &str| -> Result<Vec<f64>, ConfigError> {
        match v.len() {
            0 => Ok(vec![dflt; nt]),
            n if n == nt => Ok(v.to_vec()),
            _ => Err(bad(format!("construction.{what} needs one value per tier"))),
        }
    };
    let dwelling_cost = per_tier(&p.dwelling_cost, 1.0, "dwelling_cost")?;
    if dwelling_cost.iter().any(|c| *c <= 0.0) {
        return Err(bad("construction.dwelling_cost must be > 0".into()));
    }
    let rent_good = match &p.rent_good {
        Some(g) => Some(good(g).ok_or_else(|| bad(format!("construction.rent_good {g}")))?),
        None => None,
    };
    let design_good = match &p.design_good {
        Some(g) => Some(good(g).ok_or_else(|| bad(format!("construction.design_good {g}")))?),
        None => None,
    };
    let public_housing = p.public_housing.as_deref().map(arch).transpose()?;
    if !(0.0..=1.0).contains(&p.plan_capital_share) || !(0.0..1.0).contains(&p.stall_threshold) {
        return Err(bad("construction.plan_capital_share or stall_threshold".into()));
    }
    Ok(ConstructionCfg {
        housing_dep: per_tier(&p.housing_dep_annual, 0.02, "housing_dep_annual")?,
        rent_per_dwelling: per_tier(&p.rent_per_dwelling, 1.0, "rent_per_dwelling")?,
        housing_stock0: per_tier(&p.housing_stock0, 0.0, "housing_stock0")?,
        dwelling_cost,
        archetypes,
        recipe_archetype,
        design_good,
        rent_good,
        n_tiers: nt,
        res_mix,
        plan_mix,
        public_housing,
        p,
    })
}
