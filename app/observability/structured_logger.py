# ==========================================
# FILE: app/observability/structured_logger.py
# ==========================================

import json
from datetime import datetime, timezone
from typing import Any, Dict

from app.config.settings import (
    ENABLE_STRUCTURED_LOGGING
)


def structured_log(
    event_type: str,
    payload: Dict[str, Any],
    level: str = "info"
) -> None:

    if not ENABLE_STRUCTURED_LOGGING:
        return

    log_entry = {
        "timestamp": (
            datetime.now(timezone.utc).isoformat()
        ),
        "level": level,
        "event_type": event_type,
        "payload": payload
    }

    print(
        json.dumps(
            log_entry,
            separators=(",", ":")
        )
    )


def log_info(event_type: str, payload: Dict[str, Any]) -> None:

    structured_log(
        event_type,
        payload,
        level="info"
    )


def log_error(event_type: str, payload: Dict[str, Any]) -> None:

    structured_log(
        event_type,
        payload,
        level="error"
    )


def log_success(event_type: str, payload: Dict[str, Any]) -> None:

    structured_log(
        event_type,
        payload,
        level="success"
    )