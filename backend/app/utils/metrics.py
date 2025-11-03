from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from collections import defaultdict
import json
import redis
from app.config import settings
from app.utils.logger import logger


@dataclass
class MetricPoint:
    """Single metric data point."""
    timestamp: datetime
    model_name: str
    task_type: str
    latency_ms: float
    tokens_used: int
    cost: float
    success: bool
    
    def to_dict(self) -> dict:
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: dict) -> 'MetricPoint':
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)


class MetricsTracker:
    """
    Track and aggregate performance metrics.
    Stores metrics in Redis with time-based expiration.
    """
    
    def __init__(self):
        try:
            self.redis_client = redis.Redis(
                host=settings.redis_host,
                port=settings.redis_port,
                db=settings.redis_db,
                decode_responses=True
            )
            self.redis_client.ping()
            logger.info("Metrics tracker initialized with Redis")
        except Exception as e:
            logger.warning(f"Redis unavailable for metrics: {e}. Using in-memory storage.")
            self.redis_client = None
            self._memory_metrics: List[MetricPoint] = []
    
    def record_request(
        self,
        model_name: str,
        task_type: str,
        latency_ms: float,
        tokens_used: int,
        cost: float,
        success: bool = True
    ) -> None:
        """Record a model request metric."""
        metric = MetricPoint(
            timestamp=datetime.now(),
            model_name=model_name,
            task_type=task_type,
            latency_ms=latency_ms,
            tokens_used=tokens_used,
            cost=cost,
            success=success
        )
        
        if self.redis_client:
            try:
                # Store in sorted set by timestamp
                score = metric.timestamp.timestamp()
                value = json.dumps(metric.to_dict())
                self.redis_client.zadd('metrics:requests', {value: score})
                
                # Keep only last 24 hours
                cutoff = (datetime.now() - timedelta(hours=24)).timestamp()
                self.redis_client.zremrangebyscore('metrics:requests', 0, cutoff)
                
                # Update counters
                self._update_counters(metric)
                
            except Exception as e:
                logger.error(f"Failed to record metric: {e}")
        else:
            # In-memory fallback
            self._memory_metrics.append(metric)
            # Keep only last 1000 metrics
            if len(self._memory_metrics) > 1000:
                self._memory_metrics = self._memory_metrics[-1000:]
    
    def _update_counters(self, metric: MetricPoint) -> None:
        """Update aggregated counters."""
        if not self.redis_client:
            return
        
        try:
            # Total requests
            self.redis_client.incr('metrics:total_requests')
            
            # Per-model counters
            self.redis_client.hincrby('metrics:model_requests', metric.model_name, 1)
            self.redis_client.hincrbyfloat('metrics:model_tokens', metric.model_name, metric.tokens_used)
            self.redis_client.hincrbyfloat('metrics:model_costs', metric.model_name, metric.cost)
            
            # Per-task counters
            self.redis_client.hincrby('metrics:task_requests', metric.task_type, 1)
            
        except Exception as e:
            logger.error(f"Failed to update counters: {e}")
    
    def get_recent_metrics(self, hours: int = 24) -> List[MetricPoint]:
        """Get metrics from the last N hours."""
        if self.redis_client:
            try:
                cutoff = (datetime.now() - timedelta(hours=hours)).timestamp()
                now = datetime.now().timestamp()
                
                results = self.redis_client.zrangebyscore(
                    'metrics:requests', 
                    cutoff, 
                    now
                )
                
                return [
                    MetricPoint.from_dict(json.loads(r))
                    for r in results
                ]
            except Exception as e:
                logger.error(f"Failed to get metrics: {e}")
                return []
        else:
            # In-memory fallback
            cutoff = datetime.now() - timedelta(hours=hours)
            return [m for m in self._memory_metrics if m.timestamp > cutoff]
    
    def get_summary_stats(self) -> Dict:
        """Get aggregated statistics."""
        metrics = self.get_recent_metrics(hours=24)
        
        if not metrics:
            return {
                "total_requests": 0,
                "total_tokens": 0,
                "total_cost": 0.0,
                "avg_latency_ms": 0.0,
                "success_rate": 0.0,
                "models": {},
                "tasks": {}
            }
        
        # Aggregate by model
        model_stats = defaultdict(lambda: {
            "requests": 0,
            "tokens": 0,
            "cost": 0.0,
            "latency_sum": 0.0
        })
        
        # Aggregate by task
        task_stats = defaultdict(lambda: {"requests": 0})
        
        total_latency = 0.0
        success_count = 0
        
        for m in metrics:
            model_stats[m.model_name]["requests"] += 1
            model_stats[m.model_name]["tokens"] += m.tokens_used
            model_stats[m.model_name]["cost"] += m.cost
            model_stats[m.model_name]["latency_sum"] += m.latency_ms
            
            task_stats[m.task_type]["requests"] += 1
            
            total_latency += m.latency_ms
            if m.success:
                success_count += 1
        
        # Calculate averages
        for model in model_stats.values():
            model["avg_latency_ms"] = model["latency_sum"] / model["requests"]
            del model["latency_sum"]
        
        return {
            "total_requests": len(metrics),
            "total_tokens": sum(m.tokens_used for m in metrics),
            "total_cost": sum(m.cost for m in metrics),
            "avg_latency_ms": total_latency / len(metrics),
            "success_rate": success_count / len(metrics) if metrics else 0.0,
            "models": dict(model_stats),
            "tasks": dict(task_stats),
            "timeframe_hours": 24
        }
    
    def get_timeseries_data(self, hours: int = 24, interval_minutes: int = 60) -> Dict:
        """Get time-series data for charts."""
        metrics = self.get_recent_metrics(hours=hours)
        
        if not metrics:
            return {"timestamps": [], "latency": [], "tokens": [], "requests": []}
        
        # Group by time intervals
        interval_data = defaultdict(lambda: {
            "latency_sum": 0.0,
            "latency_count": 0,
            "tokens": 0,
            "requests": 0
        })
        
        for m in metrics:
            # Round to interval
            interval_start = m.timestamp.replace(
                minute=(m.timestamp.minute // interval_minutes) * interval_minutes,
                second=0,
                microsecond=0
            )
            
            interval_data[interval_start]["latency_sum"] += m.latency_ms
            interval_data[interval_start]["latency_count"] += 1
            interval_data[interval_start]["tokens"] += m.tokens_used
            interval_data[interval_start]["requests"] += 1
        
        # Sort by timestamp
        sorted_data = sorted(interval_data.items())
        
        return {
            "timestamps": [t.isoformat() for t, _ in sorted_data],
            "latency": [
                d["latency_sum"] / d["latency_count"] 
                for _, d in sorted_data
            ],
            "tokens": [d["tokens"] for _, d in sorted_data],
            "requests": [d["requests"] for _, d in sorted_data]
        }


# Global metrics tracker
metrics_tracker = MetricsTracker()