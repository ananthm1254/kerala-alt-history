# World Core

The World core runs every post-1947 engine month by month from a single command. It orchestrates state, calendar dispatch, dependency ordering, and execution modes.

## The World

`World` holds all global state during a simulation run.
- It exposes a unified read/write interface for engines via `world.get()` and `world.put()`.
- State paths follow `engine_key.field` notation.
- An engine owns only the paths it explicitly declares in `writes`. Writing outside this raises `OwnershipError`.

## The Four Modes

Each engine runs in one of four modes per year, configured in `sim/params/world_modes.yaml`:

| Mode | Behavior | Use Case |
|---|---|---|
| `import` | Loads approved canon records; performs no simulation. | Approved historical years. |
| `native` | Runs step logic and updates shared state read by other engines. | Unapproved or forward simulation years. |
| `shadow` | Simulates normally, but writes exclusively to `world.shadow[key]`. | Testing new engines across approved years without mutating canon. |
| `off` | The engine is skipped entirely. | Engines before their active era. |

If a non-shadow engine attempts to read state from a shadow engine, `ShadowLeak` is raised.

## Adding an Engine

1. Subclass `BaseEngine` in `sim/kerala_sim/world/engines/<key>.py`.
2. Set class attributes:
   - `key`: Unique engine identifier string.
   - `cadence`: Subset of `{"M", "Q", "A", "S", "D", "T", "L"}`.
   - `reads`: Tuple of path strings read by this engine.
   - `writes`: Tuple of owned path prefixes (each starting with `f"{key}."`).
   - `after`: Optional tuple of engine keys that must run before this engine.
3. Implement `step(self, world, tick, due, rng) -> Result`.
4. Register the engine in `sim/params/engines.yaml`:
   ```yaml
   - {key: myengine, module: kerala_sim.world.engines.myengine, class: MyEngine, enabled: true}
   ```

## Lagged Reads

Direct reads `reads = ("other.field",)` enforce run-order dependencies. If two engines require each other's data in the same month, an `OrderError` cycle is raised.
To break cycles, use a lagged read:
- Prefix the path with `~`, such as `~other.field`.
- The engine reads the value from the previous month snapshot stored in `world.lag`.
- Lagged reads create no dependency edge during topological sort.

## Run Folder Layout

Runs are written by `write_run()` into `sim/runs/<run_id>/`:
```
sim/runs/<run_id>/
  inputs.yaml           # Metadata, engine list, and active mode rules
  months.json           # Monthly records excluding shadow data
  indicators.csv        # Table of monthly indicator values (period first)
  proposals.json        # Proposals generated across all months
  summary.md            # Run summary markdown
  world/
    world.json          # Serialized world state, shadow state, and ledger
    <engine_key>/       # Custom state saved by individual engines
  shadow/
    <engine_key>/
      months.json       # Shadow engine monthly outputs
```

## CLI Usage

Run from `sim/`:
```bash
# Print registered engines and topological order
python -m kerala_sim.world list

# Run months
python -m kerala_sim.world run 1950-01 1950-12 --seed 1950 [--tag mytag]

# Rerun a year with specific engines in shadow mode
python -m kerala_sim.world rerun 1948 --shadow health,census --seed 1948
```

## Importing Canon

Approved historical periods are configured in `sim/params/canon_runs.yaml`, mapping month spans to canon run outputs.
In `import` mode, the `canon` engine (`CanonRecord`) re-emits the exact monthly events, draws, and indicators from approved runs so historical months match canon without re-simulation.
Other domain engines implement `load_canon` to populate their internal state during imported months and `handover` to rebuild it before the first native month begins.

CLI commands:
```bash
python -m kerala_sim.world rerun 1947-08..1948-12
python -m kerala_sim.world rerun 1949 --shadow <keys>
```

## Monthly adapters

| Key | Owns | Native | Import | Handover |
|---|---|---|---|---|
| `climate` | `climate.month` | Real IMD Kerala monthly rain vs 1901-46 normal (`eco.climate_month`) | Loads canon `climate` block | None |
| `population` | `population.total` | Interim monthly population interpolation / compounding (`population(y, m)`) | Evaluates `population(y, m)` | None |
| `agriculture` | `agriculture.food`, `agriculture.harvests`, `agriculture.stock_t` | Crop harvests, rice consumption, state imports, open-market premium (`eco.food_month`) | Loads canon `food` block; populates lazy harvests | Rebuilds `FoodState(stock_t)` from last imported month |
| `money` | `money.month` | Kerala CPI, bank rate, Reserve Bank of Kerala note issue (`eco.money_month`) | Loads canon `money` block; tracks CPI history | Rebuilds `MoneyState` (CPI, WPI, premium, bank rate, notes, RBK open) from last imported month |
| `festivals` | `festivals.month` | Computes moving festival dates falling in month (`festivals.year_dates`) | Same as native | None |

WPI anchors (`sim/params/wpi_anchors.yaml`) and population (`sim/params/population_interim.yaml`) are interim until P2 and P3.

## Politics, legislature and econ adapters

| Key | Owns | Native | Import | Handover |
|---|---|---|---|---|
| `econ` | `econ.year`, `econ.politics_inputs`, `econ.budget`, `econ.check` | Annual pipeline (`pipeline.Model`, sovereign mode) stepped each January | None (returns empty Result) | Runs model up to previous canon year; records `econ.check` comparing fiscal totals with canon budgets |
| `politics` | `politics.approval`, `politics.intention`, `politics.unrest`, `politics.proposals_seen` | Monthly political world step (`PoliticalWorld.step`); tracks opinion, movements, and proposals | Loads approval, intention, unrest, and CPI history from canon month | Loads `PoliticalWorld` state from canon run politics dir (refused mid-span) |
| `legislature` | `legislature.stats` | Monthly legislative step (`Legislature.step`); updates house opinion and processes agenda/calendar | None (returns empty Result) | Loads `Legislature` state from canon run legislature state JSON (refused mid-span) |

Elections are not run yet.
Narrative events (the canon scripts' `evs`) do not exist natively yet (they come with the K1 and K7 kits in P1).
Handover is only allowed at the end of an approved span.



