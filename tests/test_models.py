"""Tests for deploysync models."""

import pytest
from datetime import datetime, timedelta
from deploysync.models import Environment, ConfigDrift, ComparisonResult, SyncOperation


class TestEnvironment:
    """Tests for the Environment dataclass."""

    def test_create_valid_environment(self):
        """Test creating a valid environment."""
        env = Environment(
            name="production",
            type="production",
            endpoint="https://prod.example.com"
        )
        assert env.name == "production"
        assert env.type == "production"
        assert env.endpoint == "https://prod.example.com"
        assert env.configuration is None
        assert env.last_updated is None
        assert env.metadata == {}

    def test_create_environment_with_configuration(self):
        """Test creating environment with configuration."""
        config = {"key": "value", "nested": {"inner": "data"}}
        env = Environment(
            name="staging",
            type="staging",
            endpoint="https://staging.example.com",
            configuration=config
        )
        assert env.configuration == config
        assert env.is_configured is True

    def test_create_environment_with_metadata(self):
        """Test creating environment with metadata."""
        metadata = {"region": "us-west-2", "version": "1.0"}
        env = Environment(
            name="dev",
            type="development",
            endpoint="https://dev.example.com",
            metadata=metadata
        )
        assert env.metadata == metadata

    def test_create_environment_with_last_updated(self):
        """Test creating environment with last_updated timestamp."""
        now = datetime.now()
        env = Environment(
            name="test",
            type="test",
            endpoint="https://test.example.com",
            last_updated=now
        )
        assert env.last_updated == now

    def test_empty_name_raises_error(self):
        """Test that empty name raises ValueError."""
        with pytest.raises(ValueError, match="Environment name cannot be empty"):
            Environment(name="", type="production", endpoint="https://example.com")

    def test_whitespace_name_raises_error(self):
        """Test that whitespace-only name raises ValueError."""
        with pytest.raises(ValueError, match="Environment name cannot be empty"):
            Environment(name="   ", type="production", endpoint="https://example.com")

    def test_empty_endpoint_raises_error(self):
        """Test that empty endpoint raises ValueError."""
        with pytest.raises(ValueError, match="Environment endpoint cannot be empty"):
            Environment(name="prod", type="production", endpoint="")

    def test_whitespace_endpoint_raises_error(self):
        """Test that whitespace-only endpoint raises ValueError."""
        with pytest.raises(ValueError, match="Environment endpoint cannot be empty"):
            Environment(name="prod", type="production", endpoint="  ")

    def test_invalid_configuration_type_raises_error(self):
        """Test that non-dict configuration raises ValueError."""
        with pytest.raises(ValueError, match="Configuration must be a dictionary or None"):
            Environment(
                name="prod",
                type="production",
                endpoint="https://example.com",
                configuration="invalid"
            )

    def test_is_configured_with_none_configuration(self):
        """Test is_configured returns False when configuration is None."""
        env = Environment(
            name="prod",
            type="production",
            endpoint="https://example.com",
            configuration=None
        )
        assert env.is_configured is False

    def test_is_configured_with_empty_configuration(self):
        """Test is_configured returns False when configuration is empty dict."""
        env = Environment(
            name="prod",
            type="production",
            endpoint="https://example.com",
            configuration={}
        )
        assert env.is_configured is False

    def test_is_configured_with_valid_configuration(self):
        """Test is_configured returns True when configuration has data."""
        env = Environment(
            name="prod",
            type="production",
            endpoint="https://example.com",
            configuration={"key": "value"}
        )
        assert env.is_configured is True


class TestConfigDrift:
    """Tests for the ConfigDrift dataclass."""

    def test_create_valid_config_drift(self):
        """Test creating a valid ConfigDrift."""
        now = datetime.now()
        drift = ConfigDrift(
            source_env="dev",
            target_env="prod",
            drift_percentage=15.5,
            differences=[{"key": "setting", "source_value": "a", "target_value": "b"}],
            detected_at=now
        )
        assert drift.source_env == "dev"
        assert drift.target_env == "prod"
        assert drift.drift_percentage == 15.5
        assert len(drift.differences) == 1
        assert drift.detected_at == now
        assert drift.error is None

    def test_create_config_drift_with_error(self):
        """Test creating ConfigDrift with error."""
        drift = ConfigDrift(
            source_env="dev",
            target_env="prod",
            drift_percentage=0.0,
            differences=[],
            detected_at=datetime.now(),
            error="Connection failed"
        )
        assert drift.error == "Connection failed"

    def test_negative_drift_percentage_raises_error(self):
        """Test that negative drift percentage raises ValueError."""
        with pytest.raises(ValueError, match="Drift percentage must be between 0 and 100"):
            ConfigDrift(
                source_env="dev",
                target_env="prod",
                drift_percentage=-5.0,
                differences=[],
                detected_at=datetime.now()
            )

    def test_drift_percentage_over_100_raises_error(self):
        """Test that drift percentage over 100 raises ValueError."""
        with pytest.raises(ValueError, match="Drift percentage must be between 0 and 100"):
            ConfigDrift(
                source_env="dev",
                target_env="prod",
                drift_percentage=105.0,
                differences=[],
                detected_at=datetime.now()
            )

    def test_invalid_differences_type_raises_error(self):
        """Test that non-list differences raises ValueError."""
        with pytest.raises(ValueError, match="Differences must be a list"):
            ConfigDrift(
                source_env="dev",
                target_env="prod",
                drift_percentage=10.0,
                differences="invalid",
                detected_at=datetime.now()
            )

    def test_has_differences_with_differences_and_no_error(self):
        """Test has_differences returns True with differences and no error."""
        drift = ConfigDrift(
            source_env="dev",
            target_env="prod",
            drift_percentage=10.0,
            differences=[{"key": "test"}],
            detected_at=datetime.now()
        )
        assert drift.has_differences is True

    def test_has_differences_with_empty_differences(self):
        """Test has_differences returns False with empty differences."""
        drift = ConfigDrift(
            source_env="dev",
            target_env="prod",
            drift_percentage=0.0,
            differences=[],
            detected_at=datetime.now()
        )
        assert drift.has_differences is False

    def test_has_differences_with_error(self):
        """Test has_differences returns False when error exists."""
        drift = ConfigDrift(
            source_env="dev",
            target_env="prod",
            drift_percentage=10.0,
            differences=[{"key": "test"}],
            detected_at=datetime.now(),
            error="Some error"
        )
        assert drift.has_differences is False

    def test_difference_count_with_differences(self):
        """Test difference_count returns correct count."""
        drift = ConfigDrift(
            source_env="dev",
            target_env="prod",
            drift_percentage=20.0,
            differences=[{"key": "a"}, {"key": "b"}, {"key": "c"}],
            detected_at=datetime.now()
        )
        assert drift.difference_count == 3

    def test_difference_count_with_empty_differences(self):
        """Test difference_count returns 0 with empty differences."""
        drift = ConfigDrift(
            source_env="dev",
            target_env="prod",
            drift_percentage=0.0,
            differences=[],
            detected_at=datetime.now()
        )
        assert drift.difference_count == 0

    def test_boundary_drift_percentage_zero(self):
        """Test drift percentage at 0 boundary."""
        drift = ConfigDrift(
            source_env="dev",
            target_env="prod",
            drift_percentage=0.0,
            differences=[],
            detected_at=datetime.now()
        )
        assert drift.drift_percentage == 0.0

    def test_boundary_drift_percentage_hundred(self):
        """Test drift percentage at 100 boundary."""
        drift = ConfigDrift(
            source_env="dev",
            target_env="prod",
            drift_percentage=100.0,
            differences=[],
            detected_at=datetime.now()
        )
        assert drift.drift_percentage == 100.0


class TestComparisonResult:
    """Tests for the ComparisonResult dataclass."""

    def test_create_valid_comparison_result(self):
        """Test creating a valid ComparisonResult."""
        drift = ConfigDrift(
            source_env="dev",
            target_env="prod",
            drift_percentage=15.0,
            differences=[{"key": "test"}],
            detected_at=datetime.now()
        )
        result = ComparisonResult(
            source_environment="dev",
            target_environment="prod",
            drift=drift,
            is_significant=True
        )
        assert result.source_environment == "dev"
        assert result.target_environment == "prod"
        assert result.drift == drift
        assert result.is_significant is True
        assert result.comparison_time is not None

    def test_comparison_result_with_custom_time(self):
        """Test ComparisonResult with custom comparison time."""
        custom_time = datetime(2024, 1, 15, 10, 30, 0)
        drift = ConfigDrift(
            source_env="staging",
            target_env="prod",
            drift_percentage=5.0,
            differences=[],
            detected_at=datetime.now()
        )
        result = ComparisonResult(
            source_environment="staging",
            target_environment="prod",
            drift=drift,
            is_significant=False,
            comparison_time=custom_time
        )
        assert result.comparison_time == custom_time

    def test_summary_with_significant_drift(self):
        """Test summary property with significant drift."""
        drift = ConfigDrift(
            source_env="dev",
            target_env="prod",
            drift_percentage=25.3,
            differences=[{"key": "test"}],
            detected_at=datetime.now()
        )
        result = ComparisonResult(
            source_environment="dev",
            target_environment="prod",
            drift=drift,
            is_significant=True
        )
        summary = result.summary
        assert "SIGNIFICANT" in summary
        assert "25.3%" in summary
        assert "dev" in summary
        assert "prod" in summary

    def test_summary_with_minor_drift(self):
        """Test summary property with minor drift."""
        drift = ConfigDrift(
            source_env="staging",
            target_env="prod",
            drift_percentage=2.5,
            differences=[{"key": "test"}],
            detected_at=datetime.now()
        )
        result = ComparisonResult(
            source_environment="staging",
            target_environment="prod",
            drift=drift,
            is_significant=False
        )
        summary = result.summary
        assert "MINOR" in summary
        assert "2.5%" in summary

    def test_summary_with_error(self):
        """Test summary property when drift has an error."""
        drift = ConfigDrift(
            source_env="dev",
            target_env="prod",
            drift_percentage=0.0,
            differences=[],
            detected_at=datetime.now(),
            error="Connection timeout"
        )
        result = ComparisonResult(
            source_environment="dev",
            target_environment="prod",
            drift=drift,
            is_significant=False
        )
        summary = result.summary
        assert "Error" in summary
        assert "Connection timeout" in summary
        assert "dev" in summary
        assert "prod" in summary


class TestSyncOperation:
    """Tests for the SyncOperation dataclass."""

    def test_create_valid_sync_operation(self):
        """Test creating a valid SyncOperation."""
        changes = [{"key": "setting", "from": "a", "to": "b"}]
        op = SyncOperation(
            source_env="staging",
            target_env="prod",
            changes=changes,
            operation_type="sync"
        )
        assert op.source_env == "staging"
        assert op.target_env == "prod"
        assert op.changes == changes
        assert op.operation_type == "sync"
        assert op.status == "pending"
        assert op.started_at is None
        assert op.completed_at is None
        assert op.error_message is None

    def test_create_rollback_operation(self):
        """Test creating a rollback operation."""
        op = SyncOperation(
            source_env="backup",
            target_env="prod",
            changes=[],
            operation_type="rollback"
        )
        assert op.operation_type == "rollback"

    def test_invalid_status_raises_error(self):
        """Test that invalid status raises ValueError."""
        with pytest.raises(ValueError, match="Status must be one of"):
            SyncOperation(
                source_env="dev",
                target_env="prod",
                changes=[],
                operation_type="sync",
                status="invalid_status"
            )

    def test_invalid_operation_type_raises_error(self):
        """Test that invalid operation type raises ValueError."""
        with pytest.raises(ValueError, match="Operation type must be one of"):
            SyncOperation(
                source_env="dev",
                target_env="prod",
                changes=[],
                operation_type="invalid_type"
            )

    def test_all_valid_statuses(self):
        """Test all valid status values."""
        valid_statuses = ["pending", "in_progress", "completed", "failed"]
        for status in valid_statuses:
            op = SyncOperation(
                source_env="dev",
                target_env="prod",
                changes=[],
                operation_type="sync",
                status=status
            )
            assert op.status == status

    def test_mark_started(self):
        """Test mark_started method."""
        op = SyncOperation(
            source_env="dev",
            target_env="prod",
            changes=[],
            operation_type="sync"
        )
        assert op.status == "pending"
        assert op.started_at is None

        op.mark_started()

        assert op.status == "in_progress"
        assert op.started_at is not None
        assert isinstance(op.started_at, datetime)

    def test_mark_completed(self):
        """Test mark_completed method."""
        op = SyncOperation(
            source_env="dev",
            target_env="prod",
            changes=[],
            operation_type="sync"
        )
        op.mark_started()
        op.mark_completed()

        assert op.status == "completed"
        assert op.completed_at is not None
        assert isinstance(op.completed_at, datetime)

    def test_mark_failed(self):
        """Test mark_failed method."""
        op = SyncOperation(
            source_env="dev",
            target_env="prod",
            changes=[],
            operation_type="sync"
        )
        op.mark_started()
        op.mark_failed("Network error")

        assert op.status == "failed"
        assert op.error_message == "Network error"
        assert op.completed_at is not None

    def test_duration_with_completed_operation(self):
        """Test duration property with completed operation."""
        op = SyncOperation(
            source_env="dev",
            target_env="prod",
            changes=[],
            operation_type="sync"
        )
        # Set specific times for testing
        start_time = datetime.now()
        op.started_at = start_time
        op.completed_at = start_time + timedelta(seconds=30)

        assert op.duration == 30.0

    def test_duration_with_pending_operation(self):
        """Test duration property returns None for pending operation."""
        op = SyncOperation(
            source_env="dev",
            target_env="prod",
            changes=[],
            operation_type="sync"
        )
        assert op.duration is None

    def test_duration_with_started_but_not_completed(self):
        """Test duration property returns None when started but not completed."""
        op = SyncOperation(
            source_env="dev",
            target_env="prod",
            changes=[],
            operation_type="sync"
        )
        op.mark_started()
        assert op.duration is None

    def test_duration_calculation_accuracy(self):
        """Test duration calculation is accurate."""
        op = SyncOperation(
            source_env="dev",
            target_env="prod",
            changes=[],
            operation_type="sync"
        )
        start = datetime(2024, 1, 1, 12, 0, 0)
        end = datetime(2024, 1, 1, 12, 5, 30)  # 5 minutes 30 seconds = 330 seconds

        op.started_at = start
        op.completed_at = end

        assert op.duration == 330.0
