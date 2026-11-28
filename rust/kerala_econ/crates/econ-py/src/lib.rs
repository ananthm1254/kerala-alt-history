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

    fn add_facility_project(&mut self, company_id: &str, recipe_id: &str, capex_lakh: f64, build_months: u16) -> PyResult<()> {
        self.inner.add_facility_project(company_id, recipe_id, capex_lakh, build_months).map_err(value_err)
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
        Ok(d)
    }
}

#[pymodule]
fn kerala_econ(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<Engine>()
}
