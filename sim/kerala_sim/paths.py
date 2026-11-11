"""Project paths."""
import os
from pathlib import Path

SIM = Path(__file__).resolve().parents[1]
ROOT = SIM.parent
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
