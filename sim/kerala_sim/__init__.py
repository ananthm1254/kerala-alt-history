"""Kerala alternate-history simulation framework.

Engines live in ``kerala_sim.engines``; each is a small, documented model anchored in real data
(``sim/data``) and backtested (``sim/backtests``). Runs are reproducible: every run has an id,
a seed, saved inputs/outputs under ``sim/runs/<run_id>/`` and a line in ``sim/runs/LOG.md``.
See ``sim/ENGINES.md`` for the registry.
"""

__version__ = "0.1.0"
