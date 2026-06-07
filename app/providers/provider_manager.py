# ==========================================
# FILE: app/providers/provider_manager.py
# ==========================================

from collections import deque
from typing import Deque, Dict, List, Optional, Tuple

from app.config.settings import (
    FAST_MODEL,
    STRONG_MODEL,
    FAST_MODEL_COST,
    STRONG_MODEL_COST,
    DEFAULT_MODEL_COST,
    DEFAULT_MODEL_CHAIN,
    ANALYSIS_MODEL_CHAIN,
    EVALUATOR_MODEL_CHAIN,
    RELIABILITY_WINDOW
)


class ProviderReliabilityRegistry:

    def __init__(self, window_size: int) -> None:

        self.window_size = window_size
        self._events: Dict[str, Deque[dict]] = {}

    def _get_queue(self, model_name: str) -> Deque[dict]:

        if model_name not in self._events:
            self._events[model_name] = deque(
                maxlen=self.window_size
            )
        return self._events[model_name]

    def record_event(
        self,
        model_name: str,
        success: bool,
        latency: float,
        confidence: Optional[float]
    ) -> None:

        queue = self._get_queue(model_name)
        queue.append({
            "success": success,
            "latency": latency,
            "confidence": confidence
        })

    def get_stats(
        self,
        model_name: str
    ) -> Tuple[float, float, float, int]:

        queue = self._events.get(model_name)
        if not queue:
            return 0.0, 0.0, 0.0, 0

        successes = [
            item for item in queue
            if item["success"]
        ]
        success_rate = (
            len(successes) / len(queue)
        )
        avg_latency = (
            sum(item["latency"] for item in queue)
            / len(queue)
        )

        confidences = [
            item["confidence"]
            for item in queue
            if item["confidence"] is not None
        ]
        avg_confidence = (
            sum(confidences) / len(confidences)
            if confidences else 0.0
        )

        return success_rate, avg_latency, avg_confidence, len(queue)

    def score(self, model_name: str) -> float:

        success_rate, avg_latency, avg_confidence, total = (
            self.get_stats(model_name)
        )
        if total == 0:
            return 0.0
        failure_rate = 1.0 - success_rate
        return (
            success_rate
            - (failure_rate * 1.5)
            - (avg_latency * 0.05)
            + (avg_confidence * 0.5)
        )

    def rank_models(self, models: List[str]) -> List[str]:

        scored = [
            (model, self.score(model))
            for model in models
        ]
        scored_sorted = sorted(
            scored,
            key=lambda item: item[1],
            reverse=True
        )
        return [model for model, _ in scored_sorted]


class ProviderManager:

    def __init__(self) -> None:

        self.providers: Dict[str, str] = {
            "fast": FAST_MODEL,
            "strong": STRONG_MODEL
        }

        self.model_chains: Dict[str, List[str]] = {
            "default": DEFAULT_MODEL_CHAIN,
            "analysis": ANALYSIS_MODEL_CHAIN,
            "evaluator": EVALUATOR_MODEL_CHAIN
        }

        self.reliability = ProviderReliabilityRegistry(
            RELIABILITY_WINDOW
        )

    def get_fast_model(self) -> str:

        return self.providers["fast"]

    def get_strong_model(self) -> str:

        return self.providers["strong"]

    def get_model(self, role: str) -> str:

        return self.providers.get(
            role,
            self.providers["fast"]
        )

    def get_model_chain(self, role: str = "default") -> List[str]:

        return list(
            self.model_chains.get(
                role,
                self.model_chains["default"]
            )
        )

    def get_provider_for_model(self, model_name: str) -> str:

        if "/" in model_name:
            return model_name.split("/", 1)[0]
        return "unknown"

    def get_model_cost(self, model_name: str) -> float:

        if model_name == FAST_MODEL:
            return FAST_MODEL_COST
        if model_name == STRONG_MODEL:
            return STRONG_MODEL_COST
        return DEFAULT_MODEL_COST

    def record_success(
        self,
        model_name: str,
        latency: float,
        confidence: Optional[float] = None
    ) -> None:

        self.reliability.record_event(
            model_name,
            True,
            latency,
            confidence
        )

    def record_failure(
        self,
        model_name: str,
        latency: float,
        confidence: Optional[float] = None
    ) -> None:

        self.reliability.record_event(
            model_name,
            False,
            latency,
            confidence
        )

    def rank_model_chain(self, models: List[str]) -> List[str]:

        return self.reliability.rank_models(models)

    def has_reliability_data(self, models: List[str]) -> bool:

        return any(
            model in self.reliability._events
            for model in models
        )

    def get_provider_health(self, provider_name: str) -> Dict[str, float]:

        related_models = [
            model for model in self.reliability._events.keys()
            if self.get_provider_for_model(model) == provider_name
        ]

        if not related_models:
            return {
                "success_rate": 0.0,
                "average_latency": 0.0,
                "average_confidence": 0.0,
                "sample_size": 0
            }

        stats = [
            self.reliability.get_stats(model)
            for model in related_models
        ]
        success_rate = sum(s[0] for s in stats) / len(stats)
        avg_latency = sum(s[1] for s in stats) / len(stats)
        avg_confidence = sum(s[2] for s in stats) / len(stats)
        sample_size = sum(s[3] for s in stats)

        return {
            "success_rate": success_rate,
            "average_latency": avg_latency,
            "average_confidence": avg_confidence,
            "sample_size": float(sample_size)
        }


provider_manager = ProviderManager()