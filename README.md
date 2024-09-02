# deploysync

A configuration drift detection and synchronization tool that monitors and automatically syncs configuration differences between development, staging, and production environments to prevent deployment inconsistencies.

## Features

- Real-time configuration drift detection
- Multi-environment comparison dashboard
- Automated rollback and sync capabilities
- Support for multiple configuration formats (JSON, YAML, ENV)

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/deploysync.git
cd deploysync

# Install dependencies
pip install -r requirements.txt

# Install in development mode
pip install -e .
```

## Usage

### Basic Configuration Monitoring

```bash
# Monitor configuration drift between environments
deploysync monitor --source dev --target prod --config-path ./configs

# Start the dashboard
deploysync dashboard --port 8080

# Sync configurations
deploysync sync --from staging --to production --dry-run
```

### Configuration File

Create a `deploysync.yaml` configuration file:

```yaml
environments:
  dev:
    endpoint: "https://dev.example.com"
    config_path: "/etc/app/config"
  staging:
    endpoint: "https://staging.example.com"
    config_path: "/etc/app/config"
  production:
    endpoint: "https://prod.example.com"
    config_path: "/etc/app/config"

monitoring:
  interval: 300  # seconds
  alert_threshold: 5  # number of drift events
```

## License

MIT License