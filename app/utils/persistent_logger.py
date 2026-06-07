# ==========================================
# FILE: app/utils/persistent_logger.py
# ==========================================

import json
import os
from datetime import datetime

LOG_FILE = "logs/pipeline_runs.json"

def save_pipeline_run(state):

    os.makedirs("logs", exist_ok=True)

    existing_logs = []

    if os.path.exists(LOG_FILE):

        with open(LOG_FILE, "r") as f:

            try:
                existing_logs = json.load(f)

            except:
                existing_logs = []

    run_data = {
        "timestamp": datetime.now().isoformat(),
        "task_type": state.get("task_type"),
        "model_used": state.get("model_used"),
        "latency": state.get("latency"),
        "retry_count": state.get("retry_count"),
        "fallback_used": state.get("fallback_used"),
        "verified": state.get("is_verified"),
        "errors": state.get("errors"),
        "confidence": (
            state.get("evaluation", {})
            .get("confidence")
        )
    }

    existing_logs.append(run_data)

    with open(LOG_FILE, "w") as f:

        json.dump(
            existing_logs,
            f,
            indent=2
        )

    print("\n[PERSISTENT LOGGER] Run saved")