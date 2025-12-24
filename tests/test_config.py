"""Tests for deploysync configuration."""

import os
import pytest
from pathlib import Path
from unittest.mock import patch
from deploysync.config import DeploySyncConfig


class TestDeploySyncConfig:
    """Tests for the DeploySyncConfig dataclass."""

    def test_default_values(self):
        """Test default configuration values."""
        config = DeploySyncConfig()

        assert config.environments == {}
        assert config.check_interval == 300
        assert config.drift_threshold == 0.1
        assert config.ignore_keys == []
        assert config.auto_sync_enabled is False
        assert config.backup_before_sync is True
        assert config.max_retry_attempts == 3
        assert config.webhook_url is None
        assert config.email_notifications is False
        assert config.slack_webhook is None
        assert config.data_dir == Path.home() / ".deploysync"
        assert config.log_level == "INFO"

    def test_custom_values(self):
        """Test configuration with custom values."""
        config = DeploySyncConfig(
            environments={"prod": "https://prod.example.com"},
            check_interval=600,
            drift_threshold=0.2,
            ignore_keys=["secret", "password"],
            auto_sync_enabled=True,
            backup_before_sync=False,
            max_retry_attempts=5,
            webhook_url="https://webhook.example.com",
            email_notifications=True,
            slack_webhook="https://slack.webhook.com",
            data_dir=Path("/custom/path"),
            log_level="DEBUG"
        )

        assert config.environments == {"prod": "https://prod.example.com"}
        assert config.check_interval == 600
        assert config.drift_threshold == 0.2
        assert config.ignore_keys == ["secret", "password"]
        assert config.auto_sync_enabled is True
        assert config.backup_before_sync is False
        assert config.max_retry_attempts == 5
        assert config.webhook_url == "https://webhook.example.com"
        assert config.email_notifications is True
        assert config.slack_webhook == "https://slack.webhook.com"
        assert config.data_dir == Path("/custom/path")
        assert config.log_level == "DEBUG"


class TestDeploySyncConfigFromEnv:
    """Tests for DeploySyncConfig.from_env() classmethod."""

    def test_from_env_with_environments(self):
        """Test loading environments from environment variables."""
        env_vars = {
            "DEPLOYSYNC_ENV_PRODUCTION": "https://prod.example.com",
            "DEPLOYSYNC_ENV_STAGING": "https://staging.example.com",
            "DEPLOYSYNC_ENV_DEV": "https://dev.example.com",
        }
        with patch.dict(os.environ, env_vars, clear=True):
            config = DeploySyncConfig.from_env()

        assert "production" in config.environments
        assert "staging" in config.environments
        assert "dev" in config.environments
        assert config.environments["production"] == "https://prod.example.com"
        assert config.environments["staging"] == "https://staging.example.com"
        assert config.environments["dev"] == "https://dev.example.com"

    def test_from_env_check_interval(self):
        """Test loading check_interval from environment."""
        with patch.dict(os.environ, {"DEPLOYSYNC_CHECK_INTERVAL": "600"}, clear=True):
            config = DeploySyncConfig.from_env()
        assert config.check_interval == 600

    def test_from_env_drift_threshold(self):
        """Test loading drift_threshold from environment."""
        with patch.dict(os.environ, {"DEPLOYSYNC_DRIFT_THRESHOLD": "0.25"}, clear=True):
            config = DeploySyncConfig.from_env()
        assert config.drift_threshold == 0.25

    def test_from_env_auto_sync_enabled_true(self):
        """Test auto_sync_enabled with 'true' value."""
        with patch.dict(os.environ, {"DEPLOYSYNC_AUTO_SYNC": "true"}, clear=True):
            config = DeploySyncConfig.from_env()
        assert config.auto_sync_enabled is True

    def test_from_env_auto_sync_enabled_false(self):
        """Test auto_sync_enabled with 'false' value."""
        with patch.dict(os.environ, {"DEPLOYSYNC_AUTO_SYNC": "false"}, clear=True):
            config = DeploySyncConfig.from_env()
        assert config.auto_sync_enabled is False

    def test_from_env_auto_sync_case_insensitive(self):
        """Test auto_sync_enabled is case insensitive."""
        with patch.dict(os.environ, {"DEPLOYSYNC_AUTO_SYNC": "TRUE"}, clear=True):
            config = DeploySyncConfig.from_env()
        assert config.auto_sync_enabled is True

    def test_from_env_backup_before_sync(self):
        """Test loading backup_before_sync from environment."""
        with patch.dict(os.environ, {"DEPLOYSYNC_BACKUP": "false"}, clear=True):
            config = DeploySyncConfig.from_env()
        assert config.backup_before_sync is False

    def test_from_env_max_retry_attempts(self):
        """Test loading max_retry_attempts from environment."""
        with patch.dict(os.environ, {"DEPLOYSYNC_MAX_RETRIES": "5"}, clear=True):
            config = DeploySyncConfig.from_env()
        assert config.max_retry_attempts == 5

    def test_from_env_webhook_url(self):
        """Test loading webhook_url from environment."""
        with patch.dict(os.environ, {"DEPLOYSYNC_WEBHOOK_URL": "https://hook.example.com"}, clear=True):
            config = DeploySyncConfig.from_env()
        assert config.webhook_url == "https://hook.example.com"

    def test_from_env_email_notifications(self):
        """Test loading email_notifications from environment."""
        with patch.dict(os.environ, {"DEPLOYSYNC_EMAIL_NOTIFICATIONS": "true"}, clear=True):
            config = DeploySyncConfig.from_env()
        assert config.email_notifications is True

    def test_from_env_slack_webhook(self):
        """Test loading slack_webhook from environment."""
        with patch.dict(os.environ, {"DEPLOYSYNC_SLACK_WEBHOOK": "https://slack.hook.com"}, clear=True):
            config = DeploySyncConfig.from_env()
        assert config.slack_webhook == "https://slack.hook.com"

    def test_from_env_data_dir(self):
        """Test loading data_dir from environment."""
        with patch.dict(os.environ, {"DEPLOYSYNC_DATA_DIR": "/custom/data"}, clear=True):
            config = DeploySyncConfig.from_env()
        assert config.data_dir == Path("/custom/data")

    def test_from_env_log_level(self):
        """Test loading log_level from environment."""
        with patch.dict(os.environ, {"DEPLOYSYNC_LOG_LEVEL": "DEBUG"}, clear=True):
            config = DeploySyncConfig.from_env()
        assert config.log_level == "DEBUG"

    def test_from_env_ignore_keys(self):
        """Test loading ignore_keys from environment (comma-separated)."""
        with patch.dict(os.environ, {"DEPLOYSYNC_IGNORE_KEYS": "secret,password,api_key"}, clear=True):
            config = DeploySyncConfig.from_env()
        assert config.ignore_keys == ["secret", "password", "api_key"]

    def test_from_env_ignore_keys_with_spaces(self):
        """Test ignore_keys handles spaces around commas."""
        with patch.dict(os.environ, {"DEPLOYSYNC_IGNORE_KEYS": "secret , password , api_key"}, clear=True):
            config = DeploySyncConfig.from_env()
        assert config.ignore_keys == ["secret", "password", "api_key"]

    def test_from_env_ignore_keys_empty(self):
        """Test ignore_keys with empty string."""
        with patch.dict(os.environ, {"DEPLOYSYNC_IGNORE_KEYS": ""}, clear=True):
            config = DeploySyncConfig.from_env()
        assert config.ignore_keys == []

    def test_from_env_defaults_when_no_vars(self):
        """Test from_env uses defaults when no env vars set."""
        with patch.dict(os.environ, {}, clear=True):
            config = DeploySyncConfig.from_env()
        assert config.check_interval == 300
        assert config.drift_threshold == 0.1
        assert config.auto_sync_enabled is False

    def test_from_env_all_settings(self):
        """Test loading all settings from environment at once."""
        env_vars = {
            "DEPLOYSYNC_ENV_PROD": "https://prod.example.com",
            "DEPLOYSYNC_CHECK_INTERVAL": "120",
            "DEPLOYSYNC_DRIFT_THRESHOLD": "0.15",
            "DEPLOYSYNC_AUTO_SYNC": "true",
            "DEPLOYSYNC_BACKUP": "false",
            "DEPLOYSYNC_MAX_RETRIES": "10",
            "DEPLOYSYNC_WEBHOOK_URL": "https://webhook.com",
            "DEPLOYSYNC_EMAIL_NOTIFICATIONS": "true",
            "DEPLOYSYNC_SLACK_WEBHOOK": "https://slack.com",
            "DEPLOYSYNC_DATA_DIR": "/var/deploysync",
            "DEPLOYSYNC_LOG_LEVEL": "WARNING",
            "DEPLOYSYNC_IGNORE_KEYS": "key1,key2",
        }
        with patch.dict(os.environ, env_vars, clear=True):
            config = DeploySyncConfig.from_env()

        assert "prod" in config.environments
        assert config.check_interval == 120
        assert config.drift_threshold == 0.15
        assert config.auto_sync_enabled is True
        assert config.backup_before_sync is False
        assert config.max_retry_attempts == 10
        assert config.webhook_url == "https://webhook.com"
        assert config.email_notifications is True
        assert config.slack_webhook == "https://slack.com"
        assert config.data_dir == Path("/var/deploysync")
        assert config.log_level == "WARNING"
        assert config.ignore_keys == ["key1", "key2"]


class TestDeploySyncConfigValidate:
    """Tests for DeploySyncConfig.validate() method."""

    def test_validate_valid_config(self):
        """Test validate returns no errors for valid config."""
        config = DeploySyncConfig(
            environments={"prod": "https://prod.example.com"},
            check_interval=300,
            drift_threshold=0.5,
            max_retry_attempts=3
        )
        errors = config.validate()
        assert errors == []

    def test_validate_no_environments(self):
        """Test validate returns error when no environments configured."""
        config = DeploySyncConfig()
        errors = config.validate()
        assert "No environments configured" in errors

    def test_validate_check_interval_too_low(self):
        """Test validate returns error when check_interval is below 60."""
        config = DeploySyncConfig(
            environments={"prod": "https://example.com"},
            check_interval=30
        )
        errors = config.validate()
        assert "Check interval must be at least 60 seconds" in errors

    def test_validate_check_interval_exactly_60(self):
        """Test validate accepts check_interval of exactly 60."""
        config = DeploySyncConfig(
            environments={"prod": "https://example.com"},
            check_interval=60
        )
        errors = config.validate()
        assert "Check interval must be at least 60 seconds" not in errors

    def test_validate_drift_threshold_negative(self):
        """Test validate returns error for negative drift threshold."""
        config = DeploySyncConfig(
            environments={"prod": "https://example.com"},
            drift_threshold=-0.1
        )
        errors = config.validate()
        assert "Drift threshold must be between 0 and 1" in errors

    def test_validate_drift_threshold_over_1(self):
        """Test validate returns error for drift threshold over 1."""
        config = DeploySyncConfig(
            environments={"prod": "https://example.com"},
            drift_threshold=1.5
        )
        errors = config.validate()
        assert "Drift threshold must be between 0 and 1" in errors

    def test_validate_drift_threshold_boundary_zero(self):
        """Test validate accepts drift_threshold of 0."""
        config = DeploySyncConfig(
            environments={"prod": "https://example.com"},
            drift_threshold=0.0
        )
        errors = config.validate()
        assert "Drift threshold must be between 0 and 1" not in errors

    def test_validate_drift_threshold_boundary_one(self):
        """Test validate accepts drift_threshold of 1."""
        config = DeploySyncConfig(
            environments={"prod": "https://example.com"},
            drift_threshold=1.0
        )
        errors = config.validate()
        assert "Drift threshold must be between 0 and 1" not in errors

    def test_validate_max_retry_zero(self):
        """Test validate returns error when max_retry_attempts is 0."""
        config = DeploySyncConfig(
            environments={"prod": "https://example.com"},
            max_retry_attempts=0
        )
        errors = config.validate()
        assert "Max retry attempts must be at least 1" in errors

    def test_validate_max_retry_negative(self):
        """Test validate returns error when max_retry_attempts is negative."""
        config = DeploySyncConfig(
            environments={"prod": "https://example.com"},
            max_retry_attempts=-1
        )
        errors = config.validate()
        assert "Max retry attempts must be at least 1" in errors

    def test_validate_max_retry_exactly_1(self):
        """Test validate accepts max_retry_attempts of 1."""
        config = DeploySyncConfig(
            environments={"prod": "https://example.com"},
            max_retry_attempts=1
        )
        errors = config.validate()
        assert "Max retry attempts must be at least 1" not in errors

    def test_validate_multiple_errors(self):
        """Test validate returns all errors, not just first one."""
        config = DeploySyncConfig(
            environments={},
            check_interval=10,
            drift_threshold=2.0,
            max_retry_attempts=0
        )
        errors = config.validate()
        assert len(errors) == 4
        assert "No environments configured" in errors
        assert "Check interval must be at least 60 seconds" in errors
        assert "Drift threshold must be between 0 and 1" in errors
        assert "Max retry attempts must be at least 1" in errors


class TestDeploySyncConfigEnsureDataDir:
    """Tests for DeploySyncConfig.ensure_data_dir() method."""

    def test_ensure_data_dir_creates_directory(self, tmp_path):
        """Test ensure_data_dir creates the directory if it doesn't exist."""
        data_dir = tmp_path / "deploysync_test_data"
        config = DeploySyncConfig(data_dir=data_dir)

        assert not data_dir.exists()
        config.ensure_data_dir()
        assert data_dir.exists()
        assert data_dir.is_dir()

    def test_ensure_data_dir_creates_nested_directory(self, tmp_path):
        """Test ensure_data_dir creates nested directories."""
        data_dir = tmp_path / "deep" / "nested" / "path"
        config = DeploySyncConfig(data_dir=data_dir)

        config.ensure_data_dir()
        assert data_dir.exists()
        assert data_dir.is_dir()

    def test_ensure_data_dir_no_error_if_exists(self, tmp_path):
        """Test ensure_data_dir doesn't raise error if directory exists."""
        data_dir = tmp_path / "existing_dir"
        data_dir.mkdir()
        config = DeploySyncConfig(data_dir=data_dir)

        # Should not raise
        config.ensure_data_dir()
        assert data_dir.exists()

    def test_ensure_data_dir_preserves_existing_content(self, tmp_path):
        """Test ensure_data_dir doesn't remove existing content."""
        data_dir = tmp_path / "data_with_content"
        data_dir.mkdir()
        test_file = data_dir / "test.txt"
        test_file.write_text("test content")

        config = DeploySyncConfig(data_dir=data_dir)
        config.ensure_data_dir()

        assert test_file.exists()
        assert test_file.read_text() == "test content"
