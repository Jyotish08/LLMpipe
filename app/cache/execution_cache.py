from threading import Lock
from typing import Any, Dict, Optional


class ExecutionCache:

    def __init__(self) -> None:
        self._store: Dict[str, Any] = {}
        self._lock = Lock()

    def get(self, key: str) -> Optional[Any]:

        with self._lock:
            return self._store.get(key)

    def set(self, key: str, value: Any) -> None:

        with self._lock:
            self._store[key] = value

    def clear(self) -> None:

        with self._lock:
            self._store.clear()


_execution_cache = ExecutionCache()


def get_cached_response(key: str) -> Optional[Any]:

    return _execution_cache.get(key)


def set_cached_response(key: str, value: Any) -> None:

    _execution_cache.set(key, value)