"""Project paths."""
import os
from pathlib import Path

SIM = Path(__file__).resolve().parents[1]
ROOT = SIM.parent
# D17: the world record's raw downloads and large tables (country_year, trade_year), outside OneDrive; see sim/data/SOURCES.md
_WORLD_EXT = Path(r"C:/Users/anant/kerala-data/world-record")
WORLD_DATA = Path(os.environ.get("KSIM_WORLD_DATA") or (_WORLD_EXT if _WORLD_EXT.is_dir() else SIM / "data"))
DATA = SIM / "data"
RAW = DATA / "raw"
MANUAL = DATA / "manual"
PROCESSED = DATA / "processed"
RUNS = Path(os.environ["KSIM_RUNS"]) if os.environ.get("KSIM_RUNS") else SIM / "runs"   # T-0104: a scratch runs root for checks
SHOCKS = SIM / "shocks"
BACKTESTS = SIM / "backtests"
STATE = ROOT / "state"
CALENDAR = SIM / "calendar"
REGISTRIES = STATE / "registries"
