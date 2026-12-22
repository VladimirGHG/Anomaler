from abc import ABC, abstractmethod
from enum import Enum
import hashlib
import json
import os
import time
from typing import Any

import joblib
from river import drift

from ..model_logger import ModelLogger


class RiverDriftPolicy(Enum):
    RESET = "reset"
    ADAPT = "adapt"


class BatchBufferPolicy(Enum):
    CLEAR_ON_DRIFT = "clear_on_drift"
    KEEP_WINDOW = "keep_window"


class Strategy(ABC):
    model: Any

    def __init__(self, name: str, config: dict[str, Any] | None = None):
        self.name = name
        self.version = "1.0.0"
        self.config = dict(config or {})
        self.is_fitted = False
        self.drift_detector = drift.ADWIN()
        self.data_buffer: list[float] = []
        self.config_hash = self._generate_config_hash()
        self.last_save_time = time.time()
        self.parent_hash: str | None = None
        self.uid = f"{self.name}_v{self.version}_{self.config_hash[:8]}"
        self.logger = ModelLogger(self.uid)

    @abstractmethod
    def process_batch(self, mad, median, new_values: list[tuple[object, float]]) -> list[dict]:
        pass

    def save_model(self, path: str, metrics: dict | None = None, max_snapshots: int | None = 10) -> str:
        if max_snapshots is not None and max_snapshots < 1:
            raise ValueError("max_snapshots must be positive or None")

        os.makedirs(path, exist_ok=True)
        self.config_hash = self._generate_config_hash()
        timestamp = time.time()
        self.last_save_time = timestamp
        metadata = {
            "strategy": self.name,
            "version": self.version,
            "metrics": metrics or {},
            "parent_hash": self.parent_hash,
            "timestamp": timestamp,
            "config_hash": self.config_hash,
            "current_hash": self.config_hash,
        }
        filename = f"{self.version}_{self.config_hash[:8]}_{time.time_ns()}.pkl"
        full_save_path = os.path.join(path, filename)
        joblib.dump({"metadata": metadata, "model_state": self}, full_save_path)

        if max_snapshots is not None:
            snapshots = sorted(
                (os.path.join(path, name) for name in os.listdir(path) if name.endswith(".pkl")),
                key=os.path.getmtime,
                reverse=True,
            )
            for old_snapshot in snapshots[max_snapshots:]:
                os.remove(old_snapshot)

        self.logger.info(f"[DISK] Saved to {full_save_path}")
        return full_save_path

    @staticmethod
    def load_model(path: str) -> "Strategy":
        if not os.path.isfile(path):
            raise FileNotFoundError(f"Model file not found at {path}")

        bundle = joblib.load(path)
        if not isinstance(bundle, dict):
            raise ValueError(f"Invalid model bundle at {path}")

        metadata = bundle.get("metadata", {})
        model_obj = bundle.get("model_state")
        if not isinstance(model_obj, Strategy):
            raise ValueError(f"Model bundle at {path} does not contain a strategy")

        model_obj.parent_hash = metadata.get("parent_hash")
        model_obj.logger.info(
            f"Loaded model v{metadata.get('version', 'unknown')} "
            f"(saved {metadata.get('timestamp', 'unknown')})"
        )
        saved_hash = metadata.get("config_hash", metadata.get("current_hash"))
        if saved_hash and model_obj._generate_config_hash() != saved_hash:
            model_obj.logger.warning("Config hash mismatch; model configuration may have changed")

        return model_obj

    def _generate_config_hash(self) -> str:
        config = getattr(self, "config", None)
        if config is None:
            return getattr(self, "config_hash", "")
        encoded = json.dumps(config, sort_keys=True, separators=(",", ":"), default=self._serialize_config_value)
        return hashlib.sha256(encoded.encode("utf-8")).hexdigest()

    @staticmethod
    def _serialize_config_value(value: Any) -> str:
        if isinstance(value, Enum):
            return value.value
        raise TypeError(f"Unsupported model configuration value: {type(value).__name__}")
