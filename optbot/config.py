"""Every number the design fixes, in one place. Change a rule here and bump RULES_VERSION."""
from datetime import time, timedelta
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
RULES_VERSION = "v1"

# Morning opening-range breakout
RANGE_MINUTES = 5
MORNING_ENTRY_CUTOFF = time(10, 30)
MORNING_EXIT = time(11, 30)
TARGET_MULTIPLE = 2.0

# Late-day follow-through
LATE_SIGNAL_TIME = time(10, 0)
LATE_THRESHOLD = 0.0025
LATE_STOP = 0.0025
LATE_ENTRY_BEFORE_CLOSE = timedelta(minutes=30)
LATE_EXIT_BEFORE_CLOSE = timedelta(minutes=5)

# Contract choice and risk (dollars per contract)
MIN_STOP_PCT = 0.0015
DELTA_MIN = 0.30
DELTA_MAX = 0.55
MAX_SPREAD_PCT = 0.08
R_TARGET = 50.0
R_LOW = 35.0
R_HIGH = 75.0
R_MAX = 90.0
DAILY_CAP = 100.0
FEE_RESERVE = 2.0

# Robinhood-held backstop stop
BACKSTOP_R = 2.0
BACKSTOP_EARLIEST = time(9, 45)
