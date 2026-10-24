"""Project paths."""
from pathlib import Path

SIM = Path(__file__).resolve().parents[1]
ROOT = SIM.parent
DATA = SIM / "data"
RAW = DATA / "raw"
MANUAL = DATA / "manual"
PROCESSED = DATA / "processed"
RUNS = SIM / "runs"
SHOCKS = SIM / "shocks"
BACKTESTS = SIM / "backtests"
STATE = ROOT / "state"
CALENDAR = SIM / "calendar"
REGISTRIES = STATE / "registries"
