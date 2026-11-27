use std::path::PathBuf;

use econ_config::*;
use econ_types::LeverPatch;

fn sources() -> ConfigSources {
    ConfigSources::read(&PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../config")).unwrap()
}

fn replace(file: &str, from: &str, to: &str) -> Result<CompiledConfig, ConfigError> {
    let mut s = sources();
    let text = s.file_mut(file).replace("\r\n", "\n");
    assert!(text.contains(from), "fixture text not found: {from}");
    *s.file_mut(file) = text.replacen(from, to, 1);
    ConfigCompiler::compile(&s, None)
}

#[test]
fn starter_config_compiles() {
    ConfigCompiler::compile(&sources(), None).unwrap();
}

#[test]
fn test_config_validation_rejects_bad_toml() {
    let dangling = replace("recipes.toml", r#"good = "raw_rubber""#, r#"good = "no_such_good""#);
    assert!(matches!(dangling, Err(ConfigError::UnknownGood(_))), "{dangling:?}");
    let short = replace("sol_consumption.toml", "services = 0.10 }", "services = 0.05 }");
    assert!(matches!(short, Err(ConfigError::InvalidShareSum(_))), "{short:?}");
    let unsorted = replace("sol_consumption.toml", "sol = 1.5", "sol = 0.5");
    assert!(matches!(unsorted, Err(ConfigError::UnsortedSolTiers)), "{unsorted:?}");
}

#[test]
fn test_dated_lever_resolution() {
    let overlay = r#"
[levers."test.rate"]
default = 0.04
changes = [{ from = "1964-09", value = 0.050 }, { from = "1963-01", value = 0.045 }]
"#;
    let cfg = ConfigCompiler::compile(&sources(), Some(overlay)).unwrap();
    let id = cfg.lever_id("test.rate").unwrap();
    assert_eq!(month_index(1961, 12), 0);
    assert_eq!(month_index(1962, 1), 1);
    let mut v = Vec::new();
    let mut at = |y, m, p: &[LeverPatch]| {
        cfg.resolve_levers(month_index(y, m), p, &mut v).unwrap();
        v[id]
    };
    assert_eq!(at(1962, 12, &[]), 0.04);
    assert_eq!(at(1963, 1, &[]), 0.045);
    assert_eq!(at(1964, 8, &[]), 0.045);
    assert_eq!(at(1964, 9, &[]), 0.050);
    let patch = [LeverPatch { key: "test.rate".into(), value: 0.2 }];
    assert_eq!(at(1964, 9, &patch), 0.2);
    assert_eq!(at(1964, 10, &[]), 0.050);
}
