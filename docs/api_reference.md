# API Reference

Complete API documentation for DeploySync.

## Table of Contents

- [Models](#models)
  - [Environment](#environment)
  - [ConfigDrift](#configdrift)
  - [ComparisonResult](#comparisonresult)
  - [SyncOperation](#syncoperation)
- [Configuration](#configuration)
  - [DeploySyncConfig](#deploysyncconfig)
- [Detection](#detection)
  - [DriftDetector](#driftdetector)

---

## Models

### Environment

Represents a deployment environment with its configuration.

```python
from deploysync import Environment
```

#### Constructor

```python
Environment(
    name: str,
    type: str,
    endpoint: str,
    configuration: Optional[Dict[str, Any]] = None,
    last_updated: Optional[datetime] = None,
    metadata: Dict[str, Any] = {}
)
```

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` | `str` | Yes | Environment name (e.g., "production") |
| `type` | `str` | Yes | Environment type (e.g., "production", "staging", "development") |
| `endpoint` | `str` | Yes | Environment endpoint URL |
| `configuration` | `Dict[str, Any]` | No | Configuration dictionary to compare |
| `last_updated` | `datetime` | No | Last update timestamp |
| `metadata` | `Dict[str, Any]` | No | Additional metadata |

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `is_configured` | `bool` | Returns `True` if configuration is non-empty |

#### Validation

- `name` cannot be empty or whitespace-only
- `endpoint` cannot be empty or whitespace-only
- `configuration` must be a dictionary or `None`

#### Example

```python
from deploysync import Environment
from datetime import datetime

env = Environment(
    name="production",
    type="production",
    endpoint="https://prod.example.com",
    configuration={
        "database": {"host": "prod-db.example.com", "port": 5432},
        "cache": {"enabled": True}
    },
    last_updated=datetime.now(),
    metadata={"region": "us-west-2", "version": "1.2.3"}
)

print(env.name)           # "production"
print(env.is_configured)  # True
```

---

### ConfigDrift

Represents detected configuration drift between two environments.

```python
from deploysync import ConfigDrift
```

#### Constructor

```python
ConfigDrift(
    source_env: str,
    target_env: str,
    drift_percentage: float,
    differences: List[Dict[str, Any]],
    detected_at: datetime,
    error: Optional[str] = None
)
```

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `source_env` | `str` | Yes | Source environment name |
| `target_env` | `str` | Yes | Target environment name |
| `drift_percentage` | `float` | Yes | Percentage of keys that differ (0.0-100.0) |
| `differences` | `List[Dict]` | Yes | List of difference dictionaries |
| `detected_at` | `datetime` | Yes | When drift was detected |
| `error` | `str` | No | Error message if detection failed |

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `has_differences` | `bool` | `True` if differences exist and no error |
| `difference_count` | `int` | Number of differences |

#### Difference Dictionary Structure

Each difference in the `differences` list has this structure:

```python
{
    "key": str,           # Configuration key (e.g., "database.host")
    "source_value": Any,  # Value in source environment
    "target_value": Any,  # Value in target environment
    "type": str           # "added", "removed", "modified", or "type_changed"
}
```

#### Validation

- `drift_percentage` must be between 0 and 100
- `differences` must be a list

#### Example

```python
from deploysync import ConfigDrift
from datetime import datetime

drift = ConfigDrift(
    source_env="dev",
    target_env="prod",
    drift_percentage=25.0,
    differences=[
        {
            "key": "database.host",
            "source_value": "localhost",
            "target_value": "prod-db.example.com",
            "type": "modified"
        }
    ],
    detected_at=datetime.now()
)

print(drift.has_differences)    # True
print(drift.difference_count)   # 1
```

---

### ComparisonResult

Wraps a ConfigDrift with additional context about significance.

```python
from deploysync import ComparisonResult
```

#### Constructor

```python
ComparisonResult(
    source_environment: str,
    target_environment: str,
    drift: ConfigDrift,
    is_significant: bool,
    comparison_time: datetime = datetime.now()
)
```

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `source_environment` | `str` | Yes | Source environment name |
| `target_environment` | `str` | Yes | Target environment name |
| `drift` | `ConfigDrift` | Yes | The drift detection result |
| `is_significant` | `bool` | Yes | Whether drift exceeds threshold |
| `comparison_time` | `datetime` | No | When comparison was made |

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `summary` | `str` | Human-readable summary string |

#### Example

```python
result = ComparisonResult(
    source_environment="dev",
    target_environment="prod",
    drift=drift,
    is_significant=True
)

print(result.summary)
# "SIGNIFICANT drift (25.0%) between dev and prod"
```

---

### SyncOperation

Represents a configuration synchronization or rollback operation.

```python
from deploysync import SyncOperation
```

#### Constructor

```python
SyncOperation(
    source_env: str,
    target_env: str,
    changes: List[Dict[str, Any]],
    operation_type: str,
    status: str = "pending",
    started_at: Optional[datetime] = None,
    completed_at: Optional[datetime] = None,
    error_message: Optional[str] = None
)
```

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `source_env` | `str` | Yes | Source environment name |
| `target_env` | `str` | Yes | Target environment name |
| `changes` | `List[Dict]` | Yes | List of changes to apply |
| `operation_type` | `str` | Yes | `"sync"` or `"rollback"` |
| `status` | `str` | No | `"pending"`, `"in_progress"`, `"completed"`, or `"failed"` |
| `started_at` | `datetime` | No | Operation start time |
| `completed_at` | `datetime` | No | Operation completion time |
| `error_message` | `str` | No | Error message if failed |

#### Methods

| Method | Description |
|--------|-------------|
| `mark_started()` | Set status to "in_progress" and record start time |
| `mark_completed()` | Set status to "completed" and record completion time |
| `mark_failed(error: str)` | Set status to "failed" with error message |

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `duration` | `Optional[float]` | Operation duration in seconds (if completed) |

#### Example

```python
from deploysync import SyncOperation

op = SyncOperation(
    source_env="staging",
    target_env="prod",
    changes=[{"key": "cache.ttl", "from": 3600, "to": 7200}],
    operation_type="sync"
)

op.mark_started()
# ... perform sync ...
op.mark_completed()

print(f"Operation took {op.duration} seconds")
```

---

## Configuration

### DeploySyncConfig

Main configuration class for DeploySync.

```python
from deploysync import DeploySyncConfig
```

#### Constructor

```python
DeploySyncConfig(
    environments: Dict[str, str] = {},
    check_interval: int = 300,
    drift_threshold: float = 0.1,
    ignore_keys: List[str] = [],
    auto_sync_enabled: bool = False,
    backup_before_sync: bool = True,
    max_retry_attempts: int = 3,
    webhook_url: Optional[str] = None,
    email_notifications: bool = False,
    slack_webhook: Optional[str] = None,
    data_dir: Path = Path.home() / ".deploysync",
    log_level: str = "INFO"
)
```

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `environments` | `Dict[str, str]` | `{}` | Map of environment names to endpoints |
| `check_interval` | `int` | `300` | Check interval in seconds |
| `drift_threshold` | `float` | `0.1` | Drift threshold as decimal (0.1 = 10%) |
| `ignore_keys` | `List[str]` | `[]` | Keys to ignore during comparison |
| `auto_sync_enabled` | `bool` | `False` | Enable automatic synchronization |
| `backup_before_sync` | `bool` | `True` | Create backup before sync |
| `max_retry_attempts` | `int` | `3` | Maximum sync retry attempts |
| `webhook_url` | `str` | `None` | Generic webhook URL |
| `email_notifications` | `bool` | `False` | Enable email notifications |
| `slack_webhook` | `str` | `None` | Slack webhook URL |
| `data_dir` | `Path` | `~/.deploysync` | Data storage directory |
| `log_level` | `str` | `"INFO"` | Logging level |

#### Class Methods

##### `from_env()`

Create configuration from environment variables.

```python
config = DeploySyncConfig.from_env()
```

**Environment Variables:**

| Variable | Maps To |
|----------|---------|
| `DEPLOYSYNC_ENV_<NAME>` | `environments[<name>]` |
| `DEPLOYSYNC_CHECK_INTERVAL` | `check_interval` |
| `DEPLOYSYNC_DRIFT_THRESHOLD` | `drift_threshold` |
| `DEPLOYSYNC_AUTO_SYNC` | `auto_sync_enabled` |
| `DEPLOYSYNC_BACKUP` | `backup_before_sync` |
| `DEPLOYSYNC_MAX_RETRIES` | `max_retry_attempts` |
| `DEPLOYSYNC_WEBHOOK_URL` | `webhook_url` |
| `DEPLOYSYNC_EMAIL_NOTIFICATIONS` | `email_notifications` |
| `DEPLOYSYNC_SLACK_WEBHOOK` | `slack_webhook` |
| `DEPLOYSYNC_DATA_DIR` | `data_dir` |
| `DEPLOYSYNC_LOG_LEVEL` | `log_level` |
| `DEPLOYSYNC_IGNORE_KEYS` | `ignore_keys` (comma-separated) |

#### Instance Methods

##### `validate()`

Validate configuration and return list of errors.

```python
errors = config.validate()
if errors:
    for error in errors:
        print(f"Error: {error}")
```

**Validation Rules:**
- At least one environment must be configured
- `check_interval` must be >= 60 seconds
- `drift_threshold` must be between 0 and 1
- `max_retry_attempts` must be >= 1

##### `ensure_data_dir()`

Create data directory if it doesn't exist.

```python
config.ensure_data_dir()
```

#### Example

```python
from deploysync import DeploySyncConfig

config = DeploySyncConfig(
    environments={
        "dev": "https://dev.example.com",
        "staging": "https://staging.example.com",
        "prod": "https://prod.example.com"
    },
    drift_threshold=0.05,  # 5%
    ignore_keys=["password", "api_key", "secret"]
)

errors = config.validate()
if not errors:
    print("Configuration is valid")
```

---

## Detection

### DriftDetector

Core drift detection engine.

```python
from deploysync import DriftDetector
```

#### Constructor

```python
DriftDetector(config: DeploySyncConfig)
```

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `config` | `DeploySyncConfig` | Configuration instance |

#### Methods

##### `detect_drift(source_env, target_env)`

Detect drift between two environments.

```python
def detect_drift(
    self,
    source_env: Environment,
    target_env: Environment
) -> ConfigDrift
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `source_env` | `Environment` | Source environment |
| `target_env` | `Environment` | Target environment |

**Returns:** `ConfigDrift` with detection results

**Example:**

```python
drift = detector.detect_drift(dev_env, prod_env)
print(f"Found {drift.difference_count} differences")
```

##### `batch_detect(environments)`

Compare all environment pairs.

```python
def batch_detect(
    self,
    environments: List[Environment]
) -> List[ComparisonResult]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `environments` | `List[Environment]` | List of environments to compare |

**Returns:** List of `ComparisonResult` for each pair

**Example:**

```python
results = detector.batch_detect([dev, staging, prod])
# Compares: dev↔staging, dev↔prod, staging↔prod
for result in results:
    print(result.summary)
```

##### `is_drift_significant(drift)`

Check if drift exceeds configured threshold.

```python
def is_drift_significant(drift: ConfigDrift) -> bool
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `drift` | `ConfigDrift` | Drift detection result |

**Returns:** `True` if drift percentage >= threshold

**Example:**

```python
if detector.is_drift_significant(drift):
    print("WARNING: Significant drift detected!")
```

#### Complete Example

```python
from deploysync import DriftDetector, DeploySyncConfig, Environment

# Configure
config = DeploySyncConfig(
    environments={"dev": "...", "prod": "..."},
    drift_threshold=0.1,  # 10% threshold (0.1 = 10%)
    ignore_keys=["password"]
)

# Create detector
detector = DriftDetector(config)

# Define environments
dev = Environment(
    name="dev",
    type="development",
    endpoint="https://dev.example.com",
    configuration={"key": "value"}
)

prod = Environment(
    name="prod",
    type="production",
    endpoint="https://prod.example.com",
    configuration={"key": "different"}
)

# Detect and analyze
drift = detector.detect_drift(dev, prod)

if detector.is_drift_significant(drift):
    print(f"ALERT: {drift.drift_percentage}% drift detected!")
    for diff in drift.differences:
        print(f"  - {diff['key']}: {diff['type']}")
```

---

## Type Reference

### Common Types

```python
from typing import Dict, List, Any, Optional
from datetime import datetime
from pathlib import Path

# Configuration dictionary
Configuration = Dict[str, Any]

# Difference entry
Difference = Dict[str, Any]  # {key, source_value, target_value, type}

# Environment mapping
EnvironmentMap = Dict[str, str]  # {name: endpoint}
```

---

**Next:** [Configuration Guide](configuration.md) | [Examples](examples.md)
