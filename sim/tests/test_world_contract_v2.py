from __future__ import annotations

import pytest

from kerala_sim.world import (
    BaseEngine,
    Modes,
    OrderError,
    Result,
    Tick,
    World,
    order,
    registry,
    runner,
)
from kerala_sim.world.errors import EventError, PostError
from kerala_sim.world.events import make_event


def test_phase_order():
    """Toy engines in mixed YAML order come out grouped by phase."""
    class EngSocial(BaseEngine):
        key = "eng_social"
        phase = "social"

    class EngExo(BaseEngine):
        key = "eng_exo"
        phase = "exo"

    class EngDecide(BaseEngine):
        key = "eng_decide"
        phase = "decide"

    class EngMarket(BaseEngine):
        key = "eng_market"
        phase = "market"

    class EngPublic(BaseEngine):
        key = "eng_public"
        phase = "public"

    scrambled = [EngSocial(), EngMarket(), EngExo(), EngPublic(), EngDecide()]
    ordered = order.sort(scrambled)
    keys = [e.key for e in ordered]
    assert keys == ["eng_exo", "eng_decide", "eng_market", "eng_public", "eng_social"]


def test_backward_read_refused():
    """An unlagged read of a later phase raises OrderError; with ~ it is fine."""
    class EngDecide(BaseEngine):
        key = "eng_decide"
        phase = "decide"
        reads = ("eng_phys.val",)
        writes = ("eng_decide.out",)

    class EngPhys(BaseEngine):
        key = "eng_phys"
        phase = "physical"
        writes = ("eng_phys.val",)

    with pytest.raises(OrderError) as exc_info:
        order.sort([EngDecide(), EngPhys()])
    assert "~" in str(exc_info.value)

    # With lagged read "~", it is allowed
    class EngDecideLagged(BaseEngine):
        key = "eng_decide"
        phase = "decide"
        reads = ("~eng_phys.val",)
        writes = ("eng_decide.out",)

    sorted_eng = order.sort([EngDecideLagged(), EngPhys()])
    assert [e.key for e in sorted_eng] == ["eng_decide", "eng_phys"]


def test_event_same_month_later_phase():
    """Emitted in physical, handled by a social engine in the same month."""
    class PhysEmitter(BaseEngine):
        key = "phys_em"
        phase = "physical"
        writes = ("phys_em.x",)

        def step(self, world, tick, due, rng):
            ev = make_event("flood", self.key, tick, day=10, size={"damage_lakh": 5.0, "deaths": 1})
            return Result(events=[ev])

    class SocialHandler(BaseEngine):
        key = "soc_h"
        phase = "social"
        handles = ("flood",)
        writes = ("soc_h.handled",)

        def handle(self, world, tick, event, rng):
            return Result(indicators={"soc_handled_id": event["id"]})

        def step(self, world, tick, due, rng):
            return Result()

    p = PhysEmitter()
    s = SocialHandler()
    w = World(seed=1, engines=[p, s], modes=Modes([], default="native"))
    w.owner = registry.check_ownership([p, s])
    w.engines = order.sort([p, s])

    tick = Tick(1950, 1)
    rec = runner.step_month(w, tick)
    assert len(rec["handled"]) == 1
    assert rec["handled"][0]["engine"] == "soc_h"
    assert rec["handled"][0]["event"] == "ev-1950-01-phys_em-0001"
    assert rec["indicators"]["soc_handled_id"] == "ev-1950-01-phys_em-0001"
    assert len(w.queue) == 0


def test_event_next_month_earlier_phase(tmp_path):
    """Emitted in social, handled by a decide engine next month; queue saved/loaded."""
    class SocialEmitter(BaseEngine):
        key = "soc_em"
        phase = "social"
        writes = ("soc_em.x",)

        def step(self, world, tick, due, rng):
            if tick.month == 1:
                ev = make_event("strike", self.key, tick, day=3, size={"persons": 500, "days": 5})
                return Result(events=[ev])
            return Result()

    class DecideHandler(BaseEngine):
        key = "dec_h"
        phase = "decide"
        handles = ("strike",)
        writes = ("dec_h.handled",)

        def handle(self, world, tick, event, rng):
            return Result(indicators={"dec_handled_id": event["id"]})

        def step(self, world, tick, due, rng):
            return Result()

    d = DecideHandler()
    s = SocialEmitter()
    engines = order.sort([d, s])
    modes = Modes([], default="native")
    w = World(seed=1, engines=engines, modes=modes)
    w.owner = registry.check_ownership(engines)

    # Month 1: social emits event. Decide is earlier phase, so not handled same month.
    t1 = Tick(1950, 1)
    rec1 = runner.step_month(w, t1)
    assert len(rec1["handled"]) == 0
    assert len(w.queue) == 1
    ev_id = w.queue[0]["id"]

    # Save and reload world
    save_dir = tmp_path / "world"
    w.save(save_dir)
    w_loaded = World.load(save_dir, engines=engines, modes=modes)
    assert len(w_loaded.queue) == 1
    assert w_loaded.queue[0]["id"] == ev_id

    # Month 2: decide handles the queued event
    t2 = Tick(1950, 2)
    rec2 = runner.step_month(w_loaded, t2)
    assert len(rec2["handled"]) == 1
    assert rec2["handled"][0]["engine"] == "dec_h"
    assert rec2["handled"][0]["event"] == ev_id
    assert rec2["indicators"]["dec_handled_id"] == ev_id
    assert len(w_loaded.queue) == 0


def test_handler_stream_separate():
    """Adding a handler leaves the emitting and handling engines' step draws equal."""
    class Emitter(BaseEngine):
        key = "em"
        phase = "physical"
        writes = ("em.x",)

        def step(self, world, tick, due, rng):
            ev = make_event("flood", self.key, tick, size={"damage_lakh": 1.0, "deaths": 0})
            u = float(rng.random())
            return Result(events=[ev], draws=[{"kind": "em_step", "u": u}])

    class ReceiverWithoutHandler(BaseEngine):
        key = "rec"
        phase = "social"
        writes = ("rec.y",)

        def step(self, world, tick, due, rng):
            u = float(rng.random())
            return Result(draws=[{"kind": "rec_step", "u": u}])

    class ReceiverWithHandler(BaseEngine):
        key = "rec"
        phase = "social"
        handles = ("flood",)
        writes = ("rec.y",)

        def handle(self, world, tick, event, rng):
            u_h = float(rng.random())
            return Result(draws=[{"kind": "rec_handle", "u": u_h}])

        def step(self, world, tick, due, rng):
            u = float(rng.random())
            return Result(draws=[{"kind": "rec_step", "u": u}])

    # Run without handler
    e1 = Emitter()
    r1 = ReceiverWithoutHandler()
    w1 = World(seed=42, engines=order.sort([e1, r1]), modes=Modes([], default="native"))
    rec1 = runner.step_month(w1, Tick(1950, 1))

    # Run with handler
    e2 = Emitter()
    r2 = ReceiverWithHandler()
    w2 = World(seed=42, engines=order.sort([e2, r2]), modes=Modes([], default="native"))
    rec2 = runner.step_month(w2, Tick(1950, 1))

    # Emitter step draws equal
    draw_em1 = [d for d in rec1["draws"] if d["kind"] == "em_step"]
    draw_em2 = [d for d in rec2["draws"] if d["kind"] == "em_step"]
    assert draw_em1 == draw_em2

    # Receiver step draws equal
    draw_rec1 = [d for d in rec1["draws"] if d["kind"] == "rec_step"]
    draw_rec2 = [d for d in rec2["draws"] if d["kind"] == "rec_step"]
    assert draw_rec1 == draw_rec2


def test_posts_checked():
    """A post of an undeclared kind raises PostError; a declared one is recorded."""
    class EngPost(BaseEngine):
        key = "eng_post"
        phase = "public"
        posts = ("tax:", "subsidy:farm")
        writes = ("eng_post.x",)

        def __init__(self, bad_post=False, missing_field=False):
            self.bad_post = bad_post
            self.missing_field = missing_field

        def step(self, world, tick, due, rng):
            # T-0048 item 7: institutions must be real ones (hh, gov); the post checks reject any other name
            if self.bad_post:
                p = {"kind": "unauthorized", "frm": "hh", "to": "gov", "amount_lakh": 10.0}
            elif self.missing_field:
                p = {"kind": "tax:sales", "frm": "hh", "to": "gov"}
            else:
                p = {"kind": "tax:sales", "frm": "hh", "to": "gov", "amount_lakh": 25.0}
            return Result(posts=[p])

    # Good post
    eng_good = EngPost()
    w_good = World(seed=1, engines=[eng_good], modes=Modes([], default="native"))
    rec_good = runner.step_month(w_good, Tick(1950, 1))
    assert len(rec_good["posts"]) == 1
    assert rec_good["posts"][0] == {"kind": "tax:sales", "frm": "hh", "to": "gov", "amount_lakh": 25.0, "engine": "eng_post"}

    # Undeclared kind raises PostError
    eng_bad = EngPost(bad_post=True)
    w_bad = World(seed=1, engines=[eng_bad], modes=Modes([], default="native"))
    with pytest.raises(PostError):
        runner.step_month(w_bad, Tick(1950, 1))

    # Missing field raises PostError
    eng_missing = EngPost(missing_field=True)
    w_missing = World(seed=1, engines=[eng_missing], modes=Modes([], default="native"))
    with pytest.raises(PostError):
        runner.step_month(w_missing, Tick(1950, 1))


def test_fixed_point_converges():
    """Two iterate engines solving x = 0.5 y + 1, y = 0.5 x + 1 reach 2.0."""
    class EngX(BaseEngine):
        key = "eng_x"
        phase = "market"
        iterate = True
        writes = ("eng_x.val",)
        reads = ("eng_y.val",)

        def init(self, world, tick):
            world.put("eng_x.val", 0.0, self.key)

        def solve(self, world, tick, it: int) -> float:
            y = world.get("eng_y.val", self.key)
            new_x = 0.5 * y + 1.0
            old_x = world.get("eng_x.val", self.key)
            world.put("eng_x.val", new_x, self.key)
            return abs(new_x - old_x)

    class EngY(BaseEngine):
        key = "eng_y"
        phase = "market"
        iterate = True
        writes = ("eng_y.val",)
        reads = ("eng_x.val",)

        def init(self, world, tick):
            world.put("eng_y.val", 0.0, self.key)

        def solve(self, world, tick, it: int) -> float:
            x = world.get("eng_x.val", self.key)
            new_y = 0.5 * x + 1.0
            old_y = world.get("eng_y.val", self.key)
            world.put("eng_y.val", new_y, self.key)
            return abs(new_y - old_y)

    x = EngX()
    y = EngY()
    w = World(seed=1, engines=[x, y], modes=Modes([], default="native"))
    w.owner = registry.check_ownership([x, y])
    rec = runner.step_month(w, Tick(1950, 1))

    final_x = w.get("eng_x.val", "eng_x")
    final_y = w.get("eng_y.val", "eng_y")
    assert abs(final_x - 2.0) < 1e-6
    assert abs(final_y - 2.0) < 1e-6
    assert not any(d.get("kind") == "nonconvergence" for d in rec["draws"])


def test_nonconvergence_logged():
    """A solve that always returns 1.0 logs one nonconvergence draw."""
    class NonConvEng(BaseEngine):
        key = "non_conv"
        phase = "market"
        iterate = True
        writes = ("non_conv.val",)

        def solve(self, world, tick, it: int) -> float:
            return 1.0

    eng = NonConvEng()
    w = World(seed=1, engines=[eng], modes=Modes([], default="native"))
    rec = runner.step_month(w, Tick(1950, 1))

    nonconv_draws = [d for d in rec["draws"] if d.get("kind") == "nonconvergence"]
    assert len(nonconv_draws) == 1
    assert nonconv_draws[0] == {
        "kind": "nonconvergence",
        "phase": "market",
        "sweeps": 12,
        "max_change": 1.0,
    }


def test_make_event_validates():
    """Unknown kind, missing size key -> EventError."""
    tick = Tick(1950, 1)

    with pytest.raises(EventError):
        make_event("flying_saucer", "src", tick)

    with pytest.raises(EventError):
        make_event("strike", "src", tick, size={"persons": 100})

    ev = make_event("strike", "labour", tick, day=15, size={"persons": 100, "days": 3}, notes="peaceful")
    assert ev["id"] == "ev-1950-01-labour-0001"
    assert ev["kind"] == "strike"
    assert ev["source"] == "labour"
    assert ev["date"] == {"y": 1950, "m": 1, "day": 15}
    assert ev["section"] == "economy"
    assert ev["importance"] == "medium"
    assert ev["size"] == {"persons": 100, "days": 3}
    assert ev["notes"] == "peaceful"


def test_old_engines_unchanged():
    """An engine with no new attributes runs as before (record equal)."""
    class OldEngine(BaseEngine):
        key = "old_eng"
        writes = ("old_eng.val",)

        def step(self, world, tick, due, rng):
            return Result(indicators={"old_val": 42}, assumptions=["A-OLD"])

    eng = OldEngine()
    w = World(seed=1, engines=[eng], modes=Modes([], default="native"))
    rec = runner.step_month(w, Tick(1950, 1))
    assert rec["indicators"]["old_val"] == 42
    assert rec["by_engine"]["old_eng"]["stepped"] is True
    assert rec["by_engine"]["old_eng"]["assumptions"] == ["A-OLD"]
    assert rec["posts"] == []
    assert rec["handled"] == []
