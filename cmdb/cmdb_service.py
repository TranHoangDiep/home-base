"""
CMDB Service Layer
Business logic for CMDB operations and monitoring integration
"""
import logging
from typing import List, Optional, Dict, Any
from cmdb.repository import CMDBRepository, JSONFileRepository
from models.ci import ConfigurationItem, CIType, CIStatus, Environment, Criticality
from services.prometheus_client import PrometheusClient

logger = logging.getLogger(__name__)


class CMDBService:
    """CMDB service with business logic and monitoring integration"""
    
    def __init__(self, repository: CMDBRepository = None, prom_client: PrometheusClient = None):
        """
        Initialize CMDB service
        
        Args:
            repository: CMDB repository (defaults to JSON file repository)
            prom_client: Prometheus client for monitoring integration
        """
        self.repository = repository or JSONFileRepository()
        self.prom_client = prom_client or PrometheusClient()
    
    def get_all_cis(self, enrich_monitoring: bool = True) -> List[ConfigurationItem]:
        """
        Get all configuration items
        
        Args:
            enrich_monitoring: Whether to enrich with monitoring status
        """
        cis = self.repository.get_all_cis()
        
        if enrich_monitoring:
            self._enrich_monitoring_status(cis)
        
        return cis
    
    def get_ci_by_id(self, ci_id: str, enrich_monitoring: bool = True) -> Optional[ConfigurationItem]:
        """Get a specific CI by ID"""
        ci = self.repository.get_ci_by_id(ci_id)
        
        if ci and enrich_monitoring:
            self._enrich_monitoring_status([ci])
        
        return ci
    
    def filter_cis(self, enrich_monitoring: bool = True, **filters) -> List[ConfigurationItem]:
        """
        Filter CIs by criteria
        
        Supported filters:
            ci_type, status, environment, owner_name, owner_department,
            criticality, location, monitoring_status
        """
        cis = self.repository.filter_cis(**filters)
        
        if enrich_monitoring:
            self._enrich_monitoring_status(cis)
        
        return cis
    
    def search_cis(self, query: str, enrich_monitoring: bool = True) -> List[ConfigurationItem]:
        """Search CIs by query string"""
        cis = self.repository.search_cis(query)
        
        if enrich_monitoring:
            self._enrich_monitoring_status(cis)
        
        return cis
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get CMDB statistics"""
        all_cis = self.repository.get_all_cis()
        
        stats = {
            'total_cis': len(all_cis),
            'by_type': {},
            'by_status': {},
            'by_environment': {},
            'by_criticality': {},
            'monitoring': {
                'up': 0,
                'down': 0,
                'unknown': 0
            }
        }
        
        # Count by type
        for ci_type in CIType:
            count = sum(1 for ci in all_cis if ci.ci_type == ci_type)
            stats['by_type'][ci_type.value] = count
        
        # Count by status
        for status in CIStatus:
            count = sum(1 for ci in all_cis if ci.status == status)
            stats['by_status'][status.value] = count
        
        # Count by environment
        for env in Environment:
            count = sum(1 for ci in all_cis if ci.environment == env)
            stats['by_environment'][env.value] = count
        
        # Count by criticality
        for crit in Criticality:
            count = sum(1 for ci in all_cis if ci.criticality == crit)
            stats['by_criticality'][crit.value] = count
        
        # Count monitoring status
        for ci in all_cis:
            if ci.monitoring_status == 'up':
                stats['monitoring']['up'] += 1
            elif ci.monitoring_status == 'down':
                stats['monitoring']['down'] += 1
            else:
                stats['monitoring']['unknown'] += 1
        
        return stats
    
    def get_ci_relationships(self, ci_id: str) -> Dict[str, Any]:
        """
        Get CI relationships (parent, children, related)
        
        Returns:
            Dictionary with parent_ci, child_cis, and related_cis
        """
        ci = self.repository.get_ci_by_id(ci_id)
        if not ci:
            return {}
        
        all_cis = self.repository.get_all_cis()
        
        # Find parent
        parent = None
        if ci.parent_ci:
            parent = self.repository.get_ci_by_id(ci.parent_ci)
        
        # Find children (CIs that have this CI as parent)
        children = [c for c in all_cis if c.parent_ci == ci_id]
        
        # Find related (same business service or related application)
        related = [
            c for c in all_cis
            if c.ci_id != ci_id and (
                c.business_service == ci.business_service or
                c.related_application == ci.ci_name or
                ci.related_application == c.ci_name
            )
        ]
        
        return {
            'parent_ci': parent,
            'child_cis': children,
            'related_cis': related[:5]  # Limit to 5 related CIs
        }
    
    def _enrich_monitoring_status(self, cis: List[ConfigurationItem]):
        """
        Enrich CIs with current monitoring status from Prometheus
        Updates monitoring_status field in-place
        """
        try:
            # Query Prometheus for node_exporter up status
            promql = 'up{job="node_exporter"}'
            result = self.prom_client.query(promql)
            
            if not result['success']:
                logger.warning("Failed to fetch monitoring status from Prometheus")
                return
            
            # Build a map of instance -> status
            monitoring_map = {}
            for item in result['data']:
                instance = item['metric'].get('instance', '')
                is_up = int(float(item['value'][1])) == 1
                monitoring_map[instance] = 'up' if is_up else 'down'
            
            # Update CIs with monitoring status
            for ci in cis:
                if ci.hostname:
                    # Try to match by hostname or hostname:port
                    for instance in monitoring_map:
                        if ci.hostname in instance or instance.startswith(ci.hostname):
                            ci.monitoring_status = monitoring_map[instance]
                            break
                elif ci.ip_address:
                    # Try to match by IP address
                    for instance in monitoring_map:
                        if ci.ip_address in instance:
                            ci.monitoring_status = monitoring_map[instance]
                            break
        
        except Exception as e:
            logger.error(f"Error enriching monitoring status: {e}", exc_info=True)
