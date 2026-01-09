"""
CPU Metrics Service
Retrieves and analyzes CPU usage metrics from Prometheus
"""
import logging
from typing import Dict, List, Any
from datetime import datetime, timedelta
from services.prometheus_client import PrometheusClient
from config import Config

logger = logging.getLogger(__name__)


class CPUService:
    """Service for CPU metrics analysis"""
    
    def __init__(self, client: PrometheusClient = None):
        """
        Initialize CPU service
        
        Args:
            client: PrometheusClient instance (creates new one if not provided)
        """
        self.client = client or PrometheusClient()
    
    def get_cpu_metrics(self) -> Dict[str, Any]:
        """
        Get CPU usage metrics for all hosts
        
        Returns:
            Dictionary containing:
            - average_cpu: Overall average CPU usage percentage
            - hosts: List of hosts with their CPU usage and status
            - high_cpu_hosts: List of hosts exceeding warning threshold
            - error: Error message if query failed
        """
        # PromQL: Calculate CPU usage (100 - idle percentage)
        # Using 5m rate for current snapshot
        promql = '100 - (avg by(instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)'
        
        result = self.client.query(promql)
        
        if not result['success']:
            return {
                'average_cpu': 0,
                'hosts': [],
                'high_cpu_hosts': [],
                'error': result.get('error', 'Failed to fetch CPU metrics')
            }
        
        hosts = []
        total_cpu = 0
        high_cpu_hosts = []
        
        for item in result['data']:
            instance = item['metric'].get('instance', 'unknown')
            # Value is [timestamp, value_string]
            cpu_value = float(item['value'][1])
            
            # Classify status based on thresholds
            status = Config.classify_status(
                cpu_value,
                Config.CPU_WARNING_THRESHOLD,
                Config.CPU_CRITICAL_THRESHOLD
            )
            
            host_data = {
                'instance': instance,
                'cpu_percent': round(cpu_value, 2),
                'status': status,
                'color': Config.get_status_color(status)
            }
            
            hosts.append(host_data)
            total_cpu += cpu_value
            
            # Track hosts exceeding warning threshold
            if cpu_value >= Config.CPU_WARNING_THRESHOLD:
                high_cpu_hosts.append(host_data)
        
        # Calculate average
        average_cpu = round(total_cpu / len(hosts), 2) if hosts else 0
        
        # Sort high CPU hosts by usage (descending)
        high_cpu_hosts.sort(key=lambda x: x['cpu_percent'], reverse=True)
        
        return {
            'average_cpu': average_cpu,
            'hosts': hosts,
            'high_cpu_hosts': high_cpu_hosts,
            'total_hosts': len(hosts),
            'error': None
        }
    
    def get_cpu_trend(self, hours: int = 24) -> Dict[str, Any]:
        """
        Get CPU usage trend over time
        
        Args:
            hours: Number of hours to look back
            
        Returns:
            Dictionary containing trend data for each host
        """
        end_time = datetime.now()
        start_time = end_time - timedelta(hours=hours)
        
        # PromQL for CPU trend
        promql = '100 - (avg by(instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)'
        
        result = self.client.query_range(promql, start_time, end_time, step='5m')
        
        if not result['success']:
            return {
                'success': False,
                'error': result.get('error', 'Failed to fetch CPU trend')
            }
        
        trends = {}
        for item in result['data']:
            instance = item['metric'].get('instance', 'unknown')
            values = item.get('values', [])
            
            # Calculate average over the period
            if values:
                avg_value = sum(float(v[1]) for v in values) / len(values)
                trends[instance] = {
                    'average': round(avg_value, 2),
                    'data_points': len(values)
                }
        
        return {
            'success': True,
            'trends': trends,
            'period_hours': hours
        }
