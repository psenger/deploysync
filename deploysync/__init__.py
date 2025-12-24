"""deploysync - Configuration drift detection and synchronization tool.

A tool for monitoring and automatically syncing configuration differences
between development, staging, and production environments to prevent
deployment inconsistencies.
"""

__version__ = "0.1.0"
__author__ = "Philip A Senger"
__author_url__ = "https://github.com/psenger"

from .models import Environment, ConfigDrift, ComparisonResult, SyncOperation
from .config import DeploySyncConfig
from .detector import DriftDetector

__all__ = [
    "Environment",
    "ConfigDrift",
    "ComparisonResult",
    "SyncOperation",
    "DeploySyncConfig",
    "DriftDetector",
]