//! TOML schemas, the config compiler (strings are interned to dense indices once, at boot) and dated levers.
//! Ids are positions in name-sorted lists, so they are the same on every platform.
use std::path::Path;

use econ_types::LeverPatch;

mod catalog;
mod cluster;
mod compile;
mod construction;
mod finance;
mod labour;
mod spatial;
mod raw;
mod world;
pub use finance::{
    CompanyKind, Distress, FdiParams, FinanceParams, FirmParams, IcorBasis, Fiscal, Ownership, PortfolioParams, RawBank, RawCompany,
    RawFacility, Resolution, Underwriting,
};
pub use compile::*;
pub use cluster::{ClusterParams, ClusterTables, Variant};
pub use world::{Commodity, FxParams, Region, TradeParams, World};
pub use construction::{Archetype, ConstructionCfg, ConstructionParams, Stream};
pub use labour::{Division, Edge, LabourCfg, LabourParams};
pub use spatial::{travel_times, SpatialCfg, SpatialParams, Taluk};
pub(crate) const N_LEGACY: usize = econ_types::N_LEGACY_SECTORS;
pub use raw::{BufferStock, ByClass, CutoverTargets, EngineParams, EnsembleCfg, HouseholdParams, Opening, PriceRule, Rationing};

pub const CONFIG_FILES: [&str; 9] = [
    "engine.toml",
    "goods.toml",
    "recipes.toml",
    "sol_consumption.toml",
    "policy_levers.toml",
    "cells.toml",
    "world.toml",
    "companies.toml",
    "banks.toml",
];

#[derive(Debug, thiserror::Error)]
pub enum ConfigError {
    #[error("cannot read {0}: {1}")]
    Io(String, std::io::Error),
    #[error("TOML: {0}")]
    Parse(String),
    #[error("unknown good: {0}")]
    UnknownGood(String),
    #[error("unknown lever: {0}")]
    UnknownLever(String),
    #[error("shares do not sum to 1: {0}")]
    InvalidShareSum(String),
    #[error("sol_tiers must be strictly ascending in sol")]
    UnsortedSolTiers,
    #[error("invalid config: {0}")]
    Invalid(String),
}

/// Month index: 1961-12 is 0, 1962-01 is 1.
pub fn month_index(year: i32, month: u8) -> i32 {
    (year - 1961) * 12 + (month as i32 - 12)
}

#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct Lever {
    pub name: String,
    pub default: f64,
    /// (month index, value), ascending.
    pub changes: Vec<(i32, f64)>,
}

impl Lever {
    pub fn at(&self, idx: i32) -> f64 {
        let n = self.changes.partition_point(|c| c.0 <= idx);
        if n == 0 {
            self.default
        } else {
            self.changes[n - 1].1
        }
    }
}

impl CompiledConfig {
    /// Resolve every lever for a month; patches apply to this resolution only.
    pub fn resolve_levers(&self, idx: i32, patches: &[LeverPatch], out: &mut Vec<f64>) -> Result<(), ConfigError> {
        out.clear();
        out.extend(self.levers.iter().map(|l| l.at(idx)));
        for &(id, g) in &self.lever_drift {
            out[id] *= (1.0 + g).powf(idx.max(0) as f64 / 12.0);
        }
        for p in patches {
            let id = self.lever_id(&p.key).ok_or_else(|| ConfigError::UnknownLever(p.key.clone()))?;
            if !p.value.is_finite() {
                return Err(ConfigError::Invalid(format!("lever patch {} is not finite", p.key)));
            }
            out[id] = p.value;
        }
        Ok(())
    }

    pub fn lever_id(&self, name: &str) -> Option<usize> {
        self.levers.binary_search_by(|l| l.name.as_str().cmp(name)).ok()
    }
    pub fn good_id(&self, name: &str) -> Option<usize> {
        self.goods.binary_search_by(|g| g.id.as_str().cmp(name)).ok()
    }
    pub fn recipe_id(&self, name: &str) -> Option<usize> {
        // 1965 builds A2 (D-301): the catalogue is sorted by id; appended recipes follow it (looked up one by one).
        let n = self.recipes.iter().position(|r| r.appended).unwrap_or(self.recipes.len());
        self.recipes[..n]
            .binary_search_by(|r| r.id.as_str().cmp(name))
            .ok()
            .or_else(|| self.recipes[n..].iter().position(|r| r.id == name).map(|i| n + i))
    }
    pub fn need_id(&self, name: &str) -> Option<usize> {
        self.needs.binary_search_by(|n| n.id.as_str().cmp(name)).ok()
    }
}

/// Files read when present: the registries and blueprints of the full catalogue.
pub const OPTIONAL_FILES: [&str; 5] = ["sectors.toml", "labour_groups.toml", "construction.toml", "taluks.toml", "local_bodies.toml"];
/// A hand-written file deep-merged over the others (after the catalogue schema is mapped): the engine-side
/// settings of a generated catalogue, kept out of its generated files.
pub const DIR_OVERLAY: &str = "overlay.toml";

/// The TOML text of each config file, in `CONFIG_FILES` order, then the optional files found (name, text).
#[derive(Clone, Debug, serde::Serialize, serde::Deserialize)]
pub struct ConfigSources(pub Vec<String>, pub Vec<(String, String)>, pub Vec<(String, String)>);

impl ConfigSources {
    pub fn read(dir: &Path) -> Result<Self, ConfigError> {
        let main = CONFIG_FILES
            .iter()
            .map(|f| {
                let p = dir.join(f);
                std::fs::read_to_string(&p).map_err(|e| ConfigError::Io(p.display().to_string(), e))
            })
            .collect::<Result<Vec<_>, _>>()?;
        let mut extra = Vec::new();
        for f in OPTIONAL_FILES {
            let p = dir.join(f);
            if p.exists() {
                let text = std::fs::read_to_string(&p).map_err(|e| ConfigError::Io(p.display().to_string(), e))?;
                extra.push((f.to_string(), text));
            }
        }
        let p = dir.join(DIR_OVERLAY);
        let mut overlays = Vec::new();
        if p.exists() {
            let text = std::fs::read_to_string(&p).map_err(|e| ConfigError::Io(p.display().to_string(), e))?;
            // The overlay may name a cutover file (`[engine] cutover`), merged after it (Milestone 6).
            let cutover = text
                .parse::<toml::Table>()
                .ok()
                .and_then(|t| t.get("engine")?.get("cutover")?.as_str().map(str::to_string));
            overlays.push((DIR_OVERLAY.to_string(), text));
            if let Some(f) = cutover.filter(|f| !f.is_empty()) {
                let p = dir.join(&f);
                let text = std::fs::read_to_string(&p).map_err(|e| ConfigError::Io(p.display().to_string(), e))?;
                overlays.push((f, text));
            }
        }
        Ok(ConfigSources(main, extra, overlays))
    }

    pub fn file_mut(&mut self, name: &str) -> &mut String {
        let i = CONFIG_FILES.iter().position(|f| *f == name).expect("known config file");
        &mut self.0[i]
    }
}

pub struct ConfigCompiler;

impl ConfigCompiler {
    pub fn load(dir: &Path, overlay_toml: Option<&str>) -> Result<CompiledConfig, ConfigError> {
        let mut cfg = Self::compile(&ConfigSources::read(dir)?, overlay_toml)?;
        let history = cfg.world.fx.price_history_csv.clone();
        if !history.is_empty() {
            let p = dir.join(&history);
            let text = std::fs::read_to_string(&p).map_err(|e| ConfigError::Io(p.display().to_string(), e))?;
            cfg.world.attach_history(&text)?;
        }
        let rain = cfg.engine.ensemble.rain_csv.clone();
        if !rain.is_empty() {
            let p = dir.join(&rain);
            let text = std::fs::read_to_string(&p).map_err(|e| ConfigError::Io(p.display().to_string(), e))?;
            cfg.engine.ensemble.rain_years = parse_rain_years(&text)?;
        }
        Ok(cfg)
    }

    /// The files have distinct top-level keys and are merged into one table; the overlay is then deep-merged on it.
    /// Arrays of tables whose items have an `id` merge by id, so an overlay can add or amend goods, recipes and needs.
    pub fn compile(src: &ConfigSources, overlay_toml: Option<&str>) -> Result<CompiledConfig, ConfigError> {
        let parse = |s: &str, name: &str| {
            s.parse::<toml::Table>().map_err(|e| ConfigError::Parse(format!("{name}: {e}")))
        };
        let mut all = toml::Table::new();
        let files = CONFIG_FILES.iter().copied().zip(src.0.iter()).chain(src.1.iter().map(|(n, t)| (n.as_str(), t)));
        for (name, text) in files {
            for (k, v) in parse(text, name)? {
                if all.insert(k.clone(), v).is_some() {
                    return Err(ConfigError::Parse(format!("{name}: top-level key {k} appears twice")));
                }
            }
        }
        // The research catalogue's schema is mapped onto the engine's before any overlay.
        if catalog::is_catalogue(&all) {
            catalog::adapt(&mut all)?;
        }
        for (name, o) in &src.2 {
            merge_table(&mut all, parse(o, name)?);
        }
        if let Some(o) = overlay_toml {
            merge_table(&mut all, parse(o, "overlay")?);
        }
        let raw: raw::RawConfig = toml::Value::Table(all)
            .try_into()
            .map_err(|e: toml::de::Error| ConfigError::Parse(e.to_string()))?;
        compile::compile(raw)
    }
}

/// The monsoon bootstrap table: `year, m1..m12` rows of rain ratios to the normal.
fn parse_rain_years(text: &str) -> Result<Vec<[f64; 12]>, ConfigError> {
    let bad = |m: String| ConfigError::Invalid(format!("rain years: {m}"));
    let mut out = Vec::new();
    for (n, line) in text.lines().enumerate().skip(1).filter(|(_, l)| !l.trim().is_empty()) {
        let cells: Vec<&str> = line.split(',').map(str::trim).collect();
        if cells.len() != 13 {
            return Err(bad(format!("line {} needs year and 12 ratios", n + 1)));
        }
        let mut row = [0.0; 12];
        for (m, c) in cells[1..].iter().enumerate() {
            row[m] = c.parse::<f64>().ok().filter(|x| x.is_finite() && *x >= 0.0).ok_or_else(|| bad(format!("line {}: {c}", n + 1)))?;
        }
        out.push(row);
    }
    if out.is_empty() {
        return Err(bad("no rows".into()));
    }
    Ok(out)
}

fn merge_table(base: &mut toml::Table, over: toml::Table) {
    for (k, v) in over {
        match base.get_mut(&k) {
            Some(old) => merge_value(old, v),
            None => {
                base.insert(k, v);
            }
        }
    }
}

fn item_id(v: &toml::Value) -> Option<&str> {
    v.as_table().and_then(|t| t.get("id")).and_then(|i| i.as_str())
}

fn merge_value(base: &mut toml::Value, over: toml::Value) {
    use toml::Value::{Array, Table};
    match (base, over) {
        (Table(b), Table(o)) => merge_table(b, o),
        (Array(b), Array(o)) if !o.is_empty() && o.iter().chain(b.iter()).all(|v| item_id(v).is_some()) => {
            for item in o {
                let id = item_id(&item).unwrap_or_default().to_string();
                match b.iter_mut().find(|x| item_id(x) == Some(id.as_str())) {
                    Some(x) => merge_value(x, item),
                    None => b.push(item),
                }
            }
        }
        (b, o) => *b = o,
    }
}
