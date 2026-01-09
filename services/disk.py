"""
Disk Metrics Service
Retrieves and analyzes disk usage metrics from Prometheus
"""
import logging
from typing import Dict, List, Any
from services.prometheus_client import PrometheusClient
from config import Config

logger = logging.getLogger(__name__)


class DiskService:
    """Service for disk metrics analysis"""
    
    def __init__(self, client: PrometheusClient = None):
        """
        Initialize Disk service
        
        Args:
            client: PrometheusClient instance (creates new one if not provided)
        """
        self.client = client or PrometheusClient()
    
    def get_disk_metrics(self) -> Dict[str, Any]:
        """
        Get disk usage metrics for all hosts and mountpoints
        Excludes tmpfs, devtmpfs, and overlay filesystems
        
        Returns:
            Dictionary containing:
            - all_disks: List of all disks with usage and status
            - high_disk_usage: List of disks exceeding warning threshold
            - critical_disks: List of disks in critical state
            - error: Error message if query failed
        """
        # PromQL: Calculate disk usage percentage, excluding temporary filesystems
        promql = '''
        (node_filesystem_size_bytes{fstype!~"tmpfs|devtmpfs|overlay"} - 
         node_filesystem_avail_bytes{fstype!~"tmpfs|devtmpfs|overlay"}) / 
        node_filesystem_size_bytes{fstype!~"tmpfs|devtmpfs|overlay"} * 100
        '''
        
        result = self.client.query(promql)
        
        if not result['success']:
            return {
                'all_disks': [],
                'high_disk_usage': [],
                'critical_disks': [],
                'error': result.get('error', 'Failed to fetch disk metrics')
            }
        
        all_disks = []
        high_disk_usage = []
        critical_disks = []
        
        for item in result['data']:
            metric = item['metric']
            instance = metric.get('instance', 'unknown')
            mountpoint = metric.get('mountpoint', 'unknown')
            device = metric.get('device', 'unknown')
            fstype = metric.get('fstype', 'unknown')
            
            disk_value = float(item['value'][1])
            
            # Classify status based on thresholds
            status = Config.classify_status(
                disk_value,
                Config.DISK_WARNING_THRESHOLD,
                Config.DISK_CRITICAL_THRESHOLD
            )
            
            disk_data = {
                'instance': instance,
                'mountpoint': mountpoint,
                'device': device,
                'fstype': fstype,
                'disk_percent': round(disk_value, 2),
                'status': status,
                'color': Config.get_status_color(status)
            }
            
            all_disks.append(disk_data)
            
            # Track disks exceeding warning threshold
            if disk_value >= Config.DISK_WARNING_THRESHOLD:
                high_disk_usage.append(disk_data)
                
                # Track critical disks separately
                if status == 'CRITICAL':
                    critical_disks.append(disk_data)
        
        # Sort by usage (descending)
        all_disks.sort(key=lambda x: x['disk_percent'], reverse=True)
        high_disk_usage.sort(key=lambda x: x['disk_percent'], reverse=True)
        critical_disks.sort(key=lambda x: x['disk_percent'], reverse=True)
        
        return {
            'all_disks': all_disks,
            'high_disk_usage': high_disk_usage,
            'critical_disks': critical_disks,
            'total_disks': len(all_disks),
            'error': None
        }
    
    def get_disk_capacity(self) -> Dict[str, Any]:
        """
        Get total disk capacity information
        
        Returns:
            Dictionary with capacity details per disk
        """
        queries = {
            'size': 'node_filesystem_size_bytes{fstype!~"tmpfs|devtmpfs|overlay"}',
            'available': 'node_filesystem_avail_bytes{fstype!~"tmpfs|devtmpfs|overlay"}',
            'used': 'node_filesystem_size_bytes{fstype!~"tmpfs|devtmpfs|overlay"} - node_filesystem_avail_bytes{fstype!~"tmpfs|devtmpfs|overlay"}'
        }
        
        capacity_data = {}
        
        for metric_name, promql in queries.items():
            result = self.client.query(promql)
            
            if result['success']:
                for item in result['data']:
                    metric = item['metric']
                    instance = metric.get('instance', 'unknown')
                    mountpoint = metric.get('mountpoint', 'unknown')
                    key = f"{instance}:{mountpoint}"
                    
                    value_bytes = float(item['value'][1])
                    value_gb = round(value_bytes / (1024**3), 2)
                    
                    if key not in capacity_data:
                        capacity_data[key] = {
                            'instance': instance,
                            'mountpoint': mountpoint
                        }
                    
                    capacity_data[key][metric_name] = {
                        'bytes': value_bytes,
                        'gb': value_gb
                    }
        
        return {
            'success': True,
            'capacity': list(capacity_data.values())
        }
