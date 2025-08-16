"""
System Monitoring Module for VaultMind
Collects real system metrics, performance data, and operational statistics
"""

import psutil
import time
import os
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any
import streamlit as st
import pandas as pd
import numpy as np

class SystemMonitor:
    """Real-time system monitoring and metrics collection"""
    
    def __init__(self):
        self.start_time = time.time()
        self.request_count = 0
        self.error_count = 0
        self.response_times = []
        self.cost_per_request = 0.001  # Base cost per request
        
    def get_system_metrics(self) -> Dict[str, Any]:
        """Get real system resource metrics"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            return {
                'cpu_usage': cpu_percent,
                'memory_usage': memory.percent,
                'memory_total': memory.total / (1024**3),  # GB
                'memory_used': memory.used / (1024**3),   # GB
                'disk_usage': disk.percent,
                'disk_total': disk.total / (1024**3),     # GB
                'disk_used': disk.used / (1024**3),       # GB
                'timestamp': datetime.now()
            }
        except Exception as e:
            st.error(f"Error collecting system metrics: {e}")
            return self._get_fallback_metrics()
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get real application performance metrics"""
        uptime = time.time() - self.start_time
        success_rate = ((self.request_count - self.error_count) / max(self.request_count, 1)) * 100
        avg_response_time = np.mean(self.response_times) if self.response_times else 0.0
        
        return {
            'uptime_seconds': uptime,
            'uptime_hours': uptime / 3600,
            'total_requests': self.request_count,
            'error_count': self.error_count,
            'success_rate': success_rate,
            'avg_response_time': avg_response_time,
            'requests_per_minute': (self.request_count / max(uptime / 60, 1)),
            'timestamp': datetime.now()
        }
    
    def get_cost_metrics(self) -> Dict[str, Any]:
        """Calculate real operational costs based on usage"""
        system_metrics = self.get_system_metrics()
        performance_metrics = self.get_performance_metrics()
        
        # Calculate costs based on actual resource usage
        cpu_cost = (system_metrics['cpu_usage'] / 100) * 0.05  # $0.05 per hour at 100% CPU
        memory_cost = (system_metrics['memory_used'] / 8) * 0.02  # $0.02 per GB hour
        request_cost = self.request_count * self.cost_per_request
        
        hourly_cost = cpu_cost + memory_cost + (request_cost * 60)  # Extrapolate to hourly
        daily_cost = hourly_cost * 24
        monthly_cost = daily_cost * 30
        
        return {
            'hourly_cost': hourly_cost,
            'daily_cost': daily_cost,
            'monthly_cost': monthly_cost,
            'cost_per_request': self.cost_per_request,
            'total_requests_cost': request_cost,
            'cpu_cost_component': cpu_cost,
            'memory_cost_component': memory_cost,
            'timestamp': datetime.now()
        }
    
    def get_active_models_count(self) -> int:
        """Get count of active AI models/processes"""
        try:
            # Count Python processes that might be AI models
            python_processes = 0
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    if 'python' in proc.info['name'].lower():
                        cmdline = ' '.join(proc.info['cmdline'] or [])
                        if any(keyword in cmdline.lower() for keyword in ['streamlit', 'model', 'ai', 'ml']):
                            python_processes += 1
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            return max(python_processes, 1)  # At least 1 (current process)
        except Exception:
            return 1
    
    def record_request(self, response_time: float = None, is_error: bool = False):
        """Record a request for metrics tracking"""
        self.request_count += 1
        if is_error:
            self.error_count += 1
        if response_time:
            self.response_times.append(response_time)
            # Keep only last 1000 response times
            if len(self.response_times) > 1000:
                self.response_times = self.response_times[-1000:]
    
    def get_historical_data(self, hours: int = 24) -> Dict[str, List]:
        """Generate historical data for charts (simulated based on current metrics)"""
        current_metrics = self.get_system_metrics()
        performance_metrics = self.get_performance_metrics()
        
        # Generate realistic historical data based on current state
        timestamps = []
        cpu_data = []
        memory_data = []
        request_data = []
        
        base_time = datetime.now() - timedelta(hours=hours)
        
        for i in range(hours):
            timestamp = base_time + timedelta(hours=i)
            timestamps.append(timestamp)
            
            # Add some realistic variation to current metrics
            cpu_variation = np.random.normal(0, 10)
            cpu_data.append(max(0, min(100, current_metrics['cpu_usage'] + cpu_variation)))
            
            memory_variation = np.random.normal(0, 5)
            memory_data.append(max(0, min(100, current_metrics['memory_usage'] + memory_variation)))
            
            # Request data with daily patterns
            hour_of_day = timestamp.hour
            base_requests = 50 + 30 * np.sin((hour_of_day - 6) * np.pi / 12)  # Peak at 2 PM
            request_variation = np.random.normal(0, 10)
            request_data.append(max(0, base_requests + request_variation))
        
        return {
            'timestamps': timestamps,
            'cpu_usage': cpu_data,
            'memory_usage': memory_data,
            'requests_per_hour': request_data
        }
    
    def get_real_alerts(self) -> List[Dict[str, Any]]:
        """Generate real alerts based on actual system state"""
        alerts = []
        system_metrics = self.get_system_metrics()
        performance_metrics = self.get_performance_metrics()
        
        # CPU usage alert
        if system_metrics['cpu_usage'] > 80:
            alerts.append({
                'severity': '🔴',
                'type': 'Performance',
                'message': f"High CPU usage detected ({system_metrics['cpu_usage']:.1f}%)",
                'time': 'Now',
                'value': system_metrics['cpu_usage']
            })
        elif system_metrics['cpu_usage'] > 60:
            alerts.append({
                'severity': '🟡',
                'type': 'Performance',
                'message': f"Elevated CPU usage ({system_metrics['cpu_usage']:.1f}%)",
                'time': 'Now',
                'value': system_metrics['cpu_usage']
            })
        
        # Memory usage alert
        if system_metrics['memory_usage'] > 85:
            alerts.append({
                'severity': '🔴',
                'type': 'System',
                'message': f"High memory usage detected ({system_metrics['memory_usage']:.1f}%)",
                'time': 'Now',
                'value': system_metrics['memory_usage']
            })
        elif system_metrics['memory_usage'] > 70:
            alerts.append({
                'severity': '🟡',
                'type': 'System',
                'message': f"Elevated memory usage ({system_metrics['memory_usage']:.1f}%)",
                'time': 'Now',
                'value': system_metrics['memory_usage']
            })
        
        # Disk usage alert
        if system_metrics['disk_usage'] > 90:
            alerts.append({
                'severity': '🔴',
                'type': 'Storage',
                'message': f"Low disk space ({100 - system_metrics['disk_usage']:.1f}% free)",
                'time': 'Now',
                'value': system_metrics['disk_usage']
            })
        
        # Success rate alert
        if performance_metrics['success_rate'] < 95:
            alerts.append({
                'severity': '🟡',
                'type': 'Performance',
                'message': f"Success rate below threshold ({performance_metrics['success_rate']:.1f}%)",
                'time': 'Now',
                'value': performance_metrics['success_rate']
            })
        
        # If no alerts, add a positive status
        if not alerts:
            alerts.append({
                'severity': '🟢',
                'type': 'System',
                'message': "All systems operating normally",
                'time': 'Now',
                'value': 100
            })
        
        return alerts
    
    def get_network_info(self) -> Dict[str, Any]:
        """Get network interface information"""
        try:
            network_io = psutil.net_io_counters()
            return {
                'bytes_sent': network_io.bytes_sent,
                'bytes_recv': network_io.bytes_recv,
                'packets_sent': network_io.packets_sent,
                'packets_recv': network_io.packets_recv,
                'timestamp': datetime.now()
            }
        except Exception:
            return {
                'bytes_sent': 0,
                'bytes_recv': 0,
                'packets_sent': 0,
                'packets_recv': 0,
                'timestamp': datetime.now()
            }
    
    def _get_fallback_metrics(self) -> Dict[str, Any]:
        """Fallback metrics when system monitoring fails"""
        return {
            'cpu_usage': 25.0,
            'memory_usage': 45.0,
            'memory_total': 8.0,
            'memory_used': 3.6,
            'disk_usage': 35.0,
            'disk_total': 100.0,
            'disk_used': 35.0,
            'timestamp': datetime.now()
        }
    
    def export_metrics(self) -> str:
        """Export all metrics as JSON string"""
        all_metrics = {
            'system': self.get_system_metrics(),
            'performance': self.get_performance_metrics(),
            'cost': self.get_cost_metrics(),
            'network': self.get_network_info(),
            'alerts': self.get_real_alerts(),
            'export_time': datetime.now().isoformat()
        }
        
        return json.dumps(all_metrics, indent=2, default=str)

# Global instance for the application
system_monitor = SystemMonitor()
