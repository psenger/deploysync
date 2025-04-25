"""Configuration drift detection engine."""

import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import hashlib
import json

from .models import Environment, ConfigurationSnapshot, DriftResult
from .config import DeploySyncConfig


logger = logging.getLogger(__name__)


class DriftDetector:
    """Detects configuration drift between environments."""
    
    def __init__(self, config: DeploySyncConfig):
        self.config = config
        self._snapshots: Dict[str, ConfigurationSnapshot] = {}
        
    def add_snapshot(self, environment: Environment, config_data: Dict[str, Any]) -> str:
        """Add a configuration snapshot for an environment.
        
        Args:
            environment: The environment this snapshot belongs to
            config_data: Dictionary containing configuration data
            
        Returns:
            Snapshot ID for the created snapshot
        """
        snapshot_id = self._generate_snapshot_id(environment.name, config_data)
        
        snapshot = ConfigurationSnapshot(
            id=snapshot_id,
            environment_id=environment.id,
            timestamp=datetime.utcnow(),
            config_hash=self._calculate_hash(config_data),
            config_data=config_data
        )
        
        self._snapshots[snapshot_id] = snapshot
        logger.info(f"Added snapshot {snapshot_id} for environment {environment.name}")
        return snapshot_id
    
    def detect_drift(self, source_env: Environment, target_env: Environment) -> DriftResult:
        """Detect configuration drift between two environments.
        
        Args:
            source_env: Source environment to compare from
            target_env: Target environment to compare to
            
        Returns:
            DriftResult containing detected differences
        """
        source_snapshot = self._get_latest_snapshot(source_env.id)
        target_snapshot = self._get_latest_snapshot(target_env.id)
        
        if not source_snapshot:
            raise ValueError(f"No snapshot found for source environment {source_env.name}")
        if not target_snapshot:
            raise ValueError(f"No snapshot found for target environment {target_env.name}")
        
        # Quick hash comparison
        if source_snapshot.config_hash == target_snapshot.config_hash:
            return DriftResult(
                source_environment=source_env.name,
                target_environment=target_env.name,
                has_drift=False,
                drift_score=0.0,
                differences=[],
                timestamp=datetime.utcnow()
            )
        
        # Detailed comparison
        differences = self._compare_configurations(
            source_snapshot.config_data,
            target_snapshot.config_data
        )
        
        drift_score = self._calculate_drift_score(differences)
        
        result = DriftResult(
            source_environment=source_env.name,
            target_environment=target_env.name,
            has_drift=len(differences) > 0,
            drift_score=drift_score,
            differences=differences,
            timestamp=datetime.utcnow()
        )
        
        logger.info(f"Drift detection complete: {source_env.name} -> {target_env.name}, "
                   f"drift_score={drift_score:.2f}, differences={len(differences)}")
        
        return result
    
    def _get_latest_snapshot(self, environment_id: str) -> Optional[ConfigurationSnapshot]:
        """Get the latest snapshot for an environment."""
        env_snapshots = [
            snapshot for snapshot in self._snapshots.values()
            if snapshot.environment_id == environment_id
        ]
        
        if not env_snapshots:
            return None
        
        return max(env_snapshots, key=lambda s: s.timestamp)
    
    def _compare_configurations(self, source: Dict[str, Any], target: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Compare two configuration dictionaries and return differences."""
        differences = []
        
        # Find missing keys in target
        for key in source:
            if key not in target:
                differences.append({
                    'type': 'missing_key',
                    'key': key,
                    'source_value': source[key],
                    'target_value': None
                })
            elif source[key] != target[key]:
                differences.append({
                    'type': 'value_mismatch',
                    'key': key,
                    'source_value': source[key],
                    'target_value': target[key]
                })
        
        # Find extra keys in target
        for key in target:
            if key not in source:
                differences.append({
                    'type': 'extra_key',
                    'key': key,
                    'source_value': None,
                    'target_value': target[key]
                })
        
        return differences
    
    def _calculate_drift_score(self, differences: List[Dict[str, Any]]) -> float:
        """Calculate a drift score based on the number and type of differences."""
        if not differences:
            return 0.0
        
        score = 0.0
        weights = {
            'missing_key': 1.0,
            'extra_key': 0.8,
            'value_mismatch': 1.2
        }
        
        for diff in differences:
            score += weights.get(diff['type'], 1.0)
        
        # Normalize score (0-1 scale)
        max_possible_score = len(differences) * max(weights.values())
        return min(score / max_possible_score, 1.0) if max_possible_score > 0 else 0.0
    
    def _calculate_hash(self, data: Dict[str, Any]) -> str:
        """Calculate SHA-256 hash of configuration data."""
        serialized = json.dumps(data, sort_keys=True, default=str)
        return hashlib.sha256(serialized.encode()).hexdigest()
    
    def _generate_snapshot_id(self, env_name: str, config_data: Dict[str, Any]) -> str:
        """Generate a unique snapshot ID."""
        timestamp = datetime.utcnow().isoformat()
        content = f"{env_name}:{timestamp}:{self._calculate_hash(config_data)}"
        return hashlib.md5(content.encode()).hexdigest()[:12]