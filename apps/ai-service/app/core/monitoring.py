"""
Performance Monitoring and Metrics Collection

Comprehensive monitoring system for tracking application performance,
health metrics, and business KPIs.
"""

import asyncio
import logging
import time
import psutil
import json
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime, timedelta
from collections import defaultdict, deque
from dataclasses import dataclass, asdict
from enum import Enum
import threading

from app.config.settings_simple import settings

logger = logging.getLogger(__name__)

class MetricType(Enum):
    """Types of metrics collected"""
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    TIMER = "timer"

@dataclass
class MetricValue:
    """Individual metric value with metadata"""
    value: float
    timestamp: datetime
    labels: Dict[str, str]
    metric_type: MetricType

@dataclass
class HealthStatus:
    """Health check result"""
    service: str
    status: str  # healthy, unhealthy, degraded
    response_time: float
    timestamp: datetime
    details: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

@dataclass
class SystemMetrics:
    """System resource metrics"""
    cpu_percent: float
    memory_percent: float
    memory_used_mb: float
    memory_available_mb: float
    disk_usage_percent: float
    disk_free_gb: float
    network_bytes_sent: int
    network_bytes_recv: int
    process_count: int
    timestamp: datetime

@dataclass
class ApplicationMetrics:
    """Application-specific metrics"""
    active_users: int
    total_requests: int
    requests_per_minute: float
    avg_response_time: float
    error_rate: float
    ai_interactions: int
    websocket_connections: int
    cache_hit_rate: float
    timestamp: datetime

class MetricsCollector:
    """Centralized metrics collection and storage"""
    
    def __init__(self, retention_hours: int = 24):
        self.metrics: Dict[str, deque] = defaultdict(lambda: deque(maxlen=1000))
        self.counters: Dict[str, float] = defaultdict(float)
        self.gauges: Dict[str, float] = defaultdict(float)
        self.timers: Dict[str, deque] = defaultdict(lambda: deque(maxlen=100))
        self.retention_hours = retention_hours
        self._lock = threading.Lock()
        
        # Start cleanup task
        self._cleanup_task = None
        self._running = False
    
    def start(self):
        """Start the metrics collector"""
        self._running = True
        self._cleanup_task = asyncio.create_task(self._cleanup_old_metrics())
    
    async def stop(self):
        """Stop the metrics collector"""
        self._running = False
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass
    
    def increment_counter(self, name: str, value: float = 1.0, labels: Optional[Dict[str, str]] = None):
        """Increment a counter metric"""
        with self._lock:
            key = self._make_key(name, labels or {})
            self.counters[key] += value
            self._record_metric(name, value, MetricType.COUNTER, labels or {})
    
    def set_gauge(self, name: str, value: float, labels: Optional[Dict[str, str]] = None):
        """Set a gauge metric"""
        with self._lock:
            key = self._make_key(name, labels or {})
            self.gauges[key] = value
            self._record_metric(name, value, MetricType.GAUGE, labels or {})
    
    def record_timer(self, name: str, duration: float, labels: Optional[Dict[str, str]] = None):
        """Record a timer/duration metric"""
        with self._lock:
            key = self._make_key(name, labels or {})
            self.timers[key].append(duration)
            self._record_metric(name, duration, MetricType.TIMER, labels or {})
    
    def _record_metric(self, name: str, value: float, metric_type: MetricType, labels: Dict[str, str]):
        """Record a metric value"""
        metric = MetricValue(
            value=value,
            timestamp=datetime.now(),
            labels=labels,
            metric_type=metric_type
        )
        self.metrics[name].append(metric)
    
    def _make_key(self, name: str, labels: Dict[str, str]) -> str:
        """Create a unique key for metric with labels"""
        if not labels:
            return name
        
        label_str = ",".join(f"{k}={v}" for k, v in sorted(labels.items()))
        return f"{name}{{{label_str}}}"
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get a summary of all metrics"""
        with self._lock:
            return {
                "counters": dict(self.counters),
                "gauges": dict(self.gauges),
                "timers": {
                    name: {
                        "count": len(values),
                        "avg": sum(values) / len(values) if values else 0,
                        "min": min(values) if values else 0,
                        "max": max(values) if values else 0,
                        "p95": sorted(values)[int(len(values) * 0.95)] if values else 0
                    }
                    for name, values in self.timers.items()
                },
                "total_metrics": sum(len(deque_) for deque_ in self.metrics.values())
            }
    
    async def _cleanup_old_metrics(self):
        """Clean up old metrics periodically"""
        while self._running:
            try:
                cutoff_time = datetime.now() - timedelta(hours=self.retention_hours)
                
                with self._lock:
                    for metric_name, metric_deque in self.metrics.items():
                        # Remove old metrics
                        while metric_deque and metric_deque[0].timestamp < cutoff_time:
                            metric_deque.popleft()
                
                # Sleep for 1 hour before next cleanup
                await asyncio.sleep(3600)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error during metrics cleanup: {str(e)}")
                await asyncio.sleep(300)  # Wait 5 minutes on error

class PerformanceMonitor:
    """Monitor application and system performance"""
    
    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics_collector = metrics_collector
        self.health_checks: Dict[str, Callable] = {}
        self._monitoring_task = None
        self._running = False
        
        # Performance thresholds
        self.cpu_threshold = 80.0
        self.memory_threshold = 85.0
        self.response_time_threshold = 2.0
        self.error_rate_threshold = 5.0
    
    def start_monitoring(self, interval_seconds: int = 60):
        """Start performance monitoring"""
        self._running = True
        self._monitoring_task = asyncio.create_task(
            self._monitoring_loop(interval_seconds)
        )
    
    async def stop_monitoring(self):
        """Stop performance monitoring"""
        self._running = False
        if self._monitoring_task:
            self._monitoring_task.cancel()
            try:
                await self._monitoring_task
            except asyncio.CancelledError:
                pass
    
    def register_health_check(self, name: str, check_func: Callable):
        """Register a health check function"""
        self.health_checks[name] = check_func
    
    async def collect_system_metrics(self) -> SystemMetrics:
        """Collect system resource metrics"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            
            # Disk usage
            disk = psutil.disk_usage('/')
            
            # Network stats
            network = psutil.net_io_counters()
            
            # Process count
            process_count = len(psutil.pids())
            
            metrics = SystemMetrics(
                cpu_percent=cpu_percent,
                memory_percent=memory.percent,
                memory_used_mb=memory.used / (1024 * 1024),
                memory_available_mb=memory.available / (1024 * 1024),
                disk_usage_percent=disk.percent,
                disk_free_gb=disk.free / (1024 * 1024 * 1024),
                network_bytes_sent=network.bytes_sent,
                network_bytes_recv=network.bytes_recv,
                process_count=process_count,
                timestamp=datetime.now()
            )
            
            # Record metrics
            self.metrics_collector.set_gauge("system_cpu_percent", cpu_percent)
            self.metrics_collector.set_gauge("system_memory_percent", memory.percent)
            self.metrics_collector.set_gauge("system_disk_percent", disk.percent)
            self.metrics_collector.set_gauge("system_process_count", process_count)
            
            return metrics
            
        except Exception as e:
            logger.error(f"Failed to collect system metrics: {str(e)}")
            return SystemMetrics(
                cpu_percent=0, memory_percent=0, memory_used_mb=0,
                memory_available_mb=0, disk_usage_percent=0, disk_free_gb=0,
                network_bytes_sent=0, network_bytes_recv=0, process_count=0,
                timestamp=datetime.now()
            )
    
    async def collect_application_metrics(self) -> ApplicationMetrics:
        """Collect application-specific metrics"""
        try:
            # Get metrics from collector
            summary = self.metrics_collector.get_metrics_summary()
            
            # Calculate application metrics
            total_requests = summary["counters"].get("http_requests_total", 0)
            
            # Calculate requests per minute
            current_time = datetime.now()
            minute_ago = current_time - timedelta(minutes=1)
            
            # Get recent request metrics
            recent_requests = 0
            if "http_requests_total" in self.metrics_collector.metrics:
                for metric in self.metrics_collector.metrics["http_requests_total"]:
                    if metric.timestamp > minute_ago:
                        recent_requests += metric.value
            
            # Calculate error rate
            total_errors = summary["counters"].get("http_errors_total", 0)
            error_rate = (total_errors / total_requests * 100) if total_requests > 0 else 0
            
            # Get average response time
            avg_response_time = 0
            if "http_response_time" in summary["timers"]:
                avg_response_time = summary["timers"]["http_response_time"]["avg"]
            
            metrics = ApplicationMetrics(
                active_users=int(summary["gauges"].get("active_users", 0)),
                total_requests=int(total_requests),
                requests_per_minute=recent_requests,
                avg_response_time=avg_response_time,
                error_rate=error_rate,
                ai_interactions=int(summary["counters"].get("ai_interactions_total", 0)),
                websocket_connections=int(summary["gauges"].get("websocket_connections", 0)),
                cache_hit_rate=summary["gauges"].get("cache_hit_rate", 0),
                timestamp=datetime.now()
            )
            
            # Record derived metrics
            self.metrics_collector.set_gauge("app_requests_per_minute", recent_requests)
            self.metrics_collector.set_gauge("app_error_rate", error_rate)
            self.metrics_collector.set_gauge("app_avg_response_time", avg_response_time)
            
            return metrics
            
        except Exception as e:
            logger.error(f"Failed to collect application metrics: {str(e)}")
            return ApplicationMetrics(
                active_users=0, total_requests=0, requests_per_minute=0,
                avg_response_time=0, error_rate=0, ai_interactions=0,
                websocket_connections=0, cache_hit_rate=0,
                timestamp=datetime.now()
            )
    
    async def run_health_checks(self) -> List[HealthStatus]:
        """Run all registered health checks"""
        health_results = []
        
        for name, check_func in self.health_checks.items():
            start_time = time.time()
            try:
                # Run health check with timeout
                result = await asyncio.wait_for(check_func(), timeout=30.0)
                response_time = time.time() - start_time
                
                if isinstance(result, dict):
                    status = result.get("status", "healthy")
                    details = result.get("details", {})
                    error = result.get("error")
                else:
                    status = "healthy" if result else "unhealthy"
                    details = {}
                    error = None
                
                health_results.append(HealthStatus(
                    service=name,
                    status=status,
                    response_time=response_time,
                    timestamp=datetime.now(),
                    details=details,
                    error=error
                ))
                
                # Record health check metrics
                self.metrics_collector.set_gauge(
                    f"health_check_response_time",
                    response_time,
                    {"service": name}
                )
                self.metrics_collector.set_gauge(
                    f"health_check_status",
                    1.0 if status == "healthy" else 0.0,
                    {"service": name}
                )
                
            except asyncio.TimeoutError:
                response_time = time.time() - start_time
                health_results.append(HealthStatus(
                    service=name,
                    status="unhealthy",
                    response_time=response_time,
                    timestamp=datetime.now(),
                    error="Health check timeout"
                ))
                
            except Exception as e:
                response_time = time.time() - start_time
                health_results.append(HealthStatus(
                    service=name,
                    status="unhealthy",
                    response_time=response_time,
                    timestamp=datetime.now(),
                    error=str(e)
                ))
        
        return health_results
    
    async def check_performance_alerts(
        self, 
        system_metrics: SystemMetrics,
        app_metrics: ApplicationMetrics
    ) -> List[Dict[str, Any]]:
        """Check for performance alerts"""
        alerts = []
        
        # CPU alert
        if system_metrics.cpu_percent > self.cpu_threshold:
            alerts.append({
                "type": "cpu_high",
                "severity": "warning",
                "message": f"CPU usage is {system_metrics.cpu_percent:.1f}% (threshold: {self.cpu_threshold}%)",
                "value": system_metrics.cpu_percent,
                "threshold": self.cpu_threshold,
                "timestamp": datetime.now().isoformat()
            })
        
        # Memory alert
        if system_metrics.memory_percent > self.memory_threshold:
            alerts.append({
                "type": "memory_high",
                "severity": "warning",
                "message": f"Memory usage is {system_metrics.memory_percent:.1f}% (threshold: {self.memory_threshold}%)",
                "value": system_metrics.memory_percent,
                "threshold": self.memory_threshold,
                "timestamp": datetime.now().isoformat()
            })
        
        # Response time alert
        if app_metrics.avg_response_time > self.response_time_threshold:
            alerts.append({
                "type": "response_time_high",
                "severity": "warning",
                "message": f"Average response time is {app_metrics.avg_response_time:.2f}s (threshold: {self.response_time_threshold}s)",
                "value": app_metrics.avg_response_time,
                "threshold": self.response_time_threshold,
                "timestamp": datetime.now().isoformat()
            })
        
        # Error rate alert
        if app_metrics.error_rate > self.error_rate_threshold:
            alerts.append({
                "type": "error_rate_high",
                "severity": "critical",
                "message": f"Error rate is {app_metrics.error_rate:.1f}% (threshold: {self.error_rate_threshold}%)",
                "value": app_metrics.error_rate,
                "threshold": self.error_rate_threshold,
                "timestamp": datetime.now().isoformat()
            })
        
        return alerts
    
    async def _monitoring_loop(self, interval_seconds: int):
        """Main monitoring loop"""
        while self._running:
            try:
                # Collect metrics
                system_metrics = await self.collect_system_metrics()
                app_metrics = await self.collect_application_metrics()
                health_status = await self.run_health_checks()
                
                # Check for alerts
                alerts = await self.check_performance_alerts(system_metrics, app_metrics)
                
                # Log alerts
                for alert in alerts:
                    logger.warning(f"Performance Alert: {alert['message']}")
                
                # Log summary
                logger.info(
                    f"Monitoring Summary - CPU: {system_metrics.cpu_percent:.1f}%, "
                    f"Memory: {system_metrics.memory_percent:.1f}%, "
                    f"Requests/min: {app_metrics.requests_per_minute:.0f}, "
                    f"Error Rate: {app_metrics.error_rate:.2f}%"
                )
                
                await asyncio.sleep(interval_seconds)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in monitoring loop: {str(e)}")
                await asyncio.sleep(60)  # Wait 1 minute on error

class TimerContext:
    """Context manager for timing operations"""
    
    def __init__(self, metrics_collector: MetricsCollector, metric_name: str, labels: Optional[Dict[str, str]] = None):
        self.metrics_collector = metrics_collector
        self.metric_name = metric_name
        self.labels = labels or {}
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.start_time:
            duration = time.time() - self.start_time
            self.metrics_collector.record_timer(
                self.metric_name,
                duration,
                self.labels
            )

# Global instances
metrics_collector = MetricsCollector()
performance_monitor = PerformanceMonitor(metrics_collector)

# Helper functions
def timer(metric_name: str, labels: Optional[Dict[str, str]] = None) -> TimerContext:
    """Create a timer context manager"""
    return TimerContext(metrics_collector, metric_name, labels)

def increment_counter(name: str, value: float = 1.0, labels: Optional[Dict[str, str]] = None):
    """Increment a counter metric"""
    metrics_collector.increment_counter(name, value, labels)

def set_gauge(name: str, value: float, labels: Optional[Dict[str, str]] = None):
    """Set a gauge metric"""
    metrics_collector.set_gauge(name, value, labels)

def record_timer(name: str, duration: float, labels: Optional[Dict[str, str]] = None):
    """Record a timer metric"""
    metrics_collector.record_timer(name, duration, labels)

async def get_metrics_summary() -> Dict[str, Any]:
    """Get comprehensive metrics summary"""
    try:
        system_metrics = await performance_monitor.collect_system_metrics()
        app_metrics = await performance_monitor.collect_application_metrics()
        health_status = await performance_monitor.run_health_checks()
        metrics_summary = metrics_collector.get_metrics_summary()
        
        return {
            "timestamp": datetime.now().isoformat(),
            "system": asdict(system_metrics),
            "application": asdict(app_metrics),
            "health_checks": [asdict(status) for status in health_status],
            "metrics": metrics_summary,
            "overall_status": "healthy" if all(h.status == "healthy" for h in health_status) else "degraded"
        }
        
    except Exception as e:
        logger.error(f"Failed to get metrics summary: {str(e)}")
        return {
            "timestamp": datetime.now().isoformat(),
            "error": str(e),
            "overall_status": "unknown"
        }