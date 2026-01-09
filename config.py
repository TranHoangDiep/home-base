"""
Configuration management for Daily System Health Report
"""
import os
from typing import Dict, Any


class Config:
    """Application configuration with environment variable support"""
    
    # Prometheus Configuration
    PROMETHEUS_URL = os.getenv('PROMETHEUS_URL', 'http://localhost:9090')
    PROMETHEUS_TIMEOUT = int(os.getenv('PROMETHEUS_TIMEOUT', '30'))
    
    # Metric Thresholds (percentage)
    CPU_WARNING_THRESHOLD = float(os.getenv('CPU_WARNING_THRESHOLD', '80'))
    CPU_CRITICAL_THRESHOLD = float(os.getenv('CPU_CRITICAL_THRESHOLD', '90'))
    
    MEMORY_WARNING_THRESHOLD = float(os.getenv('MEMORY_WARNING_THRESHOLD', '85'))
    MEMORY_CRITICAL_THRESHOLD = float(os.getenv('MEMORY_CRITICAL_THRESHOLD', '95'))
    
    DISK_WARNING_THRESHOLD = float(os.getenv('DISK_WARNING_THRESHOLD', '90'))
    DISK_CRITICAL_THRESHOLD = float(os.getenv('DISK_CRITICAL_THRESHOLD', '95'))
    
    # Time ranges for queries
    QUERY_RANGE_HOURS = int(os.getenv('QUERY_RANGE_HOURS', '24'))
    
    # Cache settings (optional daily caching)
    ENABLE_CACHE = os.getenv('ENABLE_CACHE', 'false').lower() == 'true'
    CACHE_TTL_SECONDS = int(os.getenv('CACHE_TTL_SECONDS', '300'))  # 5 minutes default
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('DEBUG', 'false').lower() == 'true'
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', '5000'))
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    @staticmethod
    def classify_status(value: float, warning_threshold: float, critical_threshold: float) -> str:
        """
        Classify a metric value into OK, WARNING, or CRITICAL status
        
        Args:
            value: The metric value (percentage)
            warning_threshold: Warning threshold percentage
            critical_threshold: Critical threshold percentage
            
        Returns:
            Status string: 'OK', 'WARNING', or 'CRITICAL'
        """
        if value >= critical_threshold:
            return 'CRITICAL'
        elif value >= warning_threshold:
            return 'WARNING'
        else:
            return 'OK'
    
    @staticmethod
    def get_status_color(status: str) -> str:
        """
        Get the color code for a status
        
        Args:
            status: Status string ('OK', 'WARNING', 'CRITICAL')
            
        Returns:
            CSS color class name
        """
        colors = {
            'OK': 'status-ok',
            'WARNING': 'status-warning',
            'CRITICAL': 'status-critical',
            'DOWN': 'status-critical',
            'UP': 'status-ok'
        }
        return colors.get(status, 'status-unknown')
