from pathlib import Path

from .base import Strategy
from .isolationforest_strategy import IsolationForestStrategy
from .river_strategy import RiverStrategy


def create_strategy(strategy_name: str | None, models_path: str | Path) -> Strategy | None:
    if strategy_name is None or strategy_name == "None":
        return None
    if strategy_name == "RiverHalfSpaceTrees":
        return RiverStrategy()
    if strategy_name == "SKlearnIsolatedForest":
        return IsolationForestStrategy()

    model_path = Path(strategy_name)
    if model_path.suffix.lower() == ".pkl":
        if not model_path.is_file():
            candidate = Path(models_path) / model_path
            if candidate.is_file():
                model_path = candidate
            else:
                matches = list(Path(models_path).rglob(model_path.name))
                if len(matches) == 1:
                    model_path = matches[0]
                elif not matches:
                    raise FileNotFoundError(f"Saved model not found: {strategy_name}")
                else:
                    raise ValueError(f"Saved model name is ambiguous: {model_path.name}")
        return Strategy.load_model(str(model_path))

    raise ValueError(f"Unsupported strategy: {strategy_name}")
