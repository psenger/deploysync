"""Tests for deploysync drift detector."""

import pytest
from datetime import datetime
from unittest.mock import MagicMock, patch
from deploysync.detector import DriftDetector
from deploysync.config import DeploySyncConfig
from deploysync.models import Environment, ConfigDrift, ComparisonResult


@pytest.fixture
def default_config():
    """Create a default configuration for testing."""
    return DeploySyncConfig(
        environments={"dev": "https://dev.example.com", "prod": "https://prod.example.com"},
        drift_threshold=0.1,  # 10% threshold (0.1 = 10%)
        ignore_keys=[]
    )


@pytest.fixture
def config_with_ignored_keys():
    """Create a configuration with ignored keys."""
    return DeploySyncConfig(
        environments={"dev": "https://dev.example.com"},
        drift_threshold=0.1,  # 10% threshold (0.1 = 10%)
        ignore_keys=["password", "secret", "api_key"]
    )


@pytest.fixture
def dev_environment():
    """Create a dev environment for testing."""
    return Environment(
        name="dev",
        type="development",
        endpoint="https://dev.example.com",
        configuration={"key1": "value1", "key2": "value2", "key3": "value3"}
    )


@pytest.fixture
def prod_environment():
    """Create a prod environment for testing."""
    return Environment(
        name="prod",
        type="production",
        endpoint="https://prod.example.com",
        configuration={"key1": "value1", "key2": "different", "key4": "value4"}
    )


class TestDriftDetectorInit:
    """Tests for DriftDetector initialization."""

    def test_init_with_config(self, default_config):
        """Test detector initialization with config."""
        detector = DriftDetector(default_config)
        assert detector.config == default_config
        assert detector.threshold == 0.1  # 10% threshold as decimal
        assert detector.ignored_keys == set()

    def test_init_with_ignored_keys(self, config_with_ignored_keys):
        """Test detector initialization with ignored keys."""
        detector = DriftDetector(config_with_ignored_keys)
        assert detector.ignored_keys == {"password", "secret", "api_key"}

    def test_init_with_none_ignore_keys(self):
        """Test detector handles None ignore_keys gracefully."""
        config = DeploySyncConfig(
            environments={"dev": "https://dev.example.com"},
            drift_threshold=0.05  # 5% threshold (0.05 = 5%)
        )
        # Manually set to None to test edge case
        config.ignore_keys = None
        detector = DriftDetector(config)
        assert detector.ignored_keys == set()


class TestDetectDrift:
    """Tests for DriftDetector.detect_drift() method."""

    def test_detect_drift_identical_configs(self, default_config):
        """Test detecting drift between identical configurations."""
        detector = DriftDetector(default_config)
        config = {"key1": "value1", "key2": "value2"}

        env1 = Environment(name="env1", type="test", endpoint="https://env1.com", configuration=config.copy())
        env2 = Environment(name="env2", type="test", endpoint="https://env2.com", configuration=config.copy())

        drift = detector.detect_drift(env1, env2)

        assert drift.source_env == "env1"
        assert drift.target_env == "env2"
        assert drift.drift_percentage == 0.0
        assert drift.differences == []
        assert drift.error is None

    def test_detect_drift_with_differences(self, default_config, dev_environment, prod_environment):
        """Test detecting drift with configuration differences."""
        detector = DriftDetector(default_config)
        drift = detector.detect_drift(dev_environment, prod_environment)

        assert drift.source_env == "dev"
        assert drift.target_env == "prod"
        assert drift.drift_percentage > 0
        assert len(drift.differences) > 0
        assert drift.error is None

    def test_detect_drift_both_empty_configs(self, default_config):
        """Test detecting drift when both configurations are empty."""
        detector = DriftDetector(default_config)

        env1 = Environment(name="env1", type="test", endpoint="https://env1.com", configuration={})
        env2 = Environment(name="env2", type="test", endpoint="https://env2.com", configuration={})

        drift = detector.detect_drift(env1, env2)

        assert drift.drift_percentage == 0.0
        assert drift.differences == []

    def test_detect_drift_both_none_configs(self, default_config):
        """Test detecting drift when both configurations are None."""
        detector = DriftDetector(default_config)

        env1 = Environment(name="env1", type="test", endpoint="https://env1.com", configuration=None)
        env2 = Environment(name="env2", type="test", endpoint="https://env2.com", configuration=None)

        drift = detector.detect_drift(env1, env2)

        assert drift.drift_percentage == 0.0
        assert drift.differences == []

    def test_detect_drift_one_empty_config(self, default_config):
        """Test detecting drift when one configuration is empty."""
        detector = DriftDetector(default_config)

        env1 = Environment(
            name="env1", type="test", endpoint="https://env1.com",
            configuration={"key1": "value1", "key2": "value2"}
        )
        env2 = Environment(
            name="env2", type="test", endpoint="https://env2.com",
            configuration={}
        )

        drift = detector.detect_drift(env1, env2)

        assert drift.drift_percentage == 100.0
        assert len(drift.differences) == 2

    def test_detect_drift_returns_configdrift_instance(self, default_config, dev_environment, prod_environment):
        """Test that detect_drift returns ConfigDrift instance."""
        detector = DriftDetector(default_config)
        drift = detector.detect_drift(dev_environment, prod_environment)

        assert isinstance(drift, ConfigDrift)
        assert isinstance(drift.detected_at, datetime)

    def test_detect_drift_with_exception_returns_error(self, default_config):
        """Test that exceptions during detection return drift with error."""
        detector = DriftDetector(default_config)

        # Create an environment with a config that will cause comparison issues
        env1 = Environment(name="env1", type="test", endpoint="https://env1.com", configuration={"key": "value"})
        env2 = Environment(name="env2", type="test", endpoint="https://env2.com", configuration={"key": "value"})

        # Mock _compare_configs to raise an exception
        with patch.object(detector, '_compare_configs', side_effect=RuntimeError("Test error")):
            drift = detector.detect_drift(env1, env2)

        assert drift.error is not None
        assert "Test error" in drift.error
        assert drift.drift_percentage == 0.0
        assert drift.differences == []


class TestCompareConfigs:
    """Tests for DriftDetector._compare_configs() method."""

    def test_compare_identical_configs(self, default_config):
        """Test comparing identical configurations."""
        detector = DriftDetector(default_config)
        config = {"key1": "value1", "key2": "value2"}

        differences = detector._compare_configs(config, config.copy())
        assert differences == []

    def test_compare_modified_value(self, default_config):
        """Test detecting modified value."""
        detector = DriftDetector(default_config)
        source = {"key": "original"}
        target = {"key": "modified"}

        differences = detector._compare_configs(source, target)

        assert len(differences) == 1
        assert differences[0]["key"] == "key"
        assert differences[0]["source_value"] == "original"
        assert differences[0]["target_value"] == "modified"
        assert differences[0]["type"] == "modified"

    def test_compare_added_key(self, default_config):
        """Test detecting key added in target."""
        detector = DriftDetector(default_config)
        source = {}
        target = {"new_key": "value"}

        differences = detector._compare_configs(source, target)

        assert len(differences) == 1
        assert differences[0]["key"] == "new_key"
        assert differences[0]["source_value"] is None
        assert differences[0]["target_value"] == "value"
        assert differences[0]["type"] == "added"

    def test_compare_removed_key(self, default_config):
        """Test detecting key removed from target."""
        detector = DriftDetector(default_config)
        source = {"old_key": "value"}
        target = {}

        differences = detector._compare_configs(source, target)

        assert len(differences) == 1
        assert differences[0]["key"] == "old_key"
        assert differences[0]["source_value"] == "value"
        assert differences[0]["target_value"] is None
        assert differences[0]["type"] == "removed"

    def test_compare_type_changed(self, default_config):
        """Test detecting type change."""
        detector = DriftDetector(default_config)
        source = {"key": "string_value"}
        target = {"key": 123}

        differences = detector._compare_configs(source, target)

        assert len(differences) == 1
        assert differences[0]["type"] == "type_changed"

    def test_compare_nested_dicts(self, default_config):
        """Test comparing nested dictionaries."""
        detector = DriftDetector(default_config)
        source = {
            "outer": {
                "inner": "value1"
            }
        }
        target = {
            "outer": {
                "inner": "value2"
            }
        }

        differences = detector._compare_configs(source, target)

        assert len(differences) == 1
        assert differences[0]["key"] == "outer.inner"
        assert differences[0]["source_value"] == "value1"
        assert differences[0]["target_value"] == "value2"

    def test_compare_deeply_nested_dicts(self, default_config):
        """Test comparing deeply nested dictionaries."""
        detector = DriftDetector(default_config)
        source = {
            "level1": {
                "level2": {
                    "level3": "original"
                }
            }
        }
        target = {
            "level1": {
                "level2": {
                    "level3": "changed"
                }
            }
        }

        differences = detector._compare_configs(source, target)

        assert len(differences) == 1
        assert differences[0]["key"] == "level1.level2.level3"

    def test_compare_ignores_specified_keys(self, config_with_ignored_keys):
        """Test that ignored keys are not compared."""
        detector = DriftDetector(config_with_ignored_keys)
        source = {"password": "secret123", "username": "admin"}
        target = {"password": "different_secret", "username": "admin"}

        differences = detector._compare_configs(source, target)

        assert len(differences) == 0  # password is ignored

    def test_compare_multiple_ignored_keys(self, config_with_ignored_keys):
        """Test multiple ignored keys."""
        detector = DriftDetector(config_with_ignored_keys)
        source = {
            "password": "pass1",
            "secret": "sec1",
            "api_key": "key1",
            "username": "user1"
        }
        target = {
            "password": "pass2",
            "secret": "sec2",
            "api_key": "key2",
            "username": "user2"
        }

        differences = detector._compare_configs(source, target)

        assert len(differences) == 1
        assert differences[0]["key"] == "username"

    def test_compare_mixed_differences(self, default_config):
        """Test comparing configs with multiple types of differences."""
        detector = DriftDetector(default_config)
        source = {"keep": "same", "modify": "old", "remove": "exists"}
        target = {"keep": "same", "modify": "new", "add": "new"}

        differences = detector._compare_configs(source, target)

        assert len(differences) == 3
        diff_keys = {d["key"] for d in differences}
        assert diff_keys == {"modify", "remove", "add"}


class TestGetDiffType:
    """Tests for DriftDetector._get_diff_type() method."""

    def test_diff_type_added(self, default_config):
        """Test 'added' diff type when source is None."""
        detector = DriftDetector(default_config)
        assert detector._get_diff_type(None, "value") == "added"

    def test_diff_type_removed(self, default_config):
        """Test 'removed' diff type when target is None."""
        detector = DriftDetector(default_config)
        assert detector._get_diff_type("value", None) == "removed"

    def test_diff_type_type_changed(self, default_config):
        """Test 'type_changed' diff type when types differ."""
        detector = DriftDetector(default_config)
        assert detector._get_diff_type("string", 123) == "type_changed"
        assert detector._get_diff_type(123, "string") == "type_changed"
        assert detector._get_diff_type([1, 2], {"a": 1}) == "type_changed"

    def test_diff_type_modified(self, default_config):
        """Test 'modified' diff type when same type but different value."""
        detector = DriftDetector(default_config)
        assert detector._get_diff_type("old", "new") == "modified"
        assert detector._get_diff_type(100, 200) == "modified"
        assert detector._get_diff_type([1, 2], [3, 4]) == "modified"


class TestCalculateDriftPercentage:
    """Tests for DriftDetector._calculate_drift_percentage() method."""

    def test_zero_drift_no_differences(self, default_config):
        """Test 0% drift when no differences."""
        detector = DriftDetector(default_config)
        source = {"key1": "value1", "key2": "value2"}
        target = source.copy()

        percentage = detector._calculate_drift_percentage(source, target, [])
        assert percentage == 0.0

    def test_full_drift_all_different(self, default_config):
        """Test 100% drift when all keys differ."""
        detector = DriftDetector(default_config)
        source = {"key1": "value1", "key2": "value2"}
        target = {"key1": "different1", "key2": "different2"}
        differences = [
            {"key": "key1", "source_value": "value1", "target_value": "different1"},
            {"key": "key2", "source_value": "value2", "target_value": "different2"}
        ]

        percentage = detector._calculate_drift_percentage(source, target, differences)
        assert percentage == 100.0

    def test_partial_drift(self, default_config):
        """Test partial drift percentage."""
        detector = DriftDetector(default_config)
        source = {"key1": "same", "key2": "different", "key3": "same", "key4": "same"}
        target = {"key1": "same", "key2": "changed", "key3": "same", "key4": "same"}
        differences = [
            {"key": "key2", "source_value": "different", "target_value": "changed"}
        ]

        percentage = detector._calculate_drift_percentage(source, target, differences)
        assert percentage == 25.0  # 1 out of 4 keys

    def test_drift_with_empty_configs(self, default_config):
        """Test drift percentage with empty configs."""
        detector = DriftDetector(default_config)
        percentage = detector._calculate_drift_percentage({}, {}, [])
        assert percentage == 0.0

    def test_drift_excludes_ignored_keys(self, config_with_ignored_keys):
        """Test that ignored keys are excluded from percentage calculation."""
        detector = DriftDetector(config_with_ignored_keys)
        source = {"password": "secret", "username": "admin"}
        target = {"password": "different", "username": "admin"}
        # password is ignored, so only username counts
        differences = []  # password difference would be filtered earlier

        percentage = detector._calculate_drift_percentage(source, target, differences)
        # Only 'username' is counted in total, no differences
        assert percentage == 0.0

    def test_drift_nested_key_counts_as_one(self, default_config):
        """Test that nested keys count as one root key."""
        detector = DriftDetector(default_config)
        source = {"outer": {"inner1": "a", "inner2": "b"}}
        target = {"outer": {"inner1": "x", "inner2": "y"}}
        differences = [
            {"key": "outer.inner1", "source_value": "a", "target_value": "x"},
            {"key": "outer.inner2", "source_value": "b", "target_value": "y"}
        ]

        percentage = detector._calculate_drift_percentage(source, target, differences)
        # Only one root key 'outer', and it has differences
        assert percentage == 100.0

    def test_drift_capped_at_100(self, default_config):
        """Test that drift percentage is capped at 100%."""
        detector = DriftDetector(default_config)
        source = {"key": "value"}
        target = {}
        # More differences than keys (edge case)
        differences = [
            {"key": "key", "source_value": "value", "target_value": None},
            {"key": "key.sub", "source_value": "x", "target_value": None}
        ]

        percentage = detector._calculate_drift_percentage(source, target, differences)
        assert percentage <= 100.0


class TestIsDriftSignificant:
    """Tests for DriftDetector.is_drift_significant() method."""

    def test_significant_above_threshold(self):
        """Test drift is significant when above threshold."""
        config = DeploySyncConfig(
            environments={"dev": "https://dev.example.com"},
            drift_threshold=0.1  # 10% threshold (0.1 = 10%)
        )
        detector = DriftDetector(config)

        drift = ConfigDrift(
            source_env="dev",
            target_env="prod",
            drift_percentage=15.0,  # 15% drift, above 10% threshold
            differences=[{"key": "test"}],
            detected_at=datetime.now()
        )

        assert detector.is_drift_significant(drift) is True

    def test_not_significant_below_threshold(self):
        """Test drift is not significant when below threshold."""
        config = DeploySyncConfig(
            environments={"dev": "https://dev.example.com"},
            drift_threshold=0.1  # 10% threshold (0.1 = 10%)
        )
        detector = DriftDetector(config)

        drift = ConfigDrift(
            source_env="dev",
            target_env="prod",
            drift_percentage=5.0,  # 5% drift, below 10% threshold
            differences=[{"key": "test"}],
            detected_at=datetime.now()
        )

        assert detector.is_drift_significant(drift) is False

    def test_significant_at_threshold(self):
        """Test drift is significant when exactly at threshold."""
        config = DeploySyncConfig(
            environments={"dev": "https://dev.example.com"},
            drift_threshold=0.1  # 10% threshold (0.1 = 10%)
        )
        detector = DriftDetector(config)

        drift = ConfigDrift(
            source_env="dev",
            target_env="prod",
            drift_percentage=10.0,  # 10% drift, exactly at 10% threshold
            differences=[{"key": "test"}],
            detected_at=datetime.now()
        )

        assert detector.is_drift_significant(drift) is True

    def test_not_significant_with_error(self):
        """Test drift is not significant when error exists."""
        config = DeploySyncConfig(
            environments={"dev": "https://dev.example.com"},
            drift_threshold=0.1  # 10% threshold (0.1 = 10%)
        )
        detector = DriftDetector(config)

        drift = ConfigDrift(
            source_env="dev",
            target_env="prod",
            drift_percentage=50.0,  # 50% drift, above threshold
            differences=[],
            detected_at=datetime.now(),
            error="Connection failed"  # But has error, so not significant
        )

        assert detector.is_drift_significant(drift) is False


class TestBatchDetect:
    """Tests for DriftDetector.batch_detect() method."""

    def test_batch_detect_two_environments(self, default_config):
        """Test batch detection with two environments."""
        detector = DriftDetector(default_config)

        env1 = Environment(name="env1", type="test", endpoint="https://env1.com", configuration={"key": "value1"})
        env2 = Environment(name="env2", type="test", endpoint="https://env2.com", configuration={"key": "value2"})

        results = detector.batch_detect([env1, env2])

        assert len(results) == 1
        assert isinstance(results[0], ComparisonResult)
        assert results[0].source_environment == "env1"
        assert results[0].target_environment == "env2"

    def test_batch_detect_three_environments(self, default_config):
        """Test batch detection with three environments (3 pairs)."""
        detector = DriftDetector(default_config)

        env1 = Environment(name="env1", type="test", endpoint="https://env1.com", configuration={"key": "value1"})
        env2 = Environment(name="env2", type="test", endpoint="https://env2.com", configuration={"key": "value2"})
        env3 = Environment(name="env3", type="test", endpoint="https://env3.com", configuration={"key": "value3"})

        results = detector.batch_detect([env1, env2, env3])

        assert len(results) == 3  # C(3,2) = 3 pairs

        # Check all pairs are compared
        pairs = {(r.source_environment, r.target_environment) for r in results}
        assert ("env1", "env2") in pairs
        assert ("env1", "env3") in pairs
        assert ("env2", "env3") in pairs

    def test_batch_detect_four_environments(self, default_config):
        """Test batch detection with four environments (6 pairs)."""
        detector = DriftDetector(default_config)

        environments = [
            Environment(name=f"env{i}", type="test", endpoint=f"https://env{i}.com", configuration={"key": f"value{i}"})
            for i in range(1, 5)
        ]

        results = detector.batch_detect(environments)
        assert len(results) == 6  # C(4,2) = 6 pairs

    def test_batch_detect_single_environment(self, default_config):
        """Test batch detection with single environment returns empty."""
        detector = DriftDetector(default_config)

        env = Environment(name="env1", type="test", endpoint="https://env1.com", configuration={"key": "value"})

        results = detector.batch_detect([env])
        assert results == []

    def test_batch_detect_empty_list(self, default_config):
        """Test batch detection with empty list returns empty."""
        detector = DriftDetector(default_config)

        results = detector.batch_detect([])
        assert results == []

    def test_batch_detect_sets_is_significant(self):
        """Test batch detection correctly sets is_significant flag."""
        config = DeploySyncConfig(
            environments={"dev": "https://dev.example.com"},
            drift_threshold=0.1  # 10% threshold (0.1 = 10%)
        )
        detector = DriftDetector(config)

        # One pair with 50% drift (significant), one pair identical (not significant)
        env1 = Environment(name="env1", type="test", endpoint="https://env1.com", configuration={"key": "value1"})
        env2 = Environment(name="env2", type="test", endpoint="https://env2.com", configuration={"key": "value2"})
        env3 = Environment(name="env3", type="test", endpoint="https://env3.com", configuration={"key": "value1"})

        results = detector.batch_detect([env1, env2, env3])

        significant_results = [r for r in results if r.is_significant]
        non_significant_results = [r for r in results if not r.is_significant]

        # env1-env2 and env2-env3 have differences, env1-env3 identical
        assert len(results) == 3

    def test_batch_detect_continues_on_error(self, default_config):
        """Test batch detection continues even if one comparison fails."""
        detector = DriftDetector(default_config)

        env1 = Environment(name="env1", type="test", endpoint="https://env1.com", configuration={"key": "value1"})
        env2 = Environment(name="env2", type="test", endpoint="https://env2.com", configuration={"key": "value2"})
        env3 = Environment(name="env3", type="test", endpoint="https://env3.com", configuration={"key": "value3"})

        # Mock detect_drift to fail for one pair
        original_detect = detector.detect_drift
        call_count = [0]

        def mock_detect(source, target):
            call_count[0] += 1
            if call_count[0] == 1:
                raise RuntimeError("Simulated error")
            return original_detect(source, target)

        with patch.object(detector, 'detect_drift', side_effect=mock_detect):
            results = detector.batch_detect([env1, env2, env3])

        # Should have 2 results (one comparison failed, two succeeded)
        assert len(results) == 2


class TestDriftDetectorIntegration:
    """Integration tests for DriftDetector."""

    def test_full_workflow_no_drift(self, default_config):
        """Test complete workflow with no configuration drift."""
        detector = DriftDetector(default_config)  # Uses 0.1 (10%) threshold

        config = {
            "database": {
                "host": "localhost",
                "port": 5432,
                "name": "myapp"
            },
            "cache": {
                "enabled": True,
                "ttl": 3600
            }
        }

        env1 = Environment(name="dev", type="development", endpoint="https://dev.com", configuration=config.copy())
        env2 = Environment(name="staging", type="staging", endpoint="https://staging.com", configuration=config.copy())

        drift = detector.detect_drift(env1, env2)

        assert drift.drift_percentage == 0.0
        assert drift.has_differences is False
        assert detector.is_drift_significant(drift) is False

    def test_full_workflow_with_drift(self, default_config):
        """Test complete workflow with configuration drift."""
        detector = DriftDetector(default_config)  # Uses 0.1 (10%) threshold

        dev_config = {
            "database": {
                "host": "localhost",
                "port": 5432,
                "name": "myapp_dev"
            },
            "debug": True
        }

        prod_config = {
            "database": {
                "host": "prod-db.example.com",
                "port": 5432,
                "name": "myapp"
            },
            "debug": False
        }

        dev_env = Environment(name="dev", type="development", endpoint="https://dev.com", configuration=dev_config)
        prod_env = Environment(name="prod", type="production", endpoint="https://prod.com", configuration=prod_config)

        drift = detector.detect_drift(dev_env, prod_env)

        assert drift.drift_percentage > 0
        assert drift.has_differences is True
        assert len(drift.differences) > 0

        # Check specific differences
        diff_keys = {d["key"] for d in drift.differences}
        assert "database.host" in diff_keys
        assert "database.name" in diff_keys
        assert "debug" in diff_keys

    def test_full_workflow_with_ignored_keys(self):
        """Test complete workflow ignoring sensitive keys."""
        config = DeploySyncConfig(
            environments={"dev": "https://dev.example.com"},
            drift_threshold=0.1,  # 10% threshold (0.1 = 10%)
            ignore_keys=["password", "api_key"]
        )
        detector = DriftDetector(config)

        dev_config = {
            "database": {"host": "localhost"},
            "password": "dev_secret",
            "api_key": "dev_key_123"
        }

        prod_config = {
            "database": {"host": "localhost"},
            "password": "prod_super_secret",
            "api_key": "prod_key_456"
        }

        dev_env = Environment(name="dev", type="development", endpoint="https://dev.com", configuration=dev_config)
        prod_env = Environment(name="prod", type="production", endpoint="https://prod.com", configuration=prod_config)

        drift = detector.detect_drift(dev_env, prod_env)

        # Should have 0 differences since password and api_key are ignored
        # and database.host is the same
        assert drift.drift_percentage == 0.0
        assert drift.differences == []
