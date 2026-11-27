# kerala_econ

Rust economic engine, Phase 1 and 2 of `docs/new_engine/phase1_2.md`. Changes from that spec: `DEVIATIONS.md`.
It is **not calibrated** and is not the engine of record. The legacy Python core v3 is.

## Engine switch
Lever `econ_rs.on` in `sim/policy/params/core_v3.yaml` (V3-285), dated like any lever.

| Value | What runs |
|---|---|
| 0 (default) | Legacy core v3 alone. `kerala_econ` is never imported, so no Rust toolchain or wheel is needed. |
| 1 | Legacy core v3, still of record, plus one shadow tick of `kerala_econ` a month. Headlines go in the month record under `econ_rs`. Nothing flows back. |

There is no setting that makes `kerala_econ` replace v3: it covers a small part of what v3 does.
Steer it with a `set_param` directive, or `levers.set("econ_rs.on", 1, "1962-01")`.

Limits of the on setting in a year run:
- The shadow record stays in the Sim's `history` (the pickle). `year.py` does not write it to `months.json` or `indicators.csv`.
- A Sim pickled before V3-285 has no such lever in its table. It runs legacy as normal, but `levers.set` cannot switch it on.

## Build and test (Windows, from this folder)
Needs Rust (stable, MSVC) and VS 2022 Build Tools (C++).

```powershell
cargo test
```

```powershell
C:\Users\anant\kerala-econ-venv\Scripts\maturin.exe build --release -m crates\econ-py\Cargo.toml -i C:\Users\anant\kerala-econ-venv\Scripts\python.exe
```

Install the wheel from `target\wheels\` into the Python that will import it (`pip install <wheel>`), or unzip it to
`target\pymodule` and add that folder to `PYTHONPATH`. It is an abi3 wheel (Python 3.10 or later). Then:

```powershell
C:\Users\anant\kerala-econ-venv\Scripts\python.exe -m pytest tests\py -q
```

The switch test is `sim/tests/test_core_v3_econ_rs.py`; its two on-path tests are skipped without the module.

## Layout
`econ-ledger` (accounts) <- `econ-types` (state, input, output) <- `econ-config` (TOML compiler, levers) <- `econ-prod`,
`econ-households` <- `econ-engine` (the monthly tick; acceptance tests in its `tests/`) <- `econ-py` (Python module).

`config/cells.toml` is **synthetic placeholder data**.
