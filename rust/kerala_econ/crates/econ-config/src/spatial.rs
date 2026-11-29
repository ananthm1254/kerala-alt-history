//! Spatial schema (`taluks.toml`): the taluk registry with its road and rail links, recipe locations and the
//! `[spatial]` block. Travel times between all taluks are shortest paths over the links (Dijkstra at boot).
use std::collections::BTreeMap;

use serde::Deserialize;

use crate::ConfigError;

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RawLink {
    pub id: String,
    pub hours: f64,
}

#[derive(Clone, Debug, Deserialize)]
pub struct RawTaluk {
    pub id: String,
    /// Cell division 0..4 (Travancore, Cochin, South Malabar, North Malabar, South Canara).
    pub division: usize,
    #[serde(default)]
    pub is_urban_pole: bool,
    #[serde(default)]
    pub is_port_node: bool,
    pub init_pop_share: f64,
    #[serde(default)]
    pub electrification: f64,
    #[serde(default = "one")]
    pub road_quality: f64,
    #[serde(default)]
    pub neighbours: Vec<RawLink>,
}

fn one() -> f64 {
    1.0
}

/// Where a recipe's plant stands, as shares by taluk (default: by population).
#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RawLocation {
    pub recipe: String,
    pub shares: BTreeMap<String, f64>,
}

macro_rules! dflt {
    ($($name:ident: $v:expr;)*) => { $(fn $name() -> f64 { $v })* };
}
dflt! {
    d_comm: 0.65;
    d_max: 4.0;
    d_freight: 0.04;
    d_wedge: 0.01;
    d_ship: 0.6;
    d_short: 0.8;
    d_prem: 0.5;
    d_band: 0.15;
}

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SpatialParams {
    /// Commuting decay per hour of travel, and the longest commute or haul counted.
    #[serde(default = "d_comm")]
    pub lambda_comm: f64,
    #[serde(default = "d_max")]
    pub max_hours: f64,
    /// Price added to a local good per hour it is hauled, as a share of its price.
    #[serde(default = "d_freight")]
    pub freight_cost_per_hr: f64,
    /// Price wedge of a traded good per hour from the nearest port.
    #[serde(default = "d_wedge")]
    pub freight_wedge: f64,
    /// Decay per hour of the share of a local surplus shipped to a taluk short of it.
    #[serde(default = "d_ship")]
    pub lambda_ship: f64,
    /// Local price rise per unit of unmet local demand.
    #[serde(default = "d_short")]
    pub shortage_price: f64,
    /// Local wage response to the log of local labour tightness, and its band around the state wage.
    #[serde(default = "d_prem")]
    pub wage_premium_elast: f64,
    #[serde(default = "d_band")]
    pub wage_band: f64,
    /// Taluk wage premia and consumer prices, rolled up to the five divisions, reach the household cells: wage
    /// income is redistributed between divisions (the state bill unchanged) and each cell's effective price is
    /// scaled by its division's price level (Milestone 5.5).
    #[serde(default)]
    pub cell_feedback_on: bool,
}

impl Default for SpatialParams {
    fn default() -> Self {
        toml::from_str("").expect("all keys have defaults")
    }
}

#[derive(Clone, Debug)]
pub struct Taluk {
    pub id: String,
    pub division: usize,
    pub is_urban_pole: bool,
    pub is_port_node: bool,
    pub pop_share: f64,
    pub electrification: f64,
    pub road_quality: f64,
}

#[derive(Clone, Debug)]
pub struct SpatialCfg {
    /// "taluk" mode: false = one statewide node.
    pub on: bool,
    pub taluks: Vec<Taluk>,
    /// Undirected links (a, b, hours).
    pub links: Vec<(usize, usize, f64)>,
    /// Plant location of each recipe, `[recipe][taluk]`, rows summing to 1.
    pub location: Vec<Vec<f64>>,
    pub p: SpatialParams,
}

pub(crate) fn compile_spatial(
    mode: &str,
    raw: &[RawTaluk],
    locations: &[RawLocation],
    p: SpatialParams,
    recipe_ids: &[String],
) -> Result<SpatialCfg, ConfigError> {
    let bad = |m: String| ConfigError::Invalid(m);
    let on = match mode {
        "single" => false,
        "taluk" => true,
        m => return Err(bad(format!("engine.spatial_mode {m}: single or taluk"))),
    };
    if on && raw.is_empty() {
        return Err(bad("spatial_mode taluk needs a [[taluk]] registry (taluks.toml)".into()));
    }
    let total: f64 = raw.iter().map(|t| t.init_pop_share).sum();
    if !raw.is_empty() && (total - 1.0).abs() > 1e-4 {
        return Err(ConfigError::InvalidShareSum(format!("taluk init_pop_share sums to {total}")));
    }
    let taluks: Vec<Taluk> = raw
        .iter()
        .map(|t| {
            if t.division >= econ_types::N_DIV || t.init_pop_share < 0.0 {
                return Err(bad(format!("taluk {}: division or init_pop_share", t.id)));
            }
            Ok(Taluk {
                id: t.id.clone(),
                division: t.division,
                is_urban_pole: t.is_urban_pole,
                is_port_node: t.is_port_node,
                pop_share: t.init_pop_share / total,
                electrification: t.electrification,
                road_quality: t.road_quality,
            })
        })
        .collect::<Result<_, _>>()?;
    let pos = |id: &str| taluks.iter().position(|t| t.id == id).ok_or_else(|| bad(format!("unknown taluk {id}")));
    let mut links = Vec::new();
    for (a, t) in raw.iter().enumerate() {
        for n in &t.neighbours {
            let b = pos(&n.id)?;
            if !(n.hours > 0.0) || a == b {
                return Err(bad(format!("taluk {}: link to {} needs positive hours", t.id, n.id)));
            }
            if !links.iter().any(|&(x, y, _)| (x, y) == (a.min(b), a.max(b))) {
                links.push((a.min(b), a.max(b), n.hours));
            }
        }
    }
    let nz = taluks.len();
    let pop: Vec<f64> = taluks.iter().map(|t| t.pop_share).collect();
    let mut location = vec![pop.clone(); recipe_ids.len()];
    for l in locations {
        let r = recipe_ids.iter().position(|x| *x == l.recipe).ok_or_else(|| bad(format!("location: recipe {}", l.recipe)))?;
        let mut row = vec![0.0; nz];
        for (t, s) in &l.shares {
            row[pos(t)?] += *s;
        }
        let s: f64 = row.iter().sum();
        if s <= 0.0 || row.iter().any(|x| *x < 0.0) {
            return Err(bad(format!("location of {}: shares", l.recipe)));
        }
        location[r] = row.iter().map(|x| x / s).collect();
    }
    Ok(SpatialCfg { on, taluks, links, location, p })
}

/// All-pairs shortest travel times over the links (Dijkstra from every taluk); unreachable pairs are infinite.
pub fn travel_times(n: usize, links: &[(usize, usize, f64)]) -> Vec<f64> {
    let mut adj = vec![Vec::new(); n];
    for &(a, b, h) in links {
        adj[a].push((b, h));
        adj[b].push((a, h));
    }
    let mut tau = vec![f64::INFINITY; n * n];
    for s in 0..n {
        let d = &mut tau[s * n..(s + 1) * n];
        let mut done = vec![false; n];
        d[s] = 0.0;
        for _ in 0..n {
            // Dense graphs of ~80 nodes: a linear scan beats a heap.
            let Some(u) = (0..n).filter(|&i| !done[i] && d[i].is_finite()).min_by(|&a, &b| d[a].total_cmp(&d[b])) else {
                break;
            };
            done[u] = true;
            for &(v, h) in &adj[u] {
                if d[u] + h < d[v] {
                    d[v] = d[u] + h;
                }
            }
        }
    }
    tau
}
