"""Tests for configuration module."""
import os
import tempfile
from pathlib import Path

import pytest
import yaml

from src.config import Config, get_config, load_config


class TestConfig:
    """Test configuration loading and access."""

    def test_load_yaml_config(self, tmp_path):
        """Test loading configuration from YAML file."""
        config_file = tmp_path / "config.yaml"
        config_data = {
            "nl": {"confidence_threshold": 0.9},
            "audit": {"log_dir": "test_logs/"},
            "anomaly": {
                "zscore_threshold": 2.5,
                "drift_threshold": 0.05,
                "min_sample_size": 50,
            },
        }
        with open(config_file, "w", encoding="utf-8") as f:
            yaml.dump(config_data, f)

        config = Config()
        config.load(str(config_file))

        assert config.nl_confidence_threshold == 0.9
        assert config.audit_log_dir == "test_logs/"
        assert config.anomaly_zscore_threshold == 2.5
        assert config.anomaly_drift_threshold == 0.05
        assert config.anomaly_min_sample_size == 50

    def test_env_overrides(self, tmp_path, monkeypatch):
        """Test environment variable overrides."""
        config_file = tmp_path / "config.yaml"
        config_data = {"nl": {"confidence_threshold": 0.85}}
        with open(config_file, "w", encoding="utf-8") as f:
            yaml.dump(config_data, f)

        monkeypatch.setenv("NL_CONFIDENCE_THRESHOLD", "0.95")
        monkeypatch.setenv("AUDIT_LOG_DIR", "env_logs/")

        config = Config()
        config.load(str(config_file))

        assert config.nl_confidence_threshold == 0.95
        assert config.audit_log_dir == "env_logs/"

    def test_default_values(self, tmp_path):
        """Test default values when config file is minimal."""
        config_file = tmp_path / "config.yaml"
        with open(config_file, "w", encoding="utf-8") as f:
            yaml.dump({}, f)

        config = Config()
        config.load(str(config_file))

        assert config.nl_confidence_threshold == 0.85  # default
        assert config.audit_log_dir == "logs/"  # default
        assert config.anomaly_zscore_threshold == 3.0  # default
        assert config.schema_field_aliases == {}

    def test_field_aliases(self, tmp_path):
        """Test field aliases are loaded correctly."""
        config_file = tmp_path / "config.yaml"
        config_data = {
            "schema": {
                "field_aliases": {
                    "手术编码": ["surgery_code", "operation_code"],
                    "结算金额": ["total_amount", "fee"],
                }
            }
        }
        with open(config_file, "w", encoding="utf-8") as f:
            yaml.dump(config_data, f)

        config = Config()
        config.load(str(config_file))

        assert config.schema_field_aliases["手术编码"] == [
            "surgery_code",
            "operation_code",
        ]
        assert config.schema_field_aliases["结算金额"] == ["total_amount", "fee"]

    def test_source_mapping(self, tmp_path):
        """Test data source mapping is loaded correctly."""
        config_file = tmp_path / "config.yaml"
        config_data = {
            "data": {
                "source_mapping": {
                    "insurance_billing": "sqlserver",
                    "department_info": "mysql",
                }
            }
        }
        with open(config_file, "w", encoding="utf-8") as f:
            yaml.dump(config_data, f)

        config = Config()
        config.load(str(config_file))

        assert config.data_source_mapping["insurance_billing"] == "sqlserver"
        assert config.data_source_mapping["department_info"] == "mysql"

    def test_get_nested_value(self, tmp_path):
        """Test getting nested config values."""
        config_file = tmp_path / "config.yaml"
        config_data = {"a": {"b": {"c": "value"}}}
        with open(config_file, "w", encoding="utf-8") as f:
            yaml.dump(config_data, f)

        config = Config()
        config.load(str(config_file))

        assert config.get("a", "b", "c") == "value"
        assert config.get("a", "b", "d", default="default") == "default"


class TestGlobalConfig:
    """Test global config instance functions."""

    def test_load_config_creates_global(self, tmp_path, monkeypatch):
        """Test load_config creates global instance."""
        monkeypatch.chdir(tmp_path)
        config_file = tmp_path / "config.yaml"
        with open(config_file, "w", encoding="utf-8") as f:
            yaml.dump({}, f)

        config = load_config(str(config_file))

        assert config is get_config()

    def test_missing_config_file(self, tmp_path):
        """Test loading non-existent config file uses defaults."""
        config = Config()
        config.load(str(tmp_path / "nonexistent.yaml"))

        assert config.nl_confidence_threshold == 0.85  # still has default