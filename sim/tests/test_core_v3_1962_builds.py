"""1962 politics-and-tools builds (V3-320 on): P6 the tools and skills' v3 branches; P1-P5 added below as each is built."""
import subprocess
import sys
from pathlib import Path

from kerala_sim.core_v3 import year

ROOT = Path(__file__).resolve().parents[2]


def test_p6_year_puts_the_rust_module_on_the_path():
    pm = ROOT / "rust" / "kerala_econ" / "target" / "pymodule"
    assert year._PYMODULE == pm
    if pm.is_dir():
        assert str(pm) in sys.path


def test_p6_year_status_reads_v3_run_names():
    out = subprocess.run([sys.executable, str(ROOT / "tools" / "year_status.py"), "1962"], capture_output=True, text=True, encoding="utf-8").stdout
    assert "v3-1962-01_1962-12-steer-s1962" in out
    assert "world-1962-01" not in out
    out61 = subprocess.run([sys.executable, str(ROOT / "tools" / "year_status.py"), "1961"], capture_output=True, text=True, encoding="utf-8").stdout
    assert "world-1961-01_1961-12-steer-s1961" in out61


def test_p6_year_annual_steer_run_names_switch_at_1962():
    sys.path.insert(0, str(ROOT / "tools"))
    import year_annual
    assert year_annual.steer_run(1962).startswith("v3-1962")
    assert year_annual.steer_run(1961).startswith("world-1961")
