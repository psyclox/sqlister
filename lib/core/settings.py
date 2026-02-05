import os

# Version
VERSION = "1.0.0"

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, "data")
PAYLOADS_FILE = os.path.join(DATA_DIR, "payloads.json")

# Default values
DEFAULT_USER_AGENT = "sqlister/1.0.0"
DEFAULT_TIMEOUT = 30
DEFAULT_RETRIES = 3

# Colors
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
