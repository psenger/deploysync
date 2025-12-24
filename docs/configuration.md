# Configuration Guide

Complete guide to configuring DeploySync for your environment.

## Table of Contents

- [Configuration Methods](#configuration-methods)
- [Configuration Options](#configuration-options)
- [Environment Variables](#environment-variables)
- [Key Filtering](#key-filtering)
- [Threshold Tuning](#threshold-tuning)
- [Validation](#validation)
- [Best Practices](#best-practices)

## Configuration Methods

DeploySync can be configured in two ways:

### 1. Programmatic Configuration

Create a `DeploySyncConfig` object directly in Python:

```python
from deploysync import DeploySyncConfig

config = DeploySyncConfig(
    environments={
        "dev": "https://dev.example.com",
        "staging": "https://staging.example.com",
        "prod": "https://prod.example.com"
    },
    drift_threshold=0.1,
    ignore_keys=["password", "secret"]
)
```

### 2. Environment Variable Configuration

Load configuration from environment variables:

```bash
# Set environment variables
export DEPLOYSYNC_ENV_DEV=https://dev.example.com
export DEPLOYSYNC_ENV_STAGING=https://staging.example.com
export DEPLOYSYNC_ENV_PROD=https://prod.example.com
export DEPLOYSYNC_DRIFT_THRESHOLD=0.1
export DEPLOYSYNC_IGNORE_KEYS=password,secret
```

```python
from deploysync import DeploySyncConfig

config = DeploySyncConfig.from_env()
```

## Configuration Options

### Environment Settings

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `environments` | `Dict[str, str]` | `{}` | Map of environment names to endpoint URLs |

**Example:**

```python
config = DeploySyncConfig(
    environments={
        "development": "https://dev.example.com",
        "staging": "https://staging.example.com",
        "production": "https://prod.example.com"
    }
)
```

### Drift Detection Settings

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `check_interval` | `int` | `300` | How often to check for drift (seconds) |
| `drift_threshold` | `float` | `0.1` | Threshold for significant drift (0.0-1.0) |
| `ignore_keys` | `List[str]` | `[]` | Keys to exclude from comparison |

**Example:**

```python
config = DeploySyncConfig(
    check_interval=600,      # Check every 10 minutes
    drift_threshold=0.05,    # 5% threshold
    ignore_keys=["password", "api_key", "secret", "token"]
)
```

### Sync Settings

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `auto_sync_enabled` | `bool` | `False` | Automatically sync when drift detected |
| `backup_before_sync` | `bool` | `True` | Create backup before syncing |
| `max_retry_attempts` | `int` | `3` | Max retries for failed sync operations |

**Example:**

```python
config = DeploySyncConfig(
    auto_sync_enabled=False,   # Manual sync only
    backup_before_sync=True,   # Always backup first
    max_retry_attempts=5       # Retry up to 5 times
)
```

### Notification Settings

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `webhook_url` | `str` | `None` | Generic webhook for notifications |
| `email_notifications` | `bool` | `False` | Enable email notifications |
| `slack_webhook` | `str` | `None` | Slack webhook URL |

**Example:**

```python
config = DeploySyncConfig(
    webhook_url="https://hooks.example.com/deploysync",
    slack_webhook="https://hooks.slack.com/services/XXX/YYY/ZZZ",
    email_notifications=True
)
```

### Storage Settings

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `data_dir` | `Path` | `~/.deploysync` | Directory for data storage |
| `log_level` | `str` | `"INFO"` | Logging verbosity |

**Example:**

```python
from pathlib import Path

config = DeploySyncConfig(
    data_dir=Path("/var/lib/deploysync"),
    log_level="DEBUG"
)
```

## Environment Variables

All configuration options can be set via environment variables:

### Environment Endpoints

```bash
# Pattern: DEPLOYSYNC_ENV_<NAME>=<url>
export DEPLOYSYNC_ENV_PRODUCTION=https://prod.example.com
export DEPLOYSYNC_ENV_STAGING=https://staging.example.com
export DEPLOYSYNC_ENV_DEVELOPMENT=https://dev.example.com
```

The environment name is extracted from the variable name and converted to lowercase:
- `DEPLOYSYNC_ENV_PRODUCTION` → `environments["production"]`
- `DEPLOYSYNC_ENV_MY_SERVICE` → `environments["my_service"]`

### Detection Settings

```bash
export DEPLOYSYNC_CHECK_INTERVAL=300
export DEPLOYSYNC_DRIFT_THRESHOLD=0.1
export DEPLOYSYNC_IGNORE_KEYS=password,secret,api_key,token
```

### Sync Settings

```bash
export DEPLOYSYNC_AUTO_SYNC=false      # "true" or "false"
export DEPLOYSYNC_BACKUP=true          # "true" or "false"
export DEPLOYSYNC_MAX_RETRIES=3
```

### Notification Settings

```bash
export DEPLOYSYNC_WEBHOOK_URL=https://hooks.example.com/notify
export DEPLOYSYNC_EMAIL_NOTIFICATIONS=false
export DEPLOYSYNC_SLACK_WEBHOOK=https://hooks.slack.com/services/XXX
```

### Storage Settings

```bash
export DEPLOYSYNC_DATA_DIR=/var/lib/deploysync
export DEPLOYSYNC_LOG_LEVEL=INFO   # DEBUG, INFO, WARNING, ERROR
```

### Complete Example

```bash
#!/bin/bash
# deploysync-env.sh

# Environments
export DEPLOYSYNC_ENV_DEV=https://dev.api.example.com
export DEPLOYSYNC_ENV_STAGING=https://staging.api.example.com
export DEPLOYSYNC_ENV_PROD=https://api.example.com

# Detection
export DEPLOYSYNC_CHECK_INTERVAL=300
export DEPLOYSYNC_DRIFT_THRESHOLD=0.05
export DEPLOYSYNC_IGNORE_KEYS=password,secret,api_key,aws_secret,database_password

# Sync
export DEPLOYSYNC_AUTO_SYNC=false
export DEPLOYSYNC_BACKUP=true
export DEPLOYSYNC_MAX_RETRIES=3

# Notifications
export DEPLOYSYNC_SLACK_WEBHOOK=https://hooks.slack.com/services/T00000000/B00000000/XXXX

# Storage
export DEPLOYSYNC_DATA_DIR=/var/lib/deploysync
export DEPLOYSYNC_LOG_LEVEL=INFO
```

Then load in Python:

```python
from deploysync import DeploySyncConfig

config = DeploySyncConfig.from_env()
errors = config.validate()
```

## Key Filtering

### Why Filter Keys?

Some configuration keys should be ignored during drift detection:

- **Secrets**: Passwords, API keys, tokens
- **Environment-specific**: Debug flags, log levels
- **Dynamic values**: Timestamps, session IDs

### Configuring Ignored Keys

```python
config = DeploySyncConfig(
    ignore_keys=[
        # Secrets
        "password",
        "secret",
        "api_key",
        "token",
        "credential",

        # AWS
        "aws_access_key_id",
        "aws_secret_access_key",

        # Database
        "database_password",
        "db_password",

        # Environment-specific
        "debug",
        "log_level"
    ]
)
```

### Key Matching Behavior

Keys are matched exactly (case-sensitive):

```python
# These are filtered
ignore_keys=["password"]
# Filters: "password"
# Does NOT filter: "PASSWORD", "db_password", "password_hash"
```

For nested keys, filtering happens at the top level:

```python
configuration = {
    "database": {
        "password": "secret123"  # NOT filtered by ignore_keys=["password"]
    },
    "password": "root123"  # Filtered by ignore_keys=["password"]
}
```

## Threshold Tuning

### Understanding Drift Threshold

The `drift_threshold` determines when drift is considered "significant":

```
drift_percentage >= (drift_threshold * 100) → significant
```

| Threshold | Percentage | Use Case |
|-----------|------------|----------|
| `0.01` | 1% | Very strict, catch any change |
| `0.05` | 5% | Strict, production environments |
| `0.10` | 10% | Moderate, general use |
| `0.25` | 25% | Lenient, development environments |
| `0.50` | 50% | Very lenient, major changes only |

### Choosing a Threshold

**Strict (1-5%)**
```python
config = DeploySyncConfig(drift_threshold=0.05)
```
- Use for production environments
- Catches small configuration changes
- May generate more alerts

**Moderate (10-15%)**
```python
config = DeploySyncConfig(drift_threshold=0.10)
```
- Balanced approach
- Catches meaningful drift
- Good default for most cases

**Lenient (25%+)**
```python
config = DeploySyncConfig(drift_threshold=0.25)
```
- Use for development environments
- Only catches major differences
- Fewer alerts

### Calculating Drift

Drift percentage is calculated as:

```
drift_percentage = (different_keys / total_keys) * 100
```

**Example:**
```python
source = {"a": 1, "b": 2, "c": 3, "d": 4}  # 4 keys
target = {"a": 1, "b": 9, "c": 3, "d": 9}  # 2 different

# drift_percentage = (2 / 4) * 100 = 50%
```

## Validation

### Validating Configuration

Always validate your configuration before use:

```python
config = DeploySyncConfig(
    environments={"prod": "https://prod.example.com"},
    drift_threshold=0.1,
    check_interval=300
)

errors = config.validate()
if errors:
    print("Configuration errors:")
    for error in errors:
        print(f"  - {error}")
else:
    print("Configuration is valid")
```

### Validation Rules

| Rule | Requirement |
|------|-------------|
| Environments | At least one environment configured |
| Check Interval | Must be >= 60 seconds |
| Drift Threshold | Must be between 0 and 1 |
| Max Retry Attempts | Must be >= 1 |

### Error Messages

```python
config = DeploySyncConfig(
    environments={},          # Error: No environments
    check_interval=30,        # Error: < 60 seconds
    drift_threshold=1.5,      # Error: > 1
    max_retry_attempts=0      # Error: < 1
)

errors = config.validate()
# [
#     "No environments configured",
#     "Check interval must be at least 60 seconds",
#     "Drift threshold must be between 0 and 1",
#     "Max retry attempts must be at least 1"
# ]
```

## Best Practices

### 1. Use Environment Variables in Production

```python
# Production code
config = DeploySyncConfig.from_env()

# Don't hardcode secrets or endpoints
# BAD:
config = DeploySyncConfig(
    environments={"prod": "https://prod.example.com"},
    webhook_url="https://hooks.slack.com/services/XXX"  # Exposed!
)
```

### 2. Always Validate

```python
config = DeploySyncConfig.from_env()
errors = config.validate()
if errors:
    raise ValueError(f"Invalid configuration: {errors}")
```

### 3. Use Appropriate Thresholds

```python
# Per-environment thresholds
dev_config = DeploySyncConfig(drift_threshold=0.25)    # Lenient
staging_config = DeploySyncConfig(drift_threshold=0.10) # Moderate
prod_config = DeploySyncConfig(drift_threshold=0.05)    # Strict
```

### 4. Filter Sensitive Keys

```python
SENSITIVE_KEYS = [
    "password", "secret", "token", "key", "credential",
    "api_key", "private_key", "access_token"
]

config = DeploySyncConfig(ignore_keys=SENSITIVE_KEYS)
```

### 5. Document Your Configuration

```python
# Configuration for MyApp drift detection
# Last updated: 2024-01-15
config = DeploySyncConfig(
    environments={
        "dev": "https://dev.myapp.com",      # Development server
        "staging": "https://stage.myapp.com", # Pre-production
        "prod": "https://myapp.com"           # Production
    },
    drift_threshold=0.05,  # 5% - strict for production checks
    ignore_keys=[
        "debug",           # Always differs between envs
        "log_level",       # Environment-specific
        "database_password" # Sensitive
    ]
)
```

---

**Next:** [Examples](examples.md) | [API Reference](api_reference.md)
