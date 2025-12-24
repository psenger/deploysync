# Getting Started with DeploySync

This guide will help you get DeploySync installed and detecting your first configuration drift in under 5 minutes.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Your First Drift Detection](#your-first-drift-detection)
- [Understanding Results](#understanding-results)
- [Next Steps](#next-steps)

## Prerequisites

Before you begin, ensure you have:

- **Python 3.8+** — Check with `python --version`
- **pip** — Included with Python 3.4+
- **Git** — For cloning the repository

## Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/psenger/deploysync.git
cd deploysync
```

### Step 2: Create a Virtual Environment (Recommended)

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Install DeploySync

```bash
pip install -e .
```

### Step 5: Verify Installation

```bash
python -c "import deploysync; print(f'DeploySync {deploysync.__version__} installed successfully!')"
```

You should see:
```
DeploySync 0.1.0 installed successfully!
```

## Your First Drift Detection

Let's detect drift between two simple configurations.

### Step 1: Create a Python Script

Create a file called `check_drift.py`:

```python
from deploysync import DriftDetector, DeploySyncConfig, Environment

# Step 1: Configure the detector
config = DeploySyncConfig(
    environments={
        "dev": "https://dev.example.com",
        "prod": "https://prod.example.com"
    },
    drift_threshold=0.1  # 10% threshold (0.1 = 10%)
)

# Step 2: Create the detector
detector = DriftDetector(config)

# Step 3: Define your environments with their configurations
dev_env = Environment(
    name="development",
    type="development",
    endpoint="https://dev.example.com",
    configuration={
        "database": {
            "host": "localhost",
            "port": 5432,
            "name": "myapp_dev"
        },
        "cache": {
            "enabled": True,
            "ttl": 3600
        },
        "debug": True,
        "log_level": "DEBUG"
    }
)

prod_env = Environment(
    name="production",
    type="production",
    endpoint="https://prod.example.com",
    configuration={
        "database": {
            "host": "prod-db.example.com",
            "port": 5432,
            "name": "myapp"
        },
        "cache": {
            "enabled": True,
            "ttl": 7200
        },
        "debug": False,
        "log_level": "WARNING"
    }
)

# Step 4: Detect drift
drift = detector.detect_drift(dev_env, prod_env)

# Step 5: Display results
print(f"Drift Detection Results")
print(f"=" * 50)
print(f"Source: {drift.source_env}")
print(f"Target: {drift.target_env}")
print(f"Drift Percentage: {drift.drift_percentage:.1f}%")
print(f"Total Differences: {drift.difference_count}")
print(f"Significant: {detector.is_drift_significant(drift)}")
print()

if drift.has_differences:
    print("Differences Found:")
    print("-" * 50)
    for diff in drift.differences:
        print(f"  Key: {diff['key']}")
        print(f"    Dev:  {diff['source_value']}")
        print(f"    Prod: {diff['target_value']}")
        print(f"    Type: {diff['type']}")
        print()
```

### Step 2: Run the Script

```bash
python check_drift.py
```

### Step 3: View the Output

```
Drift Detection Results
==================================================
Source: development
Target: production
Drift Percentage: 100.0%
Total Differences: 5
Significant: True

Differences Found:
--------------------------------------------------
  Key: database.host
    Dev:  localhost
    Prod: prod-db.example.com
    Type: modified

  Key: database.name
    Dev:  myapp_dev
    Prod: myapp
    Type: modified

  Key: cache.ttl
    Dev:  3600
    Prod: 7200
    Type: modified

  Key: debug
    Dev:  True
    Prod: False
    Type: modified

  Key: log_level
    Dev:  DEBUG
    Prod: WARNING
    Type: modified
```

## Understanding Results

### Drift Percentage

The drift percentage represents how many configuration keys differ between environments:

| Percentage | Meaning |
|------------|---------|
| 0% | Configurations are identical |
| 1-10% | Minor differences |
| 10-50% | Moderate drift |
| 50%+ | Significant divergence |

### Difference Types

Each difference is categorized by type:

| Type | Description |
|------|-------------|
| `modified` | Value changed between environments |
| `added` | Key exists in target but not in source |
| `removed` | Key exists in source but not in target |
| `type_changed` | Value type changed (e.g., string to number) |

### Significance Threshold

The `drift_threshold` in your configuration determines when drift is "significant":

```python
# Low threshold - stricter, catches small changes (5%)
config = DeploySyncConfig(drift_threshold=0.05)

# High threshold - more lenient, only catches major drift (25%)
config = DeploySyncConfig(drift_threshold=0.25)
```

## Next Steps

Now that you've detected your first drift, explore these topics:

| Topic | Link |
|-------|------|
| Compare multiple environments at once | [Examples: Batch Detection](examples.md#batch-detection) |
| Configure via environment variables | [Configuration Guide](configuration.md) |
| Ignore sensitive keys | [Configuration: Filtering](configuration.md#key-filtering) |
| Full API documentation | [API Reference](api_reference.md) |

### Quick Examples

**Batch compare all environments:**

```python
results = detector.batch_detect([dev_env, staging_env, prod_env])
for result in results:
    print(result.summary)
```

**Ignore sensitive keys:**

```python
config = DeploySyncConfig(
    environments={...},
    ignore_keys=["password", "api_key", "secret"]
)
```

**Load config from environment:**

```python
# Set environment variables first:
# export DEPLOYSYNC_DRIFT_THRESHOLD=0.05
# export DEPLOYSYNC_ENV_PROD=https://prod.example.com

config = DeploySyncConfig.from_env()
```

---

**Need help?** Check the [API Reference](api_reference.md) or open an issue on GitHub.
