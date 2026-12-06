//! Labour market and productivity schema: the `[[labour_division]]` registry with its behaviour keys, the directed
//! `[[mobility_edge]]` list and the `[labour]` parameter block. Every key has a default, so a registry of ids alone
//! still compiles (the Phase 4.5 starter files).
use serde::Deserialize;

use crate::{ConfigError, N_LEGACY};

/// Education levels that put a division in the educated pool (its queue is `u_ed`).
const EDUCATED: [&str; 4] = ["sslc", "iti_diploma", "gen_grad", "stem_med"];

/// An entry of the labour-division registry. `isco08` and `source_tag` are catalogue metadata.
#[derive(Clone, Debug, Deserialize, serde::Serialize)]
pub struct RawLabour {
    pub id: String,
    /// Share of the 1961 workforce.
    #[serde(default)]
    pub share_1961: Option<f64>,
    #[serde(default)]
    pub lfpr0: Option<f64>,
    /// Monthly wage per person relative to the base wage.
    #[serde(default)]
    pub wage_rel: Option<f64>,
    #[serde(default)]
    pub edu_prereq: Option<String>,
    /// "general" (Lewis wages, informal absorption) or "educated" (queue); default from `edu_prereq`.
    #[serde(default)]
    pub pool: Option<String>,
    #[serde(default)]
    pub attrition_annual: Option<f64>,
    /// Relative weight of the division in emigration.
    #[serde(default)]
    pub gulf_propensity: Option<f64>,
    #[serde(default)]
    pub union_baseline: Option<f64>,
    /// Monthly share of an educated division's unemployed who take manual or informal work.
    #[serde(default)]
    pub edu_queue_spillover: Option<f64>,
    /// Unemployment rate at which an educated division's wages accelerate (general pool: `labour.u_ltp`).
    #[serde(default)]
    pub u_target: Option<f64>,
}

#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct RawMobilityEdge {
    pub from_id: String,
    pub to_id: String,
    /// Months a mover spends in training before joining the destination.
    pub lag_months: usize,
    /// Response of the flow to the change in the expected-wage ratio since the cutover.
    pub wage_prem_elast: f64,
    /// Largest monthly flow, as a share of the origin's labour force.
    pub max_flow_mo: f64,
}

macro_rules! dflt {
    ($($name:ident: $t:ty = $v:expr;)*) => { $(fn $name() -> $t { $v })* };
}
dflt! {
    d_base_wage: f64 = 60.0;
    d_wa_share: f64 = 0.56;
    d_pop_growth: f64 = 0.022;
    d_drift: f64 = 0.04;
    d_u0: [f64; 2] = [0.16, 0.16];
    d_hoard: f64 = 0.15;
    d_u_fric: f64 = 0.025;
    d_absorb: f64 = 0.45;
    d_inf_cap: f64 = 0.60;
    d_u_ltp: f64 = 0.055;
    d_kappa: f64 = 60.0;
    d_phi_pi: f64 = 0.70;
    d_g0: f64 = 0.005;
    d_phi_u: f64 = 0.25;
    d_phi_tfp: f64 = 0.35;
    d_phi_union: f64 = 0.03;
    d_u_target: f64 = 0.08;
    d_cap_share: f64 = 0.05;
    d_mob_base: f64 = 0.10;
    d_short_pull: f64 = 5.0;
    d_pub_prem: f64 = 1.2;
    d_lfpr_beta: f64 = 0.08;
    d_lfpr_gamma: f64 = 0.02;
    d_urban_set: usize = 2;
    d_agg: f64 = 0.06;
    d_demand_elast: f64 = 0.4;
    d_damp_slope: f64 = 3.0;
    d_damp_floor: f64 = 0.25;
}
fn d_g_base() -> [f64; N_LEGACY] {
    [0.006, 0.006, 0.008, 0.008, 0.006, 0.006, 0.008, 0.015, 0.010, 0.010, 0.010, 0.010, 0.025]
}
fn d_beta_edu() -> [f64; N_LEGACY] {
    [0.10, 0.10, 0.10, 0.10, 0.10, 0.10, 0.10, 0.25, 0.15, 0.15, 0.15, 0.15, 0.35]
}
fn d_beta_fdi() -> [f64; N_LEGACY] {
    [0.005, 0.005, 0.010, 0.010, 0.005, 0.005, 0.010, 0.018, 0.010, 0.010, 0.010, 0.0, 0.018]
}
fn d_beta_lbd() -> [f64; N_LEGACY] {
    [0.005, 0.008, 0.010, 0.010, 0.008, 0.005, 0.010, 0.018, 0.005, 0.010, 0.005, 0.0, 0.018]
}

/// The `[labour]` block. Units: persons, Rs a month per person, annual rates unless named `_mo`.
#[derive(Clone, Debug, Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct LabourParams {
    /// Rs a month earned by a person of `wage_rel` 1 at the cutover: converts wage bills into persons.
    #[serde(default = "d_base_wage")]
    pub base_wage_rs: f64,
    /// 0 = each division's labour force is set so its cutover unemployment (before informal work) is `u0_raw`
    /// of its pool; 1 = from the data: persons x `working_age_share` x `share_1961` x `lfpr0`; 2 = the general
    /// divisions from the data and the educated from demand.
    #[serde(default)]
    pub lf_mode: u8,
    #[serde(default = "d_wa_share")]
    pub working_age_share: f64,
    /// Unemployment before informal absorption at the cutover, [general, educated] (lf_mode 0).
    #[serde(default = "d_u0")]
    pub u0_raw: [f64; 2],
    /// Standalone drift of working-age population and of the cells' persons (no external demography).
    #[serde(default = "d_pop_growth")]
    pub pop_growth_annual: f64,
    /// Annual growth of the educated divisions' weight among new entrants, relative to the general ones.
    #[serde(default = "d_drift")]
    pub entrant_edu_drift: f64,
    #[serde(default = "d_hoard")]
    pub hoard_lambda: f64,
    /// Elasticity of a plant's desired staff of a division to that division's wage over the plant's output
    /// price (both relative to the cutover): firms economise on dear labour.
    #[serde(default = "d_demand_elast")]
    pub demand_wage_elast: f64,
    #[serde(default = "d_u_fric")]
    pub u_fric: f64,
    #[serde(default = "d_absorb")]
    pub informal_absorb_base: f64,
    /// Informal workers over the general labour force at which absorption stops.
    #[serde(default = "d_inf_cap")]
    pub informal_cap: f64,
    #[serde(default = "d_u_ltp")]
    pub u_ltp: f64,
    #[serde(default = "d_kappa")]
    pub kappa: f64,
    #[serde(default = "d_phi_pi")]
    pub phi_pi: f64,
    /// Milestone 9.5 (D-212): above this general-pool unemployment rate the CPI pass-through into wages (`phi_pi`)
    /// tapers as 1 / (1 + `u_index_damp_slope` x (u - start)), down to `u_index_damp_floor` of itself (0 = off).
    #[serde(default)]
    pub u_index_damp_start: f64,
    #[serde(default = "d_damp_slope")]
    pub u_index_damp_slope: f64,
    #[serde(default = "d_damp_floor")]
    pub u_index_damp_floor: f64,
    #[serde(default = "d_g0")]
    pub g_surp0: f64,
    #[serde(default = "d_phi_u")]
    pub phi_u: f64,
    #[serde(default = "d_phi_tfp")]
    pub phi_tfp: f64,
    #[serde(default = "d_phi_union")]
    pub phi_union: f64,
    /// Default `u_target` of educated divisions.
    #[serde(default = "d_u_target")]
    pub u_target_educated: f64,
    /// A division counts in a recipe's skill cap when its share of the recipe's wage bill is at least this.
    #[serde(default = "d_cap_share")]
    pub cap_min_share: f64,
    /// Flow along an edge at an unchanged wage ratio, as a share of its maximum.
    #[serde(default = "d_mob_base")]
    pub mobility_base: f64,
    /// Extra pull on an edge per unit of the destination's shortage share.
    #[serde(default = "d_short_pull")]
    pub shortage_pull: f64,
    /// Public posts by division (wage-bill shares; default: the educated divisions by `share_1961`).
    #[serde(default)]
    pub public_mix: std::collections::BTreeMap<String, f64>,
    /// Public pay per person over the market wage of the same division.
    #[serde(default = "d_pub_prem")]
    pub public_wage_premium: f64,
    /// Milestone 7.5 (D-115): Rs a month earned by a person of a named division at the cutover, overriding
    /// `base_wage_rs x wage_rel` for it (its `wage_rel` becomes this over `base_wage_rs`).
    #[serde(default)]
    pub base_wage_rs_by_division: std::collections::BTreeMap<String, f64>,
    /// Milestone 9A.5 (D-155): divisions whose cutover earnings per person the boot solves so that the opening plant
    /// employs their data labour force (persons x `working_age_share` x `share_1961` x `lfpr0`) less
    /// `wage_solve_unemp`. The wage bill is unchanged; only the persons it pays move.
    #[serde(default)]
    pub wage_solve_divisions: Vec<String>,
    #[serde(default)]
    pub wage_solve_unemp: f64,
    #[serde(default = "d_lfpr_beta")]
    pub lfpr_edu_beta: f64,
    #[serde(default = "d_lfpr_gamma")]
    pub lfpr_wage_gamma: f64,
    /// Cell settlement index counted as urban, for agglomeration.
    #[serde(default = "d_urban_set")]
    pub urban_set: usize,
    #[serde(default = "d_agg")]
    pub agglomeration: f64,
    /// TFP by legacy sector: annual base drift, and the effects of education, foreign ownership and exporting.
    #[serde(default = "d_g_base")]
    pub tfp_g_base: [f64; N_LEGACY],
    #[serde(default = "d_beta_edu")]
    pub tfp_beta_edu: [f64; N_LEGACY],
    #[serde(default = "d_beta_fdi")]
    pub tfp_beta_fdi: [f64; N_LEGACY],
    #[serde(default = "d_beta_lbd")]
    pub tfp_beta_lbd: [f64; N_LEGACY],
}

impl Default for LabourParams {
    fn default() -> Self {
        toml::from_str("").expect("all keys have defaults")
    }
}

#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct Division {
    pub id: String,
    pub share_1961: f64,
    pub lfpr0: f64,
    pub wage_rel: f64,
    pub educated: bool,
    pub attrition_annual: f64,
    pub gulf_propensity: f64,
    pub union_baseline: f64,
    pub spillover: f64,
    /// Threshold of the wage rule: `u_ltp` (general) or the division's target (educated).
    pub u_threshold: f64,
}

#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct Edge {
    pub from: usize,
    pub to: usize,
    pub lag: usize,
    pub elast: f64,
    pub max_flow: f64,
    /// The destination pays more at the cutover: a training pipeline, scaled by `labour.train_scale`.
    pub upgrading: bool,
    /// D49 (D-239): a factory-entry route (rural and unskilled surplus into factory work after a short course), scaled by
    /// `labour.factory_entry` (0 by default: no flow).
    #[serde(default)]
    pub factory: bool,
}

#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct LabourCfg {
    pub divisions: Vec<Division>,
    pub edges: Vec<Edge>,
    /// Public posts' wage-bill share by division.
    pub public_mix: Vec<f64>,
    pub p: LabourParams,
}

pub(crate) fn compile_labour(
    raw: &[RawLabour],
    edges: &[RawMobilityEdge],
    p: LabourParams,
) -> Result<LabourCfg, ConfigError> {
    let bad = |m: String| ConfigError::Invalid(m);
    let n = raw.len().max(1);
    let divisions: Vec<Division> = if raw.is_empty() {
        vec![Division {
            id: "general".into(),
            share_1961: 1.0,
            lfpr0: 0.6,
            wage_rel: 1.0,
            educated: false,
            attrition_annual: 0.025,
            gulf_propensity: 0.0,
            union_baseline: 0.0,
            spillover: 0.0,
            u_threshold: p.u_ltp,
        }]
    } else {
        raw.iter()
            .map(|r| {
                let educated = match r.pool.as_deref() {
                    Some("educated") => true,
                    Some("general") => false,
                    Some(o) => return Err(bad(format!("labour division {}: pool {o}", r.id))),
                    None => r.edu_prereq.as_deref().is_some_and(|e| EDUCATED.contains(&e)),
                };
                let div = Division {
                    id: r.id.clone(),
                    share_1961: r.share_1961.unwrap_or(1.0 / n as f64),
                    lfpr0: r.lfpr0.unwrap_or(0.6),
                    wage_rel: match p.base_wage_rs_by_division.get(&r.id) {
                        Some(&rs) => rs / p.base_wage_rs.max(1e-9),
                        None => r.wage_rel.unwrap_or(1.0),
                    },
                    educated,
                    attrition_annual: r.attrition_annual.unwrap_or(0.025),
                    gulf_propensity: r.gulf_propensity.unwrap_or(0.0),
                    union_baseline: r.union_baseline.unwrap_or(0.0),
                    spillover: r.edu_queue_spillover.unwrap_or(0.0),
                    u_threshold: r.u_target.unwrap_or(if educated { p.u_target_educated } else { p.u_ltp }),
                };
                let ok = div.share_1961 >= 0.0
                    && (0.05..=1.0).contains(&div.lfpr0)
                    && div.wage_rel > 0.0
                    && (0.0..1.0).contains(&div.attrition_annual)
                    && (0.0..=1.0).contains(&div.spillover)
                    && div.u_threshold > 0.0;
                if ok {
                    Ok(div)
                } else {
                    Err(bad(format!("labour division {}: a value is out of range", r.id)))
                }
            })
            .collect::<Result<_, _>>()?
    };
    let pos = |id: &str| {
        divisions.iter().position(|x| x.id == id).ok_or_else(|| bad(format!("mobility edge: unknown division {id}")))
    };
    let edges = edges
        .iter()
        .map(|e| {
            let (from, to) = (pos(&e.from_id)?, pos(&e.to_id)?);
            if from == to || e.lag_months == 0 || !(0.0..=0.2).contains(&e.max_flow_mo) || e.wage_prem_elast < 0.0 {
                return Err(bad(format!("mobility edge {} -> {}: values", e.from_id, e.to_id)));
            }
            Ok(Edge {
                from,
                to,
                lag: e.lag_months,
                elast: e.wage_prem_elast,
                max_flow: e.max_flow_mo,
                upgrading: divisions[to].wage_rel > divisions[from].wage_rel,
                factory: false,
            })
        })
        .collect::<Result<Vec<_>, _>>()?;
    // D49 (D-239): the factory-entry routes, appended after the configured edges so their indices hold (ESTIMATES: three months'
    // course; the farm surplus may send up to 1.2% a month, the unskilled 1.0%, as the rural young went to Masan, Kaohsiung and Penang).
    let mut edges = edges;
    for (f, t, flow) in [("agri_fishery_workers", "industrial_craft_mech", 0.012), ("elementary_headload", "plant_operators_drivers", 0.010)] {
        if let (Ok(from), Ok(to)) = (pos(f), pos(t)) {
            edges.push(Edge { from, to, lag: 3, elast: 0.9, max_flow: flow, upgrading: false, factory: true });
        }
    }
    let mut public_mix = vec![0.0; divisions.len()];
    if p.public_mix.is_empty() {
        let ed: f64 = divisions.iter().filter(|x| x.educated).map(|x| x.share_1961).sum();
        for (k, x) in divisions.iter().enumerate() {
            public_mix[k] = if ed > 0.0 {
                if x.educated { x.share_1961 / ed } else { 0.0 }
            } else {
                1.0 / divisions.len() as f64
            };
        }
    } else {
        for (name, s) in &p.public_mix {
            public_mix[pos(name)?] += *s;
        }
        let total: f64 = public_mix.iter().sum();
        if (total - 1.0).abs() > 1e-6 {
            return Err(ConfigError::InvalidShareSum(format!("labour.public_mix sums to {total}")));
        }
    }
    let checks = [
        (p.base_wage_rs > 0.0, "base_wage_rs"),
        (p.lf_mode <= 2, "lf_mode"),
        ((0.0..1.0).contains(&p.working_age_share), "working_age_share"),
        (p.u0_raw.iter().all(|u| (0.0..0.9).contains(u)), "u0_raw"),
        ((0.0..=1.0).contains(&p.hoard_lambda), "hoard_lambda"),
        (p.informal_cap > 0.0 && p.kappa > 0.0 && p.u_ltp > 0.0, "informal_cap, kappa or u_ltp"),
    ];
    for (ok, what) in checks {
        if !ok {
            return Err(bad(format!("labour.{what} is out of range")));
        }
    }
    Ok(LabourCfg { divisions, edges, public_mix, p })
}
