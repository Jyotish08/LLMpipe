# ==========================================
# FILE: app/config/settings.py
# ==========================================

import os
from typing import List

# ==========================================
# PROVIDERS
# ==========================================

OPENROUTER_API_KEY = os.getenv(
    "OPENROUTER_API_KEY",
    ""
)

OPENROUTER_BASE_URL = os.getenv(
    "OPENROUTER_BASE_URL",
    "https://openrouter.ai/api/v1"
)

# ==========================================
# MODELS
# ==========================================

FAST_MODEL = os.getenv(
    "FAST_MODEL",
    "openai/gpt-oss-20b:free"
)

STRONG_MODEL = os.getenv(
    "STRONG_MODEL",
    "openai/gpt-oss-120b:free"
)

FAST_MODEL_COST = float(
    os.getenv(
        "FAST_MODEL_COST",
        "0.5"
    )
)

STRONG_MODEL_COST = float(
    os.getenv(
        "STRONG_MODEL_COST",
        "2.0"
    )
)

DEFAULT_MODEL_COST = float(
    os.getenv(
        "DEFAULT_MODEL_COST",
        "1.0"
    )
)

MODEL_COST_WEIGHT = float(
    os.getenv(
        "MODEL_COST_WEIGHT",
        "0.2"
    )
)

DEFAULT_MODEL_CHAIN: List[str] = [
    FAST_MODEL,
    STRONG_MODEL
]

ANALYSIS_MODEL_CHAIN: List[str] = [
    FAST_MODEL,
    "deepseek/deepseek-chat",
    "meta-llama/llama-3.3-70b-instruct"
]

EVALUATOR_MODEL_CHAIN: List[str] = [
    STRONG_MODEL,
    "meta-llama/llama-3.1-405b-instruct",
    "mistralai/mistral-large"
]

# ==========================================
# ORCHESTRATION
# ==========================================

MAX_RETRIES = int(
    os.getenv(
        "MAX_RETRIES",
        "3"
    )
)

MAX_GRAPH_RETRIES = int(
    os.getenv(
        "MAX_GRAPH_RETRIES",
        "2"
    )
)

CONFIDENCE_THRESHOLD = float(
    os.getenv(
        "CONFIDENCE_THRESHOLD",
        "0.60"
    )
)

ESCALATION_PARSE_FAILURES = int(
    os.getenv(
        "ESCALATION_PARSE_FAILURES",
        "2"
    )
)

ESCALATION_RETRY_DEPTH = int(
    os.getenv(
        "ESCALATION_RETRY_DEPTH",
        "2"
    )
)

RELIABILITY_MIN_SUCCESS_RATE = float(
    os.getenv(
        "RELIABILITY_MIN_SUCCESS_RATE",
        "0.40"
    )
)

MODEL_SKIP_SUCCESS_RATE = float(
    os.getenv(
        "MODEL_SKIP_SUCCESS_RATE",
        "0.20"
    )
)

RELIABILITY_SKIP_SCORE = float(
    os.getenv(
        "RELIABILITY_SKIP_SCORE",
        "-0.5"
    )
)

MODEL_CALL_TIMEOUT_SECS = float(
    os.getenv(
        "MODEL_CALL_TIMEOUT_SECS",
        "30"
    )
)

MODEL_CALL_MAX_RETRIES = int(
    os.getenv(
        "MODEL_CALL_MAX_RETRIES",
        "2"
    )
)

RETRY_BACKOFF_BASE_SECS = float(
    os.getenv(
        "RETRY_BACKOFF_BASE_SECS",
        "0.8"
    )
)

RETRY_BACKOFF_MAX_SECS = float(
    os.getenv(
        "RETRY_BACKOFF_MAX_SECS",
        "6"
    )
)

RELIABILITY_WINDOW = int(
    os.getenv(
        "RELIABILITY_WINDOW",
        "20"
    )
)

TOOL_FAILURE_THRESHOLD = int(
    os.getenv(
        "TOOL_FAILURE_THRESHOLD",
        "2"
    )
)

TOKEN_ESTIMATE_CHARS_PER_TOKEN = int(
    os.getenv(
        "TOKEN_ESTIMATE_CHARS_PER_TOKEN",
        "4"
    )
)

# ==========================================
# CACHE
# ==========================================

ENABLE_CACHE = (
    os.getenv("ENABLE_CACHE", "true").lower()
    in {"1", "true", "yes"}
)

# ==========================================
# OBSERVABILITY
# ==========================================

ENABLE_STRUCTURED_LOGGING = (
    os.getenv(
        "ENABLE_STRUCTURED_LOGGING",
        "true"
    ).lower()
    in {"1", "true", "yes"}
)