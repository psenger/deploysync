from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Any, Optional

@dataclass
class Environment:
    """Represents a deployment environment."""
    name: str
    type: str  # e.g., 'production', 'staging', 'development'
    endpoint: str
    configuration: Optional[Dict[str, Any]] = None
    last_updated: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate environment data after initialization."""
        if not self.name or not self.name.strip():
            raise ValueError("Environment name cannot be empty")
        if not self.endpoint or not self.endpoint.strip():
            raise ValueError("Environment endpoint cannot be empty")
        
        # Ensure configuration is a dictionary or None
        if self.configuration is not None and not isinstance(self.configuration, dict):
            raise ValueError("Configuration must be a dictionary or None")
    
    @property
    def is_configured(self) -> bool:
        """Check if environment has valid configuration."""
        return self.configuration is not None and len(self.configuration) > 0

@dataclass
class ConfigDrift:
    """Represents detected configuration drift between environments."""
    source_env: str
    target_env: str
    drift_percentage: float
    differences: List[Dict[str, Any]]
    detected_at: datetime
    error: Optional[str] = None
    
    def __post_init__(self):
        """Validate drift data."""
        if self.drift_percentage < 0 or self.drift_percentage > 100:
            raise ValueError("Drift percentage must be between 0 and 100")
        if not isinstance(self.differences, list):
            raise ValueError("Differences must be a list")
    
    @property
    def has_differences(self) -> bool:
        """Check if drift contains any differences."""
        return len(self.differences) > 0 and self.error is None
    
    @property
    def difference_count(self) -> int:
        """Get count of configuration differences."""
        return len(self.differences) if self.differences else 0

@dataclass
class ComparisonResult:
    """Result of comparing two environments."""
    source_environment: str
    target_environment: str
    drift: ConfigDrift
    is_significant: bool
    comparison_time: datetime = field(default_factory=datetime.now)
    
    @property
    def summary(self) -> str:
        """Get a summary of the comparison result."""
        if self.drift.error:
            return f"Error comparing {self.source_environment} vs {self.target_environment}: {self.drift.error}"
        
        status = "SIGNIFICANT" if self.is_significant else "MINOR"
        return f"{status} drift ({self.drift.drift_percentage:.1f}%) between {self.source_environment} and {self.target_environment}"

@dataclass
class SyncOperation:
    """Represents a configuration synchronization operation."""
    source_env: str
    target_env: str
    changes: List[Dict[str, Any]]
    operation_type: str  # 'sync', 'rollback'
    status: str = 'pending'  # 'pending', 'in_progress', 'completed', 'failed'
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    
    def __post_init__(self):
        """Validate sync operation data."""
        valid_statuses = {'pending', 'in_progress', 'completed', 'failed'}
        if self.status not in valid_statuses:
            raise ValueError(f"Status must be one of {valid_statuses}")
        
        valid_operations = {'sync', 'rollback'}
        if self.operation_type not in valid_operations:
            raise ValueError(f"Operation type must be one of {valid_operations}")
    
    def mark_started(self):
        """Mark operation as started."""
        self.status = 'in_progress'
        self.started_at = datetime.now()
    
    def mark_completed(self):
        """Mark operation as completed successfully."""
        self.status = 'completed'
        self.completed_at = datetime.now()
    
    def mark_failed(self, error: str):
        """Mark operation as failed with error message."""
        self.status = 'failed'
        self.completed_at = datetime.now()
        self.error_message = error
    
    @property
    def duration(self) -> Optional[float]:
        """Get operation duration in seconds if completed."""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None