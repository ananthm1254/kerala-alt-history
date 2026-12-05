//! `import kerala_econ`: the engine as a black box taking and returning plain dicts.
use std::path::Path;

use econ_types::MonthlyInput;
use pyo3::exceptions::{PyRuntimeError, PyValueError};
use pyo3::prelude::*;
use pyo3::types::{PyBytes, PyDict};

fn value_err(e: impl std::fmt::Display) -> PyErr {
    PyValueError::new_err(e.to_string())
}

#[pyclass]
struct Engine {
    inner: econ_engine::Engine,
}

#[pymethods]
impl Engine {
    #[staticmethod]
    #[pyo3(signature = (config_dir, overlay_toml=None, seed=1962))]
    fn from_config_dir(config_dir: &str, overlay_toml: Option<&str>, seed: u64) -> PyResult<Self> {
        let inner = econ_engine::Engine::from_config_dir(Path::new(config_dir), overlay_toml, seed).map_err(value_err)?;
        Ok(Engine { inner })
    }

    fn tick_month<'py>(&mut self, py: Python<'py>, input: &Bound<'py, PyAny>) -> PyResult<Bound<'py, PyAny>> {
        let input: MonthlyInput = pythonize::depythonize(input).map_err(value_err)?;
        let out = self.inner.tick_month(&input).map_err(|e| PyRuntimeError::new_err(e.to_string()))?;
        pythonize::pythonize(py, &out).map_err(value_err)
    }

    fn snapshot_bytes<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyBytes>> {
        let blob = self.inner.snapshot_bytes().map_err(value_err)?;
        Ok(PyBytes::new_bound(py, &blob))
    }

    fn spawn_company_toml(&mut self, blueprint: &str) -> PyResult<()> {
        self.inner.spawn_company_toml(blueprint).map_err(value_err)
    }

    /// Milestone 8: `taluk_id` places the plant in a taluk (taluk mode).
    #[pyo3(signature = (company_id, recipe_id, capex_lakh, build_months, taluk_id=None))]
    fn add_facility_project(
        &mut self,
        company_id: &str,
        recipe_id: &str,
        capex_lakh: f64,
        build_months: u16,
        taluk_id: Option<&str>,
    ) -> PyResult<()> {
        self.inner.add_facility_project_at(company_id, recipe_id, capex_lakh, build_months, taluk_id).map_err(value_err)
    }

    fn restore_bytes(&mut self, blob: &[u8]) -> PyResult<()> {
        self.inner.restore_bytes(blob).map_err(value_err)
    }

    /// Names behind the integer ids of the output vectors, and the cells' remittance shares.
    fn catalogue<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyDict>> {
        let c = self.inner.config();
        let d = PyDict::new_bound(py);
        d.set_item("goods", c.goods.iter().map(|g| g.id.as_str()).collect::<Vec<_>>())?;
        d.set_item("recipes", c.recipes.iter().map(|r| r.id.as_str()).collect::<Vec<_>>())?;
        d.set_item("needs", c.needs.iter().map(|n| n.id.as_str()).collect::<Vec<_>>())?;
        d.set_item("companies", self.inner.state().finance.companies.iter().map(|x| x.id.as_str()).collect::<Vec<_>>())?;
        d.set_item("banks", c.banks.iter().map(|b| b.id.as_str()).collect::<Vec<_>>())?;
        d.set_item("regions", c.world.regions.iter().map(|r| r.id.as_str()).collect::<Vec<_>>())?;
        d.set_item("levers", c.levers.iter().map(|l| l.name.as_str()).collect::<Vec<_>>())?;
        d.set_item("remittance_shares", c.cells.income_shares.iter().map(|s| s[3]).collect::<Vec<_>>())?;
        d.set_item("paths", c.paths.iter().map(|p| p.0.as_str()).collect::<Vec<_>>())?;
        d.set_item("opening_public_wage_bill", c.cells.opening_public)?;
        d.set_item("opening_remittances", c.cells.opening_remit)?;
        d.set_item("cutover_source", c.cutover.source.as_str())?;
        // Milestone 9B: what Core v3's lever mirror and domain feeds need.
        let defaults = PyDict::new_bound(py);
        for l in &c.levers {
            defaults.set_item(l.name.as_str(), l.default)?;
        }
        d.set_item("lever_defaults", defaults)?;
        d.set_item("labour_groups", c.labour.divisions.iter().map(|x| x.id.as_str()).collect::<Vec<_>>())?;
        d.set_item("labour_educated", c.labour.divisions.iter().map(|x| x.educated).collect::<Vec<_>>())?;
        d.set_item(
            "good_legacy_sector",
            c.goods.iter().map(|g| c.sectors[g.sector.ix()].legacy).collect::<Vec<_>>(),
        )?;
        d.set_item("recipe_output_good", c.recipes.iter().map(|r| r.output).collect::<Vec<_>>())?;
        d.set_item("plan_good", c.goods[c.plan_good].id.as_str())?;
        Ok(d)
    }

    /// Milestone 9B: working-age persons by labour group as the engine holds them now.
    fn labour_pop(&self) -> Vec<f64> {
        self.inner.state().labour.pop.clone()
    }

    /// Milestone 9B: public posts filled by labour group as the engine holds them now (persons).
    fn labour_public_posts(&self) -> Vec<f64> {
        self.inner.state().labour.emp_public.clone()
    }

    /// Milestone 9B: the cells' wealth (450, engine order), Rs lakh.
    fn cell_wealth(&self) -> Vec<f64> {
        self.inner.state().hh_wealth.clone()
    }

    /// The 7x10 ledger (rows Hh, Firm, Gov, Bank, Rbk, Inf, Row; columns Cur, Dep, Res, GovBond, Fx, WcLoan,
    /// TermLoan, SmallSav, InfClaim, ExtDebt): assets positive, liabilities negative, Rs lakh.
    fn ledger(&self) -> Vec<Vec<f64>> {
        let l = &self.inner.state().ledger;
        econ_types::INSTITUTIONS.iter().map(|&i| econ_types::INSTRUMENTS.iter().map(|&j| l.get(i, j)).collect()).collect()
    }

    /// The cutover month's outside flows as an input dict (public payroll and remittances by cell).
    fn opening_input<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyAny>> {
        pythonize::pythonize(py, &self.inner.opening_input()).map_err(value_err)
    }
}

/// Runs one booted engine under every seed in parallel (rayon, without the GIL) over the list of monthly input
/// dicts, and returns `{metric: {"p10": [...], "p50": [...], "p90": [...]}}` by month, plus `seeds` and `months`.
/// Milestone 9D: `channels` (a subset of "world", "monsoon", "project", "finance") switches those shock channels on
/// (and `engine.shocks_on`); `overlay_toml` must then have no `[engine]` table of its own (set the channels there instead).
#[pyfunction]
#[pyo3(signature = (config_dir, overlay_toml, monthly_inputs, seeds, channels=None))]
fn run_ensemble<'py>(
    py: Python<'py>,
    config_dir: &str,
    overlay_toml: Option<&str>,
    monthly_inputs: &Bound<'py, PyAny>,
    seeds: Vec<u64>,
    channels: Option<Vec<String>>,
) -> PyResult<Bound<'py, PyDict>> {
    let overlay_toml = match channels {
        None => overlay_toml.map(str::to_string),
        Some(ch) => {
            let extra = econ_engine::ensemble::channels_overlay(&ch).map_err(value_err)?;
            match overlay_toml {
                Some(o) if o.contains("[engine") => {
                    return Err(value_err("overlay_toml has an [engine] table: set the channels there, or drop `channels`"))
                }
                Some(o) => Some(format!("{o}
{extra}")),
                None => Some(extra),
            }
        }
    };
    let overlay_toml = overlay_toml.as_deref();
    let inputs: Vec<MonthlyInput> = pythonize::depythonize(monthly_inputs).map_err(value_err)?;
    let dir = config_dir.to_string();
    let overlay = overlay_toml.map(str::to_string);
    let first = seeds.first().copied().unwrap_or(1962);
    let result = py.allow_threads(move || {
        let base = econ_engine::Engine::from_config_dir(Path::new(&dir), overlay.as_deref(), first)
            .map_err(|e| e.to_string())?;
        econ_engine::ensemble::run(&base, &inputs, &seeds).map_err(|e| e.to_string())
    });
    let ens = result.map_err(PyRuntimeError::new_err)?;
    let d = PyDict::new_bound(py);
    for (name, b) in econ_engine::ensemble::METRICS.iter().zip(&ens.bands) {
        let band = PyDict::new_bound(py);
        band.set_item("p10", b.p10.clone())?;
        band.set_item("p50", b.p50.clone())?;
        band.set_item("p90", b.p90.clone())?;
        d.set_item(*name, band)?;
    }
    d.set_item("seeds", ens.seeds)?;
    d.set_item("months", ens.months)?;
    Ok(d)
}

#[pymodule]
fn kerala_econ(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<Engine>()?;
    m.add_function(wrap_pyfunction!(run_ensemble, m)?)
}
