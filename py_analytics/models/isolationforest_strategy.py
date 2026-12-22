import math
import time
from datetime import datetime

import numpy as np
from sklearn.ensemble import IsolationForest

from .base import BatchBufferPolicy, Strategy


class IsolationForestStrategy(Strategy):
    """Batch anomaly detection with an Isolation Forest and a warmup phase."""

    def __init__(
        self,
        contamination: float | str | None = None,
        buffer_limit: int = 200,
        max_buffer_size: int = 400,
        buffer_policy: BatchBufferPolicy = BatchBufferPolicy.CLEAR_ON_DRIFT,
        k: float = 3.0,
        min_retrain_interval_s: float = 30.0,
        calibration_fraction: float = 0.2,
        random_state: int = 42,
    ):
        if isinstance(buffer_limit, bool) or not isinstance(buffer_limit, int) or buffer_limit < 3:
            raise ValueError("buffer_limit must be at least 3")
        if isinstance(max_buffer_size, bool) or not isinstance(max_buffer_size, int) or max_buffer_size < buffer_limit:
            raise ValueError("max_buffer_size must be greater than or equal to buffer_limit")
        if not math.isfinite(k) or k < 0:
            raise ValueError("k must be non-negative")
        if not math.isfinite(min_retrain_interval_s) or min_retrain_interval_s < 0:
            raise ValueError("min_retrain_interval_s must be non-negative")
        if not math.isfinite(calibration_fraction) or not 0 < calibration_fraction < 1:
            raise ValueError("calibration_fraction must be between 0 and 1")
        if contamination is not None and contamination != "auto":
            if isinstance(contamination, bool) or not isinstance(contamination, (int, float)):
                raise ValueError("contamination must be None, 'auto', or a number in (0, 0.5]")
            if not 0 < contamination <= 0.5:
                raise ValueError("contamination must be in (0, 0.5]")

        buffer_policy = BatchBufferPolicy(buffer_policy)
        self.buffer_limit = buffer_limit
        self.max_buffer_size = max_buffer_size
        self.buffer_policy = buffer_policy
        self.k = k
        self.min_retrain_interval_s = min_retrain_interval_s
        self.calibration_fraction = calibration_fraction
        self.contamination = contamination
        self.random_state = random_state
        self.retrain_needed = False
        self.score_threshold: float | None = None
        self._last_retrain_time = 0.0

        super().__init__(
            "SKlearnIsolatedForest",
            {
                "contamination": contamination,
                "buffer_limit": buffer_limit,
                "max_buffer_size": max_buffer_size,
                "buffer_policy": buffer_policy.value,
                "k": k,
                "min_retrain_interval_s": min_retrain_interval_s,
                "calibration_fraction": calibration_fraction,
                "random_state": random_state,
            },
        )
        self.model = self._create_model()

    def _create_model(self, training_size: int | None = None) -> IsolationForest:
        return IsolationForest(
            contamination=self.contamination if self.contamination is not None else "auto",
            random_state=self.random_state,
            max_samples=min(256, training_size or self.buffer_limit),
        )

    def process_batch(self, mad, median, new_values: list[tuple[object, float]]) -> list[dict]:
        if not new_values:
            return []

        drift_index = None
        for index, (_, value) in enumerate(new_values):
            self.drift_detector.update(value)
            if self.drift_detector.drift_detected:
                drift_index = index
                self.logger.info(f"Concept drift detected at value: {value}.")
                break

        if drift_index is not None and self.buffer_policy == BatchBufferPolicy.CLEAR_ON_DRIFT:
            self.is_fitted = False
            self.score_threshold = None
            self.retrain_needed = True
            self.data_buffer = [value for _, value in new_values[drift_index:]]
        else:
            self.data_buffer.extend(value for _, value in new_values)
            if drift_index is not None:
                self.retrain_needed = True

        if len(self.data_buffer) > self.max_buffer_size:
            self.data_buffer = self.data_buffer[-self.max_buffer_size:]

        should_train = len(self.data_buffer) >= self.buffer_limit and (not self.is_fitted or self.retrain_needed)
        trained = False
        if should_train:
            if time.time() - self._last_retrain_time >= self.min_retrain_interval_s:
                trained = self._train_model()
                if trained:
                    self._last_retrain_time = time.time()
                    self.retrain_needed = False
            else:
                self.logger.debug("Retraining deferred by cooldown")

        if not self.is_fitted or trained:
            return [
                {"timestamp": timestamp, "val": value, "is_anomaly": False, "anomaly_level": -1, "status": "WARMUP"}
                for timestamp, value in new_values
            ]

        return self._generate_results(mad, median, new_values)

    def _train_model(self) -> bool:
        values = np.asarray(self.data_buffer, dtype=float)
        values = values[np.isfinite(values)]
        if len(values) < self.buffer_limit:
            self.logger.warning("Insufficient finite data to train")
            return False

        calibration_count = min(
            len(values) - 2,
            max(1, math.ceil(len(values) * self.calibration_fraction)),
        )
        training_values = values[:-calibration_count].reshape(-1, 1)
        calibration_values = values[-calibration_count:].reshape(-1, 1)

        try:
            model = self._create_model(len(training_values))
            model.fit(training_values)
            if self.contamination is None:
                calibration_scores = model.score_samples(calibration_values)
                score_median = float(np.median(calibration_scores))
                score_mad = float(np.median(np.abs(calibration_scores - score_median)))
                threshold = score_median - self.k * 1.4826 * score_mad
            else:
                threshold = float(model.offset_)
        except Exception:
            self.logger.exception("Model training failed")
            return False

        self.model = model
        self.score_threshold = threshold
        self.is_fitted = True
        self.logger.info(
            f"Isolation Forest trained on {len(training_values)} points; "
            f"threshold={self.score_threshold:.6f}"
        )
        return True

    def _generate_results(self, mad, median, new_values: list[tuple[object, float]]) -> list[dict]:
        if not new_values:
            return []

        pred_start_time = time.time()
        values = np.asarray([value for _, value in new_values], dtype=float).reshape(-1, 1)
        scores = self.model.score_samples(values)
        per_point_time = (time.time() - pred_start_time) / len(new_values)
        results = []

        for index, ((timestamp, value), score) in enumerate(zip(new_values, scores)):
            try:
                if isinstance(timestamp, (int, float)):
                    sample_time = float(timestamp)
                elif isinstance(timestamp, datetime):
                    sample_time = timestamp.timestamp()
                else:
                    sample_time = datetime.fromisoformat(timestamp).timestamp()
            except (ValueError, TypeError):
                self.logger.warning(f"Malformed timestamp: {timestamp!r}; using current time")
                sample_time = pred_start_time

            results.append(
                {
                    "timestamp": timestamp,
                    "val": value,
                    "is_anomaly": float(score) < self.score_threshold,
                    "anomaly_score": float(score),
                    "anomaly_level": self.anomaly_level(mad, median, value),
                    "processed_in": (pred_start_time - sample_time) + index * per_point_time,
                    "status": "READY",
                }
            )

        return results

    @staticmethod
    def anomaly_level(mad: float, median: float, check_value: float) -> int:
        if mad <= 0:
            return 0

        deviation = abs(check_value - median)
        if deviation > 4 * mad:
            return 3
        if deviation > 3 * mad:
            return 2
        if deviation > 2 * mad:
            return 1
        return 0

    def __str__(self) -> str:
        return self.name
