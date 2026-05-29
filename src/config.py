"""Configuration loader for medinsure-nl-query-gateway."""
import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml


class Config:
    """Application configuration loaded from .env and config.yaml."""

    def __init__(self):
        self._config: Dict[str, Any] = {}
        self.nl_confidence_threshold: float = 0.85
        self.audit_log_dir: str = "logs/"
        self.anomaly_zscore_threshold: float = 3.0
        self.anomaly_drift_threshold: float = 0.1
        self.anomaly_min_sample_size: int = 30
        self.schema_field_aliases: Dict[str, list] = {}
        self.data_source_mapping: Dict[str, str] = {}

    def load(self, config_path: str = "config.yaml") -> None:
        """Load configuration from YAML file and environment variables."""
        # Load YAML config
        config_file = Path(config_path)
        if config_file.exists():
            with open(config_file, "r", encoding="utf-8") as f:
                self._config = yaml.safe_load(f) or {}

        # Override with environment variables if present
        self._load_env_overrides()

        # Populate convenience attributes
        self._populate_attrs()

    def _load_env_overrides(self) -> None:
        """Override config values with environment variables."""
        if os.getenv("NL_CONFIDENCE_THRESHOLD"):
            self._ensure_path("nl", "confidence_threshold")
            self._config["nl"]["confidence_threshold"] = float(
                os.getenv("NL_CONFIDENCE_THRESHOLD")
            )
        if os.getenv("AUDIT_LOG_DIR"):
            self._ensure_path("audit", "log_dir")
            self._config["audit"]["log_dir"] = os.getenv("AUDIT_LOG_DIR")
        if os.getenv("ANOMALY_ZSCORE_THRESHOLD"):
            self._ensure_path("anomaly", "zscore_threshold")
            self._config["anomaly"]["zscore_threshold"] = float(
                os.getenv("ANOMALY_ZSCORE_THRESHOLD")
            )
        if os.getenv("DATABASE_URL"):
            self._config["database_url"] = os.getenv("DATABASE_URL")

    def _ensure_path(self, *keys) -> None:
        """Ensure nested path exists in config."""
        current = self._config
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]

    def _populate_attrs(self) -> None:
        """Populate convenience attributes from config dict."""
        # NL settings
        nl = self._config.get("nl", {})
        self.nl_confidence_threshold = nl.get("confidence_threshold", 0.85)

        # Audit settings
        audit = self._config.get("audit", {})
        self.audit_log_dir = audit.get("log_dir", "logs/")

        # Anomaly detection settings
        anomaly = self._config.get("anomaly", {})
        self.anomaly_zscore_threshold = anomaly.get("zscore_threshold", 3.0)
        self.anomaly_drift_threshold = anomaly.get("drift_threshold", 0.1)
        self.anomaly_min_sample_size = anomaly.get("min_sample_size", 30)

        # Schema field aliases
        schema = self._config.get("schema", {})
        self.schema_field_aliases = schema.get("field_aliases", {})

        # Data source mapping
        data = self._config.get("data", {})
        self.data_source_mapping = data.get("source_mapping", {})

    def get(self, *keys, default=None) -> Any:
        """Get nested config value by path."""
        current = self._config
        for key in keys:
            if isinstance(current, dict):
                current = current.get(key)
                if current is None:
                    return default
            else:
                return default
        return current if current is not None else default


# Global config instance
_config: Optional[Config] = None


def load_config(config_path: str = "config.yaml") -> Config:
    """Load and return global config instance."""
    global _config
    _config = Config()
    _config.load(config_path)
    return _config


def get_config() -> Config:
    """Get global config instance, loading if necessary."""
    global _config
    if _config is None:
        _config = load_config()
    return _config