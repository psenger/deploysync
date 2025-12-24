# Examples

Practical examples and recipes for using DeploySync.

## Table of Contents

- [Basic Examples](#basic-examples)
  - [Simple Drift Detection](#simple-drift-detection)
  - [Batch Detection](#batch-detection)
  - [Environment Variables](#environment-variables)
- [Advanced Examples](#advanced-examples)
  - [Filtering Sensitive Keys](#filtering-sensitive-keys)
  - [Custom Threshold per Environment](#custom-threshold-per-environment)
  - [Generating Reports](#generating-reports)
- [Integration Examples](#integration-examples)
  - [CI/CD Pipeline Check](#cicd-pipeline-check)
  - [Monitoring Script](#monitoring-script)
  - [Pre-deployment Validation](#pre-deployment-validation)
- [Real-World Scenarios](#real-world-scenarios)
  - [Microservices Configuration Audit](#microservices-configuration-audit)
  - [Database Configuration Check](#database-configuration-check)
  - [Feature Flag Drift](#feature-flag-drift)

---

## Basic Examples

### Simple Drift Detection

The most basic use case: compare two environments.

```python
from deploysync import DriftDetector, DeploySyncConfig, Environment

# Create configuration
config = DeploySyncConfig(
    environments={
        "dev": "https://dev.example.com",
        "prod": "https://prod.example.com"
    },
    drift_threshold=0.1  # 10% threshold (0.1 = 10%)
)

# Create detector
detector = DriftDetector(config)

# Define environments
dev = Environment(
    name="dev",
    type="development",
    endpoint="https://dev.example.com",
    configuration={
        "app_name": "MyApp",
        "debug": True,
        "database": {
            "host": "localhost",
            "port": 5432
        }
    }
)

prod = Environment(
    name="prod",
    type="production",
    endpoint="https://prod.example.com",
    configuration={
        "app_name": "MyApp",
        "debug": False,
        "database": {
            "host": "prod-db.example.com",
            "port": 5432
        }
    }
)

# Detect drift
drift = detector.detect_drift(dev, prod)

# Check results
print(f"Drift: {drift.drift_percentage:.1f}%")
print(f"Differences: {drift.difference_count}")

if drift.has_differences:
    for diff in drift.differences:
        print(f"  - {diff['key']}: {diff['source_value']} → {diff['target_value']}")
```

**Output:**
```
Drift: 66.7%
Differences: 2
  - debug: True → False
  - database.host: localhost → prod-db.example.com
```

---

### Batch Detection

Compare multiple environments at once.

```python
from deploysync import DriftDetector, DeploySyncConfig, Environment

config = DeploySyncConfig(
    environments={
        "dev": "...",
        "staging": "...",
        "prod": "..."
    },
    drift_threshold=0.05  # 5% threshold (0.05 = 5%)
)
detector = DriftDetector(config)

# Define all environments
dev = Environment(
    name="dev",
    type="development",
    endpoint="https://dev.example.com",
    configuration={"feature_x": True, "timeout": 30, "retries": 1}
)

staging = Environment(
    name="staging",
    type="staging",
    endpoint="https://staging.example.com",
    configuration={"feature_x": True, "timeout": 60, "retries": 3}
)

prod = Environment(
    name="prod",
    type="production",
    endpoint="https://prod.example.com",
    configuration={"feature_x": False, "timeout": 60, "retries": 3}
)

# Compare all pairs
results = detector.batch_detect([dev, staging, prod])

print("Batch Comparison Results")
print("=" * 60)
for result in results:
    status = "SIGNIFICANT" if result.is_significant else "OK"
    print(f"[{status}] {result.source_environment} ↔ {result.target_environment}: "
          f"{result.drift.drift_percentage:.1f}%")
```

**Output:**
```
Batch Comparison Results
============================================================
[SIGNIFICANT] dev ↔ staging: 66.7%
[SIGNIFICANT] dev ↔ prod: 100.0%
[SIGNIFICANT] staging ↔ prod: 33.3%
```

---

### Environment Variables

Load configuration from environment.

```bash
# Set environment variables
export DEPLOYSYNC_ENV_DEV=https://dev.example.com
export DEPLOYSYNC_ENV_STAGING=https://staging.example.com
export DEPLOYSYNC_ENV_PROD=https://prod.example.com
export DEPLOYSYNC_DRIFT_THRESHOLD=0.1
export DEPLOYSYNC_IGNORE_KEYS=password,secret,api_key
```

```python
from deploysync import DeploySyncConfig, DriftDetector

# Load from environment
config = DeploySyncConfig.from_env()

# Validate
errors = config.validate()
if errors:
    raise ValueError(f"Invalid config: {errors}")

print(f"Loaded {len(config.environments)} environments")
print(f"Threshold: {config.drift_threshold * 100}%")
print(f"Ignoring: {config.ignore_keys}")

# Create detector and use as normal
detector = DriftDetector(config)
```

---

## Advanced Examples

### Filtering Sensitive Keys

Exclude sensitive configuration from drift detection.

```python
from deploysync import DriftDetector, DeploySyncConfig, Environment

# Define sensitive keys to ignore
SENSITIVE_KEYS = [
    # Authentication
    "password",
    "secret",
    "api_key",
    "token",
    "credential",
    "private_key",

    # AWS
    "aws_access_key_id",
    "aws_secret_access_key",

    # Database
    "database_password",
    "db_password",
    "connection_string",

    # Environment-specific (expected to differ)
    "debug",
    "log_level",
    "environment"
]

config = DeploySyncConfig(
    environments={"dev": "...", "prod": "..."},
    drift_threshold=0.05,  # 5% threshold (0.05 = 5%)
    ignore_keys=SENSITIVE_KEYS
)

detector = DriftDetector(config)

# These differences will be ignored
dev = Environment(
    name="dev",
    type="development",
    endpoint="https://dev.example.com",
    configuration={
        "database_password": "dev_password",  # Ignored
        "api_key": "dev_api_key_123",         # Ignored
        "debug": True,                         # Ignored
        "app_name": "MyApp",                   # Compared
        "timeout": 30                          # Compared
    }
)

prod = Environment(
    name="prod",
    type="production",
    endpoint="https://prod.example.com",
    configuration={
        "database_password": "super_secret",   # Ignored
        "api_key": "prod_api_key_456",         # Ignored
        "debug": False,                        # Ignored
        "app_name": "MyApp",                   # Compared
        "timeout": 60                          # Compared
    }
)

drift = detector.detect_drift(dev, prod)
print(f"Drift (excluding sensitive): {drift.drift_percentage:.1f}%")
# Only 'timeout' differs, so 50% drift (1 of 2 compared keys)
```

---

### Custom Threshold per Environment

Use different thresholds for different environment pairs.

```python
from deploysync import DriftDetector, DeploySyncConfig, Environment

def check_environments(env1, env2, threshold):
    """Check drift between two environments with a specific threshold."""
    config = DeploySyncConfig(
        environments={env1.name: env1.endpoint, env2.name: env2.endpoint},
        drift_threshold=threshold
    )
    detector = DriftDetector(config)
    drift = detector.detect_drift(env1, env2)
    return drift, detector.is_drift_significant(drift)

# Define environments
dev = Environment(name="dev", type="development", endpoint="...",
                  configuration={"a": 1, "b": 2, "c": 3})
staging = Environment(name="staging", type="staging", endpoint="...",
                      configuration={"a": 1, "b": 2, "c": 4})
prod = Environment(name="prod", type="production", endpoint="...",
                   configuration={"a": 1, "b": 2, "c": 3})

# Different thresholds for different comparisons
checks = [
    (dev, staging, 0.25),      # Lenient for dev→staging (25%)
    (staging, prod, 0.05),     # Strict for staging→prod (5%)
    (dev, prod, 0.1),          # Moderate for dev→prod (10%)
]

print("Environment Drift Analysis")
print("=" * 60)

for env1, env2, threshold in checks:
    drift, is_significant = check_environments(env1, env2, threshold)
    status = "FAIL" if is_significant else "PASS"
    print(f"[{status}] {env1.name} → {env2.name}: "
          f"{drift.drift_percentage:.1f}% (threshold: {threshold * 100}%)")
```

---

### Generating Reports

Generate a formatted drift report.

```python
from deploysync import DriftDetector, DeploySyncConfig, Environment
from datetime import datetime

def generate_drift_report(detector, environments):
    """Generate a markdown drift report."""
    results = detector.batch_detect(environments)

    report = []
    report.append(f"# Configuration Drift Report")
    report.append(f"")
    report.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"**Environments:** {', '.join(e.name for e in environments)}")
    report.append(f"**Threshold:** {detector.threshold * 100}%")
    report.append(f"")
    report.append(f"## Summary")
    report.append(f"")

    significant_count = sum(1 for r in results if r.is_significant)
    report.append(f"- Total comparisons: {len(results)}")
    report.append(f"- Significant drift: {significant_count}")
    report.append(f"- Within threshold: {len(results) - significant_count}")
    report.append(f"")

    report.append(f"## Detailed Results")
    report.append(f"")

    for result in results:
        status = "SIGNIFICANT" if result.is_significant else "OK"
        report.append(f"### {result.source_environment} ↔ {result.target_environment}")
        report.append(f"")
        report.append(f"- **Status:** {status}")
        report.append(f"- **Drift:** {result.drift.drift_percentage:.1f}%")
        report.append(f"- **Differences:** {result.drift.difference_count}")
        report.append(f"")

        if result.drift.has_differences:
            report.append(f"| Key | {result.source_environment} | {result.target_environment} | Type |")
            report.append(f"|-----|-----|-----|------|")
            for diff in result.drift.differences:
                report.append(f"| `{diff['key']}` | `{diff['source_value']}` | "
                            f"`{diff['target_value']}` | {diff['type']} |")
            report.append(f"")

    return "\n".join(report)

# Usage
config = DeploySyncConfig(
    environments={"dev": "...", "staging": "...", "prod": "..."},
    drift_threshold=0.1  # 10% threshold (0.1 = 10%)
)
detector = DriftDetector(config)

environments = [dev_env, staging_env, prod_env]
report = generate_drift_report(detector, environments)

# Save report
with open("drift_report.md", "w") as f:
    f.write(report)

print("Report saved to drift_report.md")
```

---

## Integration Examples

### CI/CD Pipeline Check

Fail the pipeline if significant drift is detected.

```python
#!/usr/bin/env python
"""CI/CD drift check - exits with code 1 if significant drift detected."""

import sys
from deploysync import DriftDetector, DeploySyncConfig, Environment

def main():
    # Load configurations (in practice, fetch from actual environments)
    staging_config = load_config_from_api("staging")
    prod_config = load_config_from_api("production")

    staging = Environment(
        name="staging",
        type="staging",
        endpoint="https://staging.example.com",
        configuration=staging_config
    )

    prod = Environment(
        name="production",
        type="production",
        endpoint="https://prod.example.com",
        configuration=prod_config
    )

    # Strict threshold for production deployment
    config = DeploySyncConfig(
        environments={"staging": "...", "production": "..."},
        drift_threshold=0.05,  # 5% max drift allowed (0.05 = 5%)
        ignore_keys=["debug", "log_level"]
    )

    detector = DriftDetector(config)
    drift = detector.detect_drift(staging, prod)

    print(f"Drift Check: staging → production")
    print(f"Drift: {drift.drift_percentage:.1f}%")
    print(f"Threshold: {config.drift_threshold * 100}%")

    if detector.is_drift_significant(drift):
        print("\n❌ FAILED: Significant configuration drift detected!")
        print("\nDifferences:")
        for diff in drift.differences:
            print(f"  - {diff['key']}: {diff['source_value']} → {diff['target_value']}")
        sys.exit(1)
    else:
        print("\n✅ PASSED: Configuration drift within acceptable limits")
        sys.exit(0)

def load_config_from_api(environment):
    """Load configuration from your config management system."""
    # Replace with actual implementation
    # e.g., fetch from Consul, etcd, AWS Parameter Store, etc.
    pass

if __name__ == "__main__":
    main()
```

**GitHub Actions example:**

```yaml
# .github/workflows/drift-check.yml
name: Configuration Drift Check

on:
  pull_request:
    branches: [main]
  schedule:
    - cron: '0 */6 * * *'  # Every 6 hours

jobs:
  drift-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'

      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install -e .

      - name: Run drift check
        env:
          DEPLOYSYNC_DRIFT_THRESHOLD: "0.05"
        run: python scripts/ci_drift_check.py
```

---

### Monitoring Script

Continuously monitor for drift and alert when detected.

```python
#!/usr/bin/env python
"""Drift monitoring daemon."""

import time
import logging
from datetime import datetime
from deploysync import DriftDetector, DeploySyncConfig, Environment

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

def fetch_environment_config(env_name):
    """Fetch current configuration from environment."""
    # Replace with actual implementation
    # e.g., API call, file read, etc.
    return {}

def send_alert(result):
    """Send alert for significant drift."""
    # Replace with actual implementation
    # e.g., Slack, PagerDuty, email, etc.
    logger.warning(f"ALERT: {result.summary}")

def monitor_drift(config, interval_seconds=300):
    """Monitor environments for drift."""
    detector = DriftDetector(config)
    env_names = list(config.environments.keys())

    logger.info(f"Starting drift monitor for: {env_names}")
    logger.info(f"Check interval: {interval_seconds}s")
    logger.info(f"Threshold: {config.drift_threshold * 100}%")

    while True:
        try:
            # Fetch current configurations
            environments = []
            for name, endpoint in config.environments.items():
                env_config = fetch_environment_config(name)
                environments.append(Environment(
                    name=name,
                    type=name,
                    endpoint=endpoint,
                    configuration=env_config
                ))

            # Check for drift
            results = detector.batch_detect(environments)

            for result in results:
                if result.is_significant:
                    send_alert(result)
                else:
                    logger.debug(f"OK: {result.source_environment} ↔ "
                               f"{result.target_environment}")

            logger.info(f"Check complete. Next check in {interval_seconds}s")

        except Exception as e:
            logger.error(f"Error during drift check: {e}")

        time.sleep(interval_seconds)

if __name__ == "__main__":
    config = DeploySyncConfig.from_env()
    errors = config.validate()
    if errors:
        logger.error(f"Invalid configuration: {errors}")
        exit(1)

    monitor_drift(config, interval_seconds=config.check_interval)
```

---

### Pre-deployment Validation

Validate configuration before deploying.

```python
from deploysync import DriftDetector, DeploySyncConfig, Environment

def validate_deployment(source_env, target_env, max_drift=0.1, allowed_diffs=None):
    """
    Validate that deployment won't cause unexpected configuration changes.

    Args:
        source_env: Source environment (what we're deploying)
        target_env: Target environment (where we're deploying to)
        max_drift: Maximum allowed drift as decimal (0.1 = 10%)
        allowed_diffs: Keys that are expected to differ

    Returns:
        (bool, str): (is_valid, message)
    """
    allowed_diffs = allowed_diffs or []

    config = DeploySyncConfig(
        environments={source_env.name: source_env.endpoint,
                     target_env.name: target_env.endpoint},
        drift_threshold=max_drift,
        ignore_keys=allowed_diffs
    )

    detector = DriftDetector(config)
    drift = detector.detect_drift(source_env, target_env)

    if drift.error:
        return False, f"Error during validation: {drift.error}"

    if detector.is_drift_significant(drift):
        unexpected_diffs = [
            d for d in drift.differences
            if d['key'] not in allowed_diffs
        ]

        if unexpected_diffs:
            diff_summary = ", ".join(d['key'] for d in unexpected_diffs)
            return False, f"Unexpected configuration changes: {diff_summary}"

    return True, f"Validation passed ({drift.drift_percentage:.1f}% drift)"

# Usage
staging = Environment(
    name="staging",
    type="staging",
    endpoint="https://staging.example.com",
    configuration={"feature_x": True, "timeout": 60, "debug": False}
)

prod = Environment(
    name="production",
    type="production",
    endpoint="https://prod.example.com",
    configuration={"feature_x": True, "timeout": 60, "debug": False}
)

# Validate before deployment
is_valid, message = validate_deployment(
    staging,
    prod,
    max_drift=0.05,  # 5% threshold (0.05 = 5%)
    allowed_diffs=["debug", "log_level"]
)

if is_valid:
    print(f"✅ {message}")
    # Proceed with deployment
else:
    print(f"❌ {message}")
    # Abort deployment
```

---

## Real-World Scenarios

### Microservices Configuration Audit

Audit configuration across multiple services.

```python
from deploysync import DriftDetector, DeploySyncConfig, Environment

SERVICES = ["auth-service", "user-service", "order-service", "payment-service"]
ENVIRONMENTS = ["dev", "staging", "prod"]

def audit_service_configs():
    """Audit configuration drift across all services and environments."""

    results = {}

    for service in SERVICES:
        print(f"\n{'=' * 60}")
        print(f"Auditing: {service}")
        print(f"{'=' * 60}")

        # Load configurations for this service from all environments
        environments = []
        for env_name in ENVIRONMENTS:
            config = fetch_service_config(service, env_name)
            environments.append(Environment(
                name=f"{service}-{env_name}",
                type=env_name,
                endpoint=f"https://{env_name}.{service}.example.com",
                configuration=config
            ))

        # Check drift
        detector_config = DeploySyncConfig(
            environments={e.name: e.endpoint for e in environments},
            drift_threshold=0.1,  # 10% threshold (0.1 = 10%)
            ignore_keys=["debug", "log_level", "secret"]
        )
        detector = DriftDetector(detector_config)

        service_results = detector.batch_detect(environments)

        for result in service_results:
            status = "⚠️" if result.is_significant else "✅"
            print(f"  {status} {result.source_environment} ↔ {result.target_environment}: "
                  f"{result.drift.drift_percentage:.1f}%")

        results[service] = service_results

    return results

def fetch_service_config(service, environment):
    """Fetch configuration for a specific service and environment."""
    # Implementation depends on your config management system
    pass
```

---

### Database Configuration Check

Ensure database configurations are consistent.

```python
from deploysync import DriftDetector, DeploySyncConfig, Environment

def check_database_configs():
    """Check database configuration drift between environments."""

    # Database-specific configuration
    dev_db = {
        "host": "localhost",
        "port": 5432,
        "name": "myapp_dev",
        "pool_size": 5,
        "pool_timeout": 30,
        "ssl_mode": "disable",
        "max_connections": 20
    }

    staging_db = {
        "host": "staging-db.example.com",
        "port": 5432,
        "name": "myapp_staging",
        "pool_size": 10,
        "pool_timeout": 30,
        "ssl_mode": "require",
        "max_connections": 50
    }

    prod_db = {
        "host": "prod-db.example.com",
        "port": 5432,
        "name": "myapp",
        "pool_size": 20,
        "pool_timeout": 30,
        "ssl_mode": "require",
        "max_connections": 100
    }

    # Keys expected to differ between environments
    expected_diffs = [
        "host",
        "name",
        "pool_size",
        "max_connections"
    ]

    config = DeploySyncConfig(
        environments={"dev": "...", "staging": "...", "prod": "..."},
        drift_threshold=0.5,  # 50% threshold due to expected diffs (0.5 = 50%)
        ignore_keys=expected_diffs
    )

    detector = DriftDetector(config)

    dev = Environment(name="dev", type="development", endpoint="...", configuration=dev_db)
    staging = Environment(name="staging", type="staging", endpoint="...", configuration=staging_db)
    prod = Environment(name="prod", type="production", endpoint="...", configuration=prod_db)

    # Focus on staging → prod (pre-deployment check)
    drift = detector.detect_drift(staging, prod)

    print("Database Configuration Check: staging → prod")
    print("-" * 50)

    if drift.has_differences:
        print("Unexpected differences found:")
        for diff in drift.differences:
            print(f"  ❌ {diff['key']}: {diff['source_value']} → {diff['target_value']}")
    else:
        print("✅ No unexpected differences (expected diffs excluded)")
```

---

### Feature Flag Drift

Monitor feature flag consistency across environments.

```python
from deploysync import DriftDetector, DeploySyncConfig, Environment

def check_feature_flags():
    """Ensure feature flags are consistent where they should be."""

    # Feature flags from each environment
    dev_flags = {
        "new_checkout": True,
        "dark_mode": True,
        "beta_search": True,
        "maintenance_mode": False
    }

    staging_flags = {
        "new_checkout": True,
        "dark_mode": True,
        "beta_search": False,  # Not yet in staging
        "maintenance_mode": False
    }

    prod_flags = {
        "new_checkout": False,  # Not yet in prod
        "dark_mode": True,
        "beta_search": False,
        "maintenance_mode": False
    }

    config = DeploySyncConfig(
        environments={"dev": "...", "staging": "...", "prod": "..."},
        drift_threshold=0.0  # Any difference is significant
    )

    detector = DriftDetector(config)

    dev = Environment(name="dev", type="development", endpoint="...",
                      configuration=dev_flags)
    staging = Environment(name="staging", type="staging", endpoint="...",
                          configuration=staging_flags)
    prod = Environment(name="prod", type="production", endpoint="...",
                       configuration=prod_flags)

    print("Feature Flag Drift Report")
    print("=" * 60)

    results = detector.batch_detect([dev, staging, prod])

    for result in results:
        print(f"\n{result.source_environment} ↔ {result.target_environment}")
        print("-" * 40)

        if result.drift.has_differences:
            for diff in result.drift.differences:
                src = "ON" if diff['source_value'] else "OFF"
                tgt = "ON" if diff['target_value'] else "OFF"
                print(f"  {diff['key']}: {src} → {tgt}")
        else:
            print("  (identical)")
```

---

**More Examples:** Check the [tests directory](https://github.com/psenger/deploysync/tree/main/tests) for additional usage patterns.

**Questions?** See the [API Reference](api_reference.md) or open an issue on GitHub.
