"""
Prometheus HTTP API Client
Handles all communication with Prometheus server
"""
import requests
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from config import Config

logger = logging.getLogger(__name__)


class PrometheusClient:
    """Base client for Prometheus HTTP API"""
    
    def __init__(self, base_url: str = None, timeout: int = None):
        """
        Initialize Prometheus client
        
        Args:
            base_url: Prometheus server URL (defaults to Config.PROMETHEUS_URL)
            timeout: Request timeout in seconds (defaults to Config.PROMETHEUS_TIMEOUT)
        """
        self.base_url = (base_url or Config.PROMETHEUS_URL).rstrip('/')
        self.timeout = timeout or Config.PROMETHEUS_TIMEOUT
        self.session = requests.Session()
        
    def query(self, promql: str, time: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Execute an instant query against Prometheus
        
        Args:
            promql: PromQL query string
            time: Optional timestamp for the query (defaults to now)
            
        Returns:
            Dictionary with query results or error information
            Format: {
                'success': bool,
                'data': list of {metric: dict, value: [timestamp, value]},
                'error': str (if success=False)
            }
        """
        url = f"{self.base_url}/api/v1/query"
        params = {'query': promql}
        
        if time:
            params['time'] = time.timestamp()
        
        try:
            logger.debug(f"Executing query: {promql}")
            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            
            result = response.json()
            
            if result.get('status') == 'success':
                return {
                    'success': True,
                    'data': result.get('data', {}).get('result', [])
                }
            else:
                error_msg = result.get('error', 'Unknown error')
                logger.error(f"Prometheus query failed: {error_msg}")
                return {
                    'success': False,
                    'data': [],
                    'error': error_msg
                }
                
        except requests.exceptions.Timeout:
            error_msg = f"Prometheus query timeout after {self.timeout}s"
            logger.error(error_msg)
            return {'success': False, 'data': [], 'error': error_msg}
            
        except requests.exceptions.ConnectionError:
            error_msg = f"Cannot connect to Prometheus at {self.base_url}"
            logger.error(error_msg)
            return {'success': False, 'data': [], 'error': error_msg}
            
        except Exception as e:
            error_msg = f"Unexpected error querying Prometheus: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return {'success': False, 'data': [], 'error': error_msg}
    
    def query_range(self, promql: str, start: datetime, end: datetime, step: str = '1m') -> Dict[str, Any]:
        """
        Execute a range query against Prometheus
        
        Args:
            promql: PromQL query string
            start: Start time for the range
            end: End time for the range
            step: Query resolution step (e.g., '1m', '5m', '1h')
            
        Returns:
            Dictionary with query results or error information
            Format: {
                'success': bool,
                'data': list of {metric: dict, values: [[timestamp, value], ...]},
                'error': str (if success=False)
            }
        """
        url = f"{self.base_url}/api/v1/query_range"
        params = {
            'query': promql,
            'start': start.timestamp(),
            'end': end.timestamp(),
            'step': step
        }
        
        try:
            logger.debug(f"Executing range query: {promql} from {start} to {end}")
            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            
            result = response.json()
            
            if result.get('status') == 'success':
                return {
                    'success': True,
                    'data': result.get('data', {}).get('result', [])
                }
            else:
                error_msg = result.get('error', 'Unknown error')
                logger.error(f"Prometheus range query failed: {error_msg}")
                return {
                    'success': False,
                    'data': [],
                    'error': error_msg
                }
                
        except requests.exceptions.Timeout:
            error_msg = f"Prometheus range query timeout after {self.timeout}s"
            logger.error(error_msg)
            return {'success': False, 'data': [], 'error': error_msg}
            
        except requests.exceptions.ConnectionError:
            error_msg = f"Cannot connect to Prometheus at {self.base_url}"
            logger.error(error_msg)
            return {'success': False, 'data': [], 'error': error_msg}
            
        except Exception as e:
            error_msg = f"Unexpected error in range query: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return {'success': False, 'data': [], 'error': error_msg}
    
    def health_check(self) -> bool:
        """
        Check if Prometheus is reachable
        
        Returns:
            True if Prometheus is healthy, False otherwise
        """
        try:
            url = f"{self.base_url}/-/healthy"
            response = self.session.get(url, timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Prometheus health check failed: {e}")
            return False
