import json
import os
from pathlib import Path

class ParamJSONMixin:
    """
    Mixin to load external JSON params for a Freqtrade strategy.
    Priority:
      1) env PARAMS_NAME (e.g., 'meanrev_default')
      2) class attribute PARAMS_NAME
      3) default to 'baseline'
    Loads from: user_data/params/{name}.json
    """

    PARAMS_NAME = "baseline"
    _loaded_params = None

    @classmethod
    def _params_path(cls, name: str) -> Path:
        # Freqtrade sets CWD to repo root; user_data lives at ./user_data
        base = Path(os.getenv("FT_USERDATA_DIR", "user_data"))
        return base / "params" / f"{name}.json"

    @classmethod
    def load_params(cls):
        if cls._loaded_params is not None:
            return cls._loaded_params
        name = os.getenv("PARAMS_NAME", getattr(cls, "PARAMS_NAME", "baseline"))
        p = cls._params_path(name)
        if not p.exists():
            raise FileNotFoundError(f"Params file not found: {p}")
        with p.open("r", encoding="utf-8") as f:
            cls._loaded_params = json.load(f)
        return cls._loaded_params

    @classmethod
    def param(cls, key, default=None):
        return cls.load_params().get(key, default)
