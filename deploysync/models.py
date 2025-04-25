"""Data models for DeploySync."""

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum


class EnvironmentStatus(Enum):
    """Environment status enumeration."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"


class SyncStrategy(Enum):
    """Synchronization strategy enumeration."""
    MANUAL = "manual"
    AUTOMATIC = "automatic"
    APPROVAL_REQUIRED = "approval_required"


@dataclass
class Environment:
    """Represents a deployment environment."""
    id: str
    name: str
    description: str
    status: EnvironmentStatus
    sync_strategy: SyncStrategy
    endpoint: str
    credentials: Optional[Dict[str, str]] = None
    tags: Optional[Dict[str, str]] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


@dataclass
class ConfigurationSnapshot:
    """Represents a configuration snapshot at a point in time."""
    id: str
    environment_id: str
    timestamp: datetime
    config_hash: str
    config_data: Dict[str, Any]
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class DriftResult:
    """Represents the result of a drift detection operation."""
    source_environment: str
    target_environment: str
    has_drift: bool
    drift_score: float
    differences: List[Dict[str, Any]]
    timestamp: datetime
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class SyncOperation:
    """Represents a synchronization operation."""
    id: str
    source_environment: str
    target_environment: str
    operation_type: str  # 'sync', 'rollback'
    status: str  # 'pending', 'in_progress', 'completed', 'failed'
    started_at: datetime
    completed_at: Optional[datetime] = None
    changes_applied: Optional[List[Dict[str, Any]]] = None
    error_message: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None