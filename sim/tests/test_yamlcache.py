import os
import time

from kerala_sim import yamlcache
from kerala_sim.world import drivers


def test_cached_load_is_a_copy_and_reloads_on_change(tmp_path):
    p = tmp_path / "x.yaml"
    p.write_text("a: {b: 1}\n", encoding="utf-8")
    first = yamlcache.load(p)
    first["a"]["b"] = 99                      # a caller's change must not reach the cache
    assert yamlcache.load(p) == {"a": {"b": 1}}
    p.write_text("a: {b: 2, c: 3}\n", encoding="utf-8")
    st = os.stat(p)
    os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000))   # a later mtime even on a coarse clock
    assert yamlcache.load(p) == {"a": {"b": 2, "c": 3}}


def test_driver_points_cached_copy():
    a = drivers.points("rubber_rss1", "Straits cents per lb", "Singapore")
    a.clear()
    b = drivers.points("rubber_rss1", "Straits cents per lb", "Singapore")
    assert b and b == drivers._points(drivers.table(), "rubber_rss1", "Straits cents per lb", "Singapore")
