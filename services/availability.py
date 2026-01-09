"""
Availability Metrics Service
Retrieves and analyzes node availability metrics from Prometheus
"""
import logging
from typing import Dict, List, Any
from datetime import datetime, timedelta
from services.prometheus_client import PrometheusClient
from config import Config

logger = logging.getLogger(__name__)


class AvailabilityService:
    """Service for node availability analysis"""
    
    def __init__(self, client: PrometheusClient = None):
        """
        Initialize Availability service
        
        Args:
            client: PrometheusClient instance (creates new one if not provided)
        """
        self.client = client or PrometheusClient()
    
    def get_node_status(self) -> Dict[str, Any]:
        """
        Get current up/down status for all nodes
        
        Returns:
            Dictionary containing:
            - nodes: List of nodes with their status
            - up_count: Number of nodes that are up
            - down_count: Number of nodes that are down
            - error: Error message if query failed
        """
        # PromQL: Check if node_exporter is up
        promql = 'up{job="node_exporter"}'
        
        result = self.client.query(promql)
        
        if not result['success']:
            return {
                'nodes': [],
                'up_count': 0,
                'down_count': 0,
                'error': result.get('error', 'Failed to fetch availability metrics')
            }
        
        nodes = []
        up_count = 0
        down_count = 0
        
        for item in result['data']:
            instance = item['metric'].get('instance', 'unknown')
            job = item['metric'].get('job', 'unknown')
            
            # Value is 1 for up, 0 for down
            is_up = int(float(item['value'][1])) == 1
            status = 'UP' if is_up else 'DOWN'
            
            node_data = {
                'instance': instance,
                'job': job,
                'status': status,
                'color': Config.get_status_color(status),
                'is_up': is_up
            }
            
            nodes.append(node_data)
            
            if is_up:
                up_count += 1
            else:
                down_count += 1
        
        # Sort: down nodes first, then by instance name
        nodes.sort(key=lambda x: (x['is_up'], x['instance']))
        
        return {
            'nodes': nodes,
            'up_count': up_count,
            'down_count': down_count,
            'total_nodes': len(nodes),
            'error': None
        }
    
    def get_uptime_percentage(self, hours: int = 24) -> Dict[str, Any]:
        """
        Calculate uptime percentage for each node over the specified period
        
        Args:
            hours: Number of hours to look back
            
        Returns:
            Dictionary with uptime percentage per node
        """
        end_time = datetime.now()
        start_time = end_time - timedelta(hours=hours)
        
        # PromQL: Average uptime over the period
        promql = 'avg_over_time(up{job="node_exporter"}[24h])'
        
        result = self.client.query(promql)
        
        if not result['success']:
            return {
                'success': False,
                'error': result.get('error', 'Failed to fetch uptime data')
            }
        
        uptime_data = []
        
        for item in result['data']:
            instance = item['metric'].get('instance', 'unknown')
            # Average value (0-1 range)
            avg_uptime = float(item['value'][1])
            uptime_percent = round(avg_uptime * 100, 2)
            
            # Classify uptime quality
            if uptime_percent >= 99.9:
                quality = 'EXCELLENT'
                color = 'status-ok'
            elif uptime_percent >= 99.0:
                quality = 'GOOD'
                color = 'status-ok'
            elif uptime_percent >= 95.0:
                quality = 'FAIR'
                color = 'status-warning'
            else:
                quality = 'POOR'
                color = 'status-critical'
            
            uptime_data.append({
                'instance': instance,
                'uptime_percent': uptime_percent,
                'quality': quality,
                'color': color,
                'period_hours': hours
            })
        
        # Sort by uptime percentage (ascending - worst first)
        uptime_data.sort(key=lambda x: x['uptime_percent'])
        
        return {
            'success': True,
            'uptime_data': uptime_data,
            'period_hours': hours
        }
    
    def get_node_info(self) -> Dict[str, Any]:
        """
        Get additional node information (OS, kernel version, etc.)
        
        Returns:
            Dictionary with node information
        """
        queries = {
            'os': 'node_uname_info',
            'boot_time': 'node_boot_time_seconds'
        }
        
        node_info = {}
        
        # Get OS info
        result = self.client.query(queries['os'])
        if result['success']:
            for item in result['data']:
                instance = item['metric'].get('instance', 'unknown')
                node_info[instance] = {
                    'instance': instance,
                    'nodename': item['metric'].get('nodename', 'unknown'),
                    'sysname': item['metric'].get('sysname', 'unknown'),
                    'release': item['metric'].get('release', 'unknown'),
                    'machine': item['metric'].get('machine', 'unknown')
                }
        
        # Get boot time and calculate uptime
        result = self.client.query(queries['boot_time'])
        if result['success']:
            current_time = datetime.now().timestamp()
            for item in result['data']:
                instance = item['metric'].get('instance', 'unknown')
                boot_time = float(item['value'][1])
                uptime_seconds = current_time - boot_time
                uptime_hours = round(uptime_seconds / 3600, 1)
                uptime_days = round(uptime_seconds / 86400, 1)
                
                if instance in node_info:
                    node_info[instance]['uptime_hours'] = uptime_hours
                    node_info[instance]['uptime_days'] = uptime_days
        
        return {
            'success': True,
            'node_info': list(node_info.values())
        }
