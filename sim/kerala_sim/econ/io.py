"""Input-output links for econ_m (T-0062 item 1; A-IO-1, A-IO-2). Pure functions.

`sales[i][j]` (params/econ_io.yaml) is the share of supplier i's output sold as an input to user j. A user running below its plan lowers its suppliers' demand:
demand_i = 1 - sum_j sales[i][j] x (1 - u_j), with u_j the user's utilisation of the month before. At flat utilisation every demand is 1.0 (value is conserved: no intermediate
sale appears or vanishes); a shock in one sector passes one round a month to the sectors that supply it.
"""
from __future__ import annotations

import functools

import yaml

from .. import paths
from kerala_sim import yamlcache


@functools.lru_cache(maxsize=None)
def config() -> dict:
    return yamlcache.load((paths.SIM / "params" / "econ_io.yaml"))


def demand_factor(supplier: str, utilisation: dict, cfg: dict | None = None) -> float:
    """The demand multiplier of `supplier` from its users' utilisation (a dict sector -> utilisation, 1.0 where missing)."""
    row = (cfg or config())["sales"].get(supplier) or {}
    shortfall = sum(float(share) * (1.0 - min(1.0, max(0.0, float(utilisation.get(user, 1.0))))) for user, share in row.items())
    return max(0.0, 1.0 - shortfall)


def intermediate_sales(supplier: str, output: dict, cfg: dict | None = None) -> dict[str, float]:
    """Value of the supplier's sales to each user at the given outputs (output of the supplier x share): used to check the table is within the supplier's output."""
    row = (cfg or config())["sales"].get(supplier) or {}
    return {u: float(output[supplier]) * float(s) for u, s in row.items()}
