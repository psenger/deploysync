"""Configuration management for deploysync."""

import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from pathlib import Path


@dataclass
class DeploySyncConfig:
    """Main configuration class for deploysync."""
    # Environment settings
    environments: Dict[str, str] = field(default_factory=dict)
    
    # Drift detection settings
    check_interval: int = 300  # seconds
    drift_threshold: float = 0.1  # percentage
    ignore_keys: List[str] = field(default_factory=list)
    
    # Sync settings
    auto_sync_enabled: bool = False
    backup_before_sync: bool = True
    max_retry_attempts: int = 3
    
    # Notification settings
    webhook_url: Optional[str] = None
    email_notifications: bool = False
    slack_webhook: Optional[str] = None
    
    # Storage settings
    data_dir: Path = field(default_factory=lambda: Path.home() / ".deploysync")
    log_level: str = "INFO"
    
    @classmethod
    def from_env(cls) -> "DeploySyncConfig":
        """Create configuration from environment variables."""
        config = cls()
        
        # Load environment endpoints
        env_prefix = "DEPLOYSYNC_ENV_"
        for key, value in os.environ.items():
            if key.startswith(env_prefix):
                env_name = key[len(env_prefix):].lower()
                config.environments[env_name] = value
        
        # Load other settings
        config.check_interval = int(os.getenv("DEPLOYSYNC_CHECK_INTERVAL", config.check_interval))
        config.drift_threshold = float(os.getenv("DEPLOYSYNC_DRIFT_THRESHOLD", config.drift_threshold))
        config.auto_sync_enabled = os.getenv("DEPLOYSYNC_AUTO_SYNC", "false").lower() == "true"
        config.backup_before_sync = os.getenv("DEPLOYSYNC_BACKUP", "true").lower() == "true"
        config.max_retry_attempts = int(os.getenv("DEPLOYSYNC_MAX_RETRIES", config.max_retry_attempts))
        
        # Notification settings
        config.webhook_url = os.getenv("DEPLOYSYNC_WEBHOOK_URL")
        config.email_notifications = os.getenv("DEPLOYSYNC_EMAIL_NOTIFICATIONS", "false").lower() == "true"
        config.slack_webhook = os.getenv("DEPLOYSYNC_SLACK_WEBHOOK")
        
        # Storage and logging
        data_dir = os.getenv("DEPLOYSYNC_DATA_DIR")
        if data_dir:
            config.data_dir = Path(data_dir)
        config.log_level = os.getenv("DEPLOYSYNC_LOG_LEVEL", config.log_level)
        
        # Parse ignore keys
        ignore_keys = os.getenv("DEPLOYSYNC_IGNORE_KEYS", "")
        if ignore_keys:
            config.ignore_keys = [key.strip() for key in ignore_keys.split(",")]
        
        return config
    
    def validate(self) -> List[str]:
        """Validate configuration and return list of errors."""
        errors = []
        
        if not self.environments:
            errors.append("No environments configured")
        
        if self.check_interval < 60:
            errors.append("Check interval must be at least 60 seconds")
        
        if not 0 <= self.drift_threshold <= 1:
            errors.append("Drift threshold must be between 0 and 1")
        
        if self.max_retry_attempts < 1:
            errors.append("Max retry attempts must be at least 1")
        
        return errors
    
    def ensure_data_dir(self) -> None:
        """Ensure data directory exists."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
