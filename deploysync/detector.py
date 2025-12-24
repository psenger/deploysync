import logging
from typing import Dict, List, Any
from datetime import datetime
from .models import Environment, ConfigDrift, ComparisonResult
from .config import DeploySyncConfig

logger = logging.getLogger(__name__)

class DriftDetector:
    """Detects configuration drift between environments."""
    
    def __init__(self, config: DeploySyncConfig):
        self.config = config
        self.threshold = config.drift_threshold
        self.ignored_keys = set(config.ignore_keys or [])
        
    def detect_drift(self, source_env: Environment, target_env: Environment) -> ConfigDrift:
        """Detect drift between two environments."""
        try:
            logger.info(f"Detecting drift between {source_env.name} and {target_env.name}")
            
            # Handle None or empty configurations
            source_config = source_env.configuration or {}
            target_config = target_env.configuration or {}
            
            if not source_config and not target_config:
                logger.warning("Both configurations are empty")
                return ConfigDrift(
                    source_env=source_env.name,
                    target_env=target_env.name,
                    drift_percentage=0.0,
                    differences=[],
                    detected_at=datetime.now()
                )
            
            differences = self._compare_configs(source_config, target_config)
            drift_percentage = self._calculate_drift_percentage(source_config, target_config, differences)
            
            return ConfigDrift(
                source_env=source_env.name,
                target_env=target_env.name,
                drift_percentage=drift_percentage,
                differences=differences,
                detected_at=datetime.now()
            )
            
        except Exception as e:
            logger.error(f"Error detecting drift: {str(e)}")
            # Return empty drift result on error
            return ConfigDrift(
                source_env=source_env.name,
                target_env=target_env.name,
                drift_percentage=0.0,
                differences=[],
                detected_at=datetime.now(),
                error=str(e)
            )
    
    def _compare_configs(self, source: Dict[str, Any], target: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Compare two configuration dictionaries."""
        differences = []
        
        # Get all unique keys from both configs
        all_keys = set(source.keys()) | set(target.keys())
        
        for key in all_keys:
            if key in self.ignored_keys:
                continue
                
            try:
                source_val = source.get(key)
                target_val = target.get(key)
                
                if source_val != target_val:
                    # Handle nested dictionaries
                    if isinstance(source_val, dict) and isinstance(target_val, dict):
                        nested_diffs = self._compare_configs(source_val, target_val)
                        if nested_diffs:
                            differences.extend([
                                {**diff, 'key': f"{key}.{diff['key']}"} 
                                for diff in nested_diffs
                            ])
                    else:
                        differences.append({
                            'key': key,
                            'source_value': source_val,
                            'target_value': target_val,
                            'type': self._get_diff_type(source_val, target_val)
                        })
                        
            except (TypeError, AttributeError) as e:
                logger.warning(f"Error comparing key '{key}': {str(e)}")
                differences.append({
                    'key': key,
                    'source_value': str(source_val) if source_val is not None else None,
                    'target_value': str(target_val) if target_val is not None else None,
                    'type': 'comparison_error',
                    'error': str(e)
                })
        
        return differences
    
    def _get_diff_type(self, source_val: Any, target_val: Any) -> str:
        """Determine the type of difference between values."""
        if source_val is None:
            return 'added'
        elif target_val is None:
            return 'removed'
        elif type(source_val) != type(target_val):
            return 'type_changed'
        else:
            return 'modified'
    
    def _calculate_drift_percentage(self, source: Dict[str, Any], target: Dict[str, Any], 
                                  differences: List[Dict[str, Any]]) -> float:
        """Calculate drift percentage based on differences."""
        try:
            # Get total number of configuration keys (excluding ignored)
            all_keys = set(source.keys()) | set(target.keys())
            filtered_keys = all_keys - self.ignored_keys
            
            if not filtered_keys:
                return 0.0
            
            # Count unique keys that have differences
            diff_keys = set(diff['key'].split('.')[0] for diff in differences)
            
            return min(100.0, (len(diff_keys) / len(filtered_keys)) * 100.0)
            
        except (ZeroDivisionError, TypeError):
            logger.warning("Error calculating drift percentage, returning 0.0")
            return 0.0
    
    def is_drift_significant(self, drift: ConfigDrift) -> bool:
        """Check if detected drift exceeds threshold.

        Threshold is expressed as a decimal (0.0-1.0) where 0.1 = 10%.
        Drift percentage is 0-100, so we convert threshold to percentage for comparison.
        """
        if drift.error:
            return False
        return drift.drift_percentage >= (self.threshold * 100)
    
    def batch_detect(self, environments: List[Environment]) -> List[ComparisonResult]:
        """Detect drift across multiple environments."""
        results = []
        
        if len(environments) < 2:
            logger.warning("Need at least 2 environments for comparison")
            return results
        
        # Compare each environment with every other environment
        for i, source_env in enumerate(environments):
            for target_env in environments[i+1:]:
                try:
                    drift = self.detect_drift(source_env, target_env)
                    results.append(ComparisonResult(
                        source_environment=source_env.name,
                        target_environment=target_env.name,
                        drift=drift,
                        is_significant=self.is_drift_significant(drift)
                    ))
                except Exception as e:
                    logger.error(f"Error in batch detection for {source_env.name} vs {target_env.name}: {str(e)}")
                    continue
        
        return results