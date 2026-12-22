import math

from river import anomaly

from .base import RiverDriftPolicy, Strategy


class RiverStrategy(Strategy):
    """Streaming anomaly detection with River's HalfSpaceTrees."""

    def __init__(
        self,
        window_size: int = 250,
        drift_policy: RiverDriftPolicy = RiverDriftPolicy.RESET,
        anomaly_threshold: float = 0.7,
        n_trees: int = 25,
        limits: dict[str, tuple[float, float]] | None = None,
    ):
        if isinstance(window_size, bool) or not isinstance(window_size, int) or window_size < 1:
            raise ValueError("window_size must be positive")
        if isinstance(n_trees, bool) or not isinstance(n_trees, int) or n_trees < 1:
            raise ValueError("n_trees must be positive")
        if not math.isfinite(anomaly_threshold) or not 0 <= anomaly_threshold <= 1:
            raise ValueError("anomaly_threshold must be between 0 and 1")

        drift_policy = RiverDriftPolicy(drift_policy)
        if limits is None:
            limits = {"v": (-100.0, 100.0)}
        if "v" not in limits:
            raise ValueError("limits must contain the 'v' feature")
        for feature, bounds in limits.items():
            if len(bounds) != 2 or not all(math.isfinite(bound) for bound in bounds) or bounds[0] >= bounds[1]:
                raise ValueError(f"limits for {feature!r} must contain two increasing finite values")

        self.window_size = window_size
        self.drift_policy = drift_policy
        self.anomaly_threshold = anomaly_threshold
        self.n_trees = n_trees
        self.limits = {feature: tuple(bounds) for feature, bounds in limits.items()}
        self._warmup_count = 0

        super().__init__(
            "RiverHalfSpaceTrees",
            {
                "window_size": window_size,
                "drift_policy": drift_policy.value,
                "anomaly_threshold": anomaly_threshold,
                "n_trees": n_trees,
                "limits": self.limits,
            },
        )
        self._init_model()

    def _init_model(self):
        self.model = anomaly.HalfSpaceTrees(
            window_size=self.window_size,
            n_trees=self.n_trees,
            limits=self.limits,
        )

    def process_batch(self, mad, median, new_values: list[tuple[object, float]]) -> list[dict]:
        results = []
        for timestamp, value in new_values:
            feature_dict = {"v": value}
            self.drift_detector.update(value)

            if self.drift_detector.drift_detected and self.drift_policy == RiverDriftPolicy.RESET:
                self.logger.info(f"Concept drift detected at value: {value}. Resetting model.")
                self._init_model()
                self._warmup_count = 0
                self.is_fitted = False

            if not self.is_fitted:
                self.model.learn_one(feature_dict)
                self._warmup_count += 1
                self.is_fitted = self._warmup_count >= self.window_size
                results.append(
                    {"timestamp": timestamp, "val": value, "is_anomaly": False, "score": -1, "status": "WARMUP"}
                )
                continue

            score = self.model.score_one(feature_dict)
            self.model.learn_one(feature_dict)
            results.append(
                {
                    "timestamp": timestamp,
                    "val": value,
                    "is_anomaly": score > self.anomaly_threshold,
                    "score": score,
                    "status": "READY",
                }
            )

        return results

    def __str__(self) -> str:
        return self.name
