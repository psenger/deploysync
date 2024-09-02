"""deploysync - Configuration drift detection and synchronization tool.

A tool for monitoring and automatically syncing configuration differences
between development, staging, and production environments to prevent
deployment inconsistencies.
"""

__version__ = "0.1.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

from .core.detector import ConfigDriftDetector
from .core.syncer import ConfigSyncer
from .core.monitor import EnvironmentMonitor

__all__ = [
    "ConfigDriftDetector",
    "ConfigSyncer",
    "EnvironmentMonitor",
]