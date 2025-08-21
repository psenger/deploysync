import asyncio
import logging
from typing import Dict, List, Optional, Set, Any
from dataclasses import dataclass
from datetime import datetime, timedelta

from .models import Environment, ConfigurationDrift
from .config import DetectorConfig


logger = logging.getLogger(__name__)


@dataclass
class DriftResult:
    """Result of a drift detection operation."""
    environment_id: str
    drift_count: int
    drifts: List[ConfigurationDrift]
    timestamp: datetime
    success: bool
    error_message: Optional[str] = None


class DetectorError(Exception):
    """Custom exception for detector operations."""
    pass


class ConfigurationDetector:
    """Detects configuration drift between environments."""
    
    def __init__(self, config: DetectorConfig):
        self.config = config
        self._environments: Dict[str, Environment] = {}
        self._last_check: Dict[str, datetime] = {}
        self._running = False
        
    def register_environment(self, environment: Environment) -> None:
        """Register an environment for monitoring."""
        try:
            self._environments[environment.id] = environment
            self._last_check[environment.id] = datetime.now()
            logger.info(f"Registered environment: {environment.name} ({environment.id})")
        except Exception as e:
            logger.error(f"Failed to register environment {environment.id}: {e}")
            raise DetectorError(f"Environment registration failed: {e}")
    
    def unregister_environment(self, environment_id: str) -> None:
        """Unregister an environment from monitoring."""
        if environment_id in self._environments:
            del self._environments[environment_id]
            del self._last_check[environment_id]
            logger.info(f"Unregistered environment: {environment_id}")
    
    async def detect_drift(self, source_env_id: str, target_env_id: str) -> DriftResult:
        """Detect configuration drift between two environments."""
        try:
            if source_env_id not in self._environments:
                raise DetectorError(f"Source environment {source_env_id} not registered")
            if target_env_id not in self._environments:
                raise DetectorError(f"Target environment {target_env_id} not registered")
            
            source_env = self._environments[source_env_id]
            target_env = self._environments[target_env_id]
            
            logger.info(f"Detecting drift: {source_env.name} -> {target_env.name}")
            
            # Simulate async configuration fetching
            source_config = await self._fetch_configuration(source_env)
            target_config = await self._fetch_configuration(target_env)
            
            drifts = self._compare_configurations(source_config, target_config, 
                                                source_env_id, target_env_id)
            
            self._last_check[source_env_id] = datetime.now()
            self._last_check[target_env_id] = datetime.now()
            
            result = DriftResult(
                environment_id=target_env_id,
                drift_count=len(drifts),
                drifts=drifts,
                timestamp=datetime.now(),
                success=True
            )
            
            if drifts:
                logger.warning(f"Found {len(drifts)} configuration drifts")
            else:
                logger.info("No configuration drift detected")
                
            return result
            
        except DetectorError:
            raise
        except Exception as e:
            logger.error(f"Drift detection failed: {e}")
            return DriftResult(
                environment_id=target_env_id,
                drift_count=0,
                drifts=[],
                timestamp=datetime.now(),
                success=False,
                error_message=str(e)
            )
    
    async def detect_all_drifts(self) -> List[DriftResult]:
        """Detect drift for all registered environment pairs."""
        results = []
        env_ids = list(self._environments.keys())
        
        tasks = []
        for i, source_id in enumerate(env_ids):
            for target_id in env_ids[i+1:]:
                task = self.detect_drift(source_id, target_id)
                tasks.append(task)
        
        if tasks:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            # Filter out exceptions and convert to DriftResult objects
            valid_results = []
            for result in results:
                if isinstance(result, Exception):
                    logger.error(f"Drift detection task failed: {result}")
                else:
                    valid_results.append(result)
            results = valid_results
        
        return results
    
    async def _fetch_configuration(self, environment: Environment) -> Dict[str, Any]:
        """Fetch configuration from an environment."""
        # Simulate async network call with delay
        await asyncio.sleep(0.1)
        
        # For now, return mock configuration based on environment
        return {
            "database_url": f"postgresql://db-{environment.name}.example.com:5432/app",
            "redis_url": f"redis://redis-{environment.name}.example.com:6379",
            "api_version": "v1.0.0" if environment.name == "production" else "v1.1.0",
            "debug_mode": environment.name != "production",
            "max_connections": 100 if environment.name == "production" else 50,
            "feature_flags": {
                "new_feature": environment.name in ["staging", "development"],
                "legacy_support": True
            }
        }
    
    def _compare_configurations(self, source_config: Dict[str, Any], 
                              target_config: Dict[str, Any],
                              source_env_id: str, target_env_id: str) -> List[ConfigurationDrift]:
        """Compare two configuration dictionaries and return drifts."""
        drifts = []
        all_keys = set(source_config.keys()) | set(target_config.keys())
        
        for key in all_keys:
            if key not in source_config:
                drift = ConfigurationDrift(
                    key=key,
                    source_value=None,
                    target_value=target_config[key],
                    source_environment=source_env_id,
                    target_environment=target_env_id,
                    drift_type="missing_in_source",
                    detected_at=datetime.now()
                )
                drifts.append(drift)
            elif key not in target_config:
                drift = ConfigurationDrift(
                    key=key,
                    source_value=source_config[key],
                    target_value=None,
                    source_environment=source_env_id,
                    target_environment=target_env_id,
                    drift_type="missing_in_target",
                    detected_at=datetime.now()
                )
                drifts.append(drift)
            elif source_config[key] != target_config[key]:
                drift = ConfigurationDrift(
                    key=key,
                    source_value=source_config[key],
                    target_value=target_config[key],
                    source_environment=source_env_id,
                    target_environment=target_env_id,
                    drift_type="value_mismatch",
                    detected_at=datetime.now()
                )
                drifts.append(drift)
        
        return drifts
    
    def get_environment_status(self) -> Dict[str, Dict[str, Any]]:
        """Get status information for all registered environments."""
        status = {}
        for env_id, env in self._environments.items():
            last_check = self._last_check.get(env_id)
            status[env_id] = {
                "name": env.name,
                "type": env.environment_type,
                "last_check": last_check.isoformat() if last_check else None,
                "is_stale": (
                    last_check and 
                    datetime.now() - last_check > timedelta(minutes=self.config.stale_threshold_minutes)
                ) if last_check else True
            }
        return status
    
    async def start_monitoring(self) -> None:
        """Start continuous drift monitoring."""
        if self._running:
            logger.warning("Monitoring is already running")
            return
        
        self._running = True
        logger.info("Started configuration drift monitoring")
        
        try:
            while self._running:
                await self._monitoring_cycle()
                await asyncio.sleep(self.config.check_interval_seconds)
        except asyncio.CancelledError:
            logger.info("Monitoring cancelled")
        except Exception as e:
            logger.error(f"Monitoring error: {e}")
        finally:
            self._running = False
    
    def stop_monitoring(self) -> None:
        """Stop continuous drift monitoring."""
        self._running = False
        logger.info("Stopped configuration drift monitoring")
    
    async def _monitoring_cycle(self) -> None:
        """Execute one monitoring cycle."""
        try:
            results = await self.detect_all_drifts()
            drift_count = sum(result.drift_count for result in results if result.success)
            
            if drift_count > 0:
                logger.warning(f"Monitoring cycle detected {drift_count} total drifts")
            else:
                logger.debug("Monitoring cycle completed - no drifts detected")
                
        except Exception as e:
            logger.error(f"Monitoring cycle failed: {e}")