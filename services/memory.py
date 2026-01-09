"""
Memory Metrics Service
Retrieves and analyzes memory usage metrics from Prometheus
"""
import logging
from typing import Dict, List, Any
from datetime import datetime, timedelta
from services.prometheus_client import PrometheusClient
from config import Config

logger = logging.getLogger(__name__)


class MemoryService:
    """Service for memory metrics analysis"""
    
    def __init__(self, client: PrometheusClient = None):
        """
        Initialize Memory service
        
        Args:
            client: PrometheusClient instance (creates new one if not provided)
        """
        self.client = client or PrometheusClient()
    
    def get_memory_metrics(self) -> Dict[str, Any]:
        """
        Get memory usage metrics for all hosts
        
        Returns:
            Dictionary containing:
            - average_memory: Overall average memory usage percentage
            - hosts: List of hosts with their memory usage and status
            - high_memory_hosts: List of hosts exceeding warning threshold
            - error: Error message if query failed
        """
        # PromQL: Calculate memory usage percentage
        # (Total - Available) / Total * 100
        promql = '(1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)) * 100'
        
        result = self.client.query(promql)
        
        if not result['success']:
            return {
                'average_memory': 0,
                'hosts': [],
                'high_memory_hosts': [],
                'error': result.get('error', 'Failed to fetch memory metrics')
            }
        
        hosts = []
        total_memory = 0
        high_memory_hosts = []
        
        for item in result['data']:
            instance = item['metric'].get('instance', 'unknown')
            memory_value = float(item['value'][1])
            
            # Classify status based on thresholds
            status = Config.classify_status(
                memory_value,
                Config.MEMORY_WARNING_THRESHOLD,
                Config.MEMORY_CRITICAL_THRESHOLD
            )
            
            host_data = {
                'instance': instance,
                'memory_percent': round(memory_value, 2),
                'status': status,
                'color': Config.get_status_color(status)
            }
            
            hosts.append(host_data)
            total_memory += memory_value
            
            # Track hosts exceeding warning threshold
            if memory_value >= Config.MEMORY_WARNING_THRESHOLD:
                high_memory_hosts.append(host_data)
        
        # Calculate average
        average_memory = round(total_memory / len(hosts), 2) if hosts else 0
        
        # Sort high memory hosts by usage (descending)
        high_memory_hosts.sort(key=lambda x: x['memory_percent'], reverse=True)
        
        return {
            'average_memory': average_memory,
            'hosts': hosts,
            'high_memory_hosts': high_memory_hosts,
            'total_hosts': len(hosts),
            'error': None
        }
    
    def get_memory_details(self) -> Dict[str, Any]:
        """
        Get detailed memory breakdown for all hosts
        
        Returns:
            Dictionary with detailed memory statistics per host
        """
        queries = {
            'total': 'node_memory_MemTotal_bytes',
            'available': 'node_memory_MemAvailable_bytes',
            'used': 'node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes',
            'cached': 'node_memory_Cached_bytes',
            'buffers': 'node_memory_Buffers_bytes'
        }
        
        details = {}
        
        for metric_name, promql in queries.items():
            result = self.client.query(promql)
            
            if result['success']:
                for item in result['data']:
                    instance = item['metric'].get('instance', 'unknown')
                    value_bytes = float(item['value'][1])
                    value_gb = round(value_bytes / (1024**3), 2)
                    
                    if instance not in details:
                        details[instance] = {}
                    
                    details[instance][metric_name] = {
                        'bytes': value_bytes,
                        'gb': value_gb
                    }
        
        return {
            'success': True,
            'details': details
        }
