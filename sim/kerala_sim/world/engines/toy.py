from __future__ import annotations

from ..contract import BaseEngine, Result


class ToyClock(BaseEngine):
    key = "toyclock"
    writes = ("toyclock.n",)

    def init(self, world, tick):
        world.put("toyclock.n", 0, self.key)

    def step(self, world, tick, due, rng):
        n = world.get("toyclock.n", self.key) + 1
        world.put("toyclock.n", n, self.key)
        return Result(indicators={"toy_n": n})


class ToyReader(BaseEngine):
    key = "toyreader"
    reads = ("toyclock.n",)
    writes = ("toyreader.double",)

    def step(self, world, tick, due, rng):
        v = 2 * world.get("toyclock.n", self.key)
        world.put("toyreader.double", v, self.key)
        return Result(indicators={"toy_double": v})


class ToyRandom(BaseEngine):
    key = "toyrandom"
    writes = ("toyrandom.u",)

    def step(self, world, tick, due, rng):
        u = float(rng.random())
        world.put("toyrandom.u", u, self.key)
        return Result(draws=[{"kind": "toy", "draw": u}], indicators={"toy_u": u})


class ToyLag(BaseEngine):
    key = "toylag"
    reads = ("~toyreader.double",)
    writes = ("toylag.prev",)

    def step(self, world, tick, due, rng):
        try:
            v = world.get("~toyreader.double", self.key)
        except KeyError:
            v = None
        world.put("toylag.prev", v, self.key)
        return Result(indicators={"toy_prev": v})


class ToyAnnual(BaseEngine):
    key = "toyannual"
    cadence = frozenset({"A"})
    writes = ("toyannual.years",)

    def init(self, world, tick):
        world.put("toyannual.years", [], self.key)

    def step(self, world, tick, due, rng):
        ys = world.get("toyannual.years", self.key) + [tick.year]
        world.put("toyannual.years", ys, self.key)
        return Result(events=[{
            "y": tick.year, "m": tick.month, "day": 1, "section": "economy",
            "marker": "(S)", "text": "toy annual", "importance": "low"
        }])


class ToyCanon(BaseEngine):
    key = "toycanon"
    writes = ("toycanon.v",)
    handovers = 0

    def step(self, world, tick, due, rng):
        world.put("toycanon.v", "native", self.key)
        return Result(indicators={"toy_canon": "native"})

    def load_canon(self, world, tick, canon):
        v = canon.month(tick.label)["v"]
        world.put("toycanon.v", v, self.key)
        return Result(indicators={"toy_canon": v})

    def handover(self, world, tick, canon):
        type(self).handovers += 1
