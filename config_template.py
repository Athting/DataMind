"""
Configuration Template
Copy this file to config.py and add your API credentials
"""

# ============================================================================
# ELSEVIER API CREDENTIALS
# ============================================================================

# Your Elsevier API Key (Required)
# Get it from: https://dev.elsevier.com/
ELSEVIER_API_KEY = "118b0569c82a541b33e7b0008fddaf4a"

# Institutional Token (Optional)
INSTITUTIONAL_TOKEN = None


# ============================================================================
# COLLECTION PARAMETERS
# ============================================================================

# Maximum number of results to collect (None = all)
MAX_RESULTS = 10000

# Delay between API calls (seconds)
API_DELAY = 1.0


# ============================================================================
# SEARCH CONFIGURATION
# ============================================================================

# Additional custom keywords (optional)
CUSTOM_KEYWORDS = []

# Date range filter (optional)
DATE_RANGE_START = 2000
DATE_RANGE_END = 2025


# ============================================================================
# OUTPUT CONFIGURATION
# ============================================================================

OUTPUT_DIRECTORY = "collected_dois"
OUTPUT_FILENAME_PREFIX = "dois_thermoelectric"


# ============================================================================
# ADVANCED SETTINGS
# ============================================================================

ENABLE_SCOPUS = True
ENABLE_SCIENCEDIRECT = True
CHECKPOINT_FREQUENCY = 1000
REQUEST_TIMEOUT = 30
MAX_RETRIES = 3
RETRY_DELAY = 5
