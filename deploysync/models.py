"""Core data models for deploysync."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum


class EnvironmentType(Enum):
    """Environment type enumeration."""
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"
    TEST = "test"


class ConfigurationStatus(Enum):
    """Configuration status enumeration."""
    IN_SYNC = "in_sync"
    DRIFTED = "drifted"
    UNKNOWN = "unknown"
    ERROR = "error"


@dataclass
class ConfigurationItem:
    """Represents a single configuration item."""
    key: str
    value: Any
    source: str
    last_modified: datetime
    checksum: str
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __hash__(self) -> int:
        return hash((self.key, str(self.value), self.source))


@dataclass
class Environment:
    """Represents a deployment environment."""
    name: str
    environment_type: EnvironmentType
    endpoint: str
    configurations: Dict[str, ConfigurationItem] = field(default_factory=dict)
    last_sync: Optional[datetime] = None
    status: ConfigurationStatus = ConfigurationStatus.UNKNOWN
    
    def add_configuration(self, config: ConfigurationItem) -> None:
        """Add a configuration item to the environment."""
        self.configurations[config.key] = config
    
    def get_configuration(self, key: str) -> Optional[ConfigurationItem]:
        """Get a configuration item by key."""
        return self.configurations.get(key)
    
    def remove_configuration(self, key: str) -> bool:
        """Remove a configuration item by key."""
        if key in self.configurations:
            del self.configurations[key]
            return True
        return False


@dataclass
class DriftDetection:
    """Represents a configuration drift detection result."""
    source_environment: str
    target_environment: str
    detected_at: datetime
    drifted_keys: List[str]
    missing_keys: List[str]
    extra_keys: List[str]
    severity: str = "medium"
    
    @property
    def has_drift(self) -> bool:
        """Check if any drift was detected."""
        return bool(self.drifted_keys or self.missing_keys or self.extra_keys)
    
    @property
    def drift_count(self) -> int:
        """Get total number of drifted items."""
        return len(self.drifted_keys) + len(self.missing_keys) + len(self.extra_keys)
