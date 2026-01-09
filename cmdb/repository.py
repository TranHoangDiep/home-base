"""
CMDB Repository Layer
Abstract repository interface and JSON file implementation
"""
import json
import logging
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from pathlib import Path
from models.ci import ConfigurationItem

logger = logging.getLogger(__name__)


class CMDBRepository(ABC):
    """Abstract repository interface for CMDB data access"""
    
    @abstractmethod
    def get_all_cis(self) -> List[ConfigurationItem]:
        """Get all configuration items"""
        pass
    
    @abstractmethod
    def get_ci_by_id(self, ci_id: str) -> Optional[ConfigurationItem]:
        """Get a specific CI by ID"""
        pass
    
    @abstractmethod
    def filter_cis(self, **filters) -> List[ConfigurationItem]:
        """Filter CIs by criteria"""
        pass
    
    @abstractmethod
    def search_cis(self, query: str) -> List[ConfigurationItem]:
        """Search CIs by query string"""
        pass


class JSONFileRepository(CMDBRepository):
    """JSON file-based CMDB repository implementation"""
    
    def __init__(self, data_file: str = None):
        """
        Initialize repository with JSON data file
        
        Args:
            data_file: Path to JSON file containing CI data
        """
        if data_file is None:
            # Default to data/cmdb_data.json in the same directory as this file
            base_dir = Path(__file__).parent.parent
            data_file = base_dir / 'data' / 'cmdb_data.json'
        
        self.data_file = Path(data_file)
        self._cis: List[ConfigurationItem] = []
        self._load_data()
    
    def _load_data(self):
        """Load CI data from JSON file"""
        try:
            if not self.data_file.exists():
                logger.warning(f"CMDB data file not found: {self.data_file}")
                self._cis = []
                return
            
            with open(self.data_file, 'r') as f:
                data = json.load(f)
            
            # Parse CIs from JSON
            ci_list = data.get('configuration_items', [])
            self._cis = [ConfigurationItem.from_dict(ci_data) for ci_data in ci_list]
            
            logger.info(f"Loaded {len(self._cis)} configuration items from {self.data_file}")
            
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in CMDB data file: {e}")
            self._cis = []
        except Exception as e:
            logger.error(f"Error loading CMDB data: {e}", exc_info=True)
            self._cis = []
    
    def get_all_cis(self) -> List[ConfigurationItem]:
        """Get all configuration items"""
        return self._cis.copy()
    
    def get_ci_by_id(self, ci_id: str) -> Optional[ConfigurationItem]:
        """Get a specific CI by ID"""
        for ci in self._cis:
            if ci.ci_id == ci_id:
                return ci
        return None
    
    def filter_cis(self, **filters) -> List[ConfigurationItem]:
        """
        Filter CIs by criteria
        
        Supported filters:
            ci_type: CIType enum or string
            status: CIStatus enum or string
            environment: Environment enum or string
            owner_name: str (partial match)
            owner_department: str (partial match)
            criticality: Criticality enum or string
            location: str (partial match)
            monitoring_status: str
        """
        result = self._cis.copy()
        
        for key, value in filters.items():
            if value is None:
                continue
            
            if key == 'ci_type':
                result = [ci for ci in result if ci.ci_type.value == str(value).lower()]
            elif key == 'status':
                result = [ci for ci in result if ci.status.value == str(value).lower()]
            elif key == 'environment':
                result = [ci for ci in result if ci.environment.value == str(value).lower()]
            elif key == 'criticality':
                result = [ci for ci in result if ci.criticality.value == str(value).lower()]
            elif key == 'owner_name':
                result = [ci for ci in result if str(value).lower() in ci.owner_name.lower()]
            elif key == 'owner_department':
                result = [ci for ci in result if str(value).lower() in ci.owner_department.lower()]
            elif key == 'location':
                result = [ci for ci in result if str(value).lower() in ci.location.lower()]
            elif key == 'monitoring_status':
                result = [ci for ci in result if ci.monitoring_status == str(value).lower()]
        
        return result
    
    def search_cis(self, query: str) -> List[ConfigurationItem]:
        """
        Search CIs by query string
        Searches in: ci_name, hostname, ip_address, owner_name, business_service
        """
        if not query:
            return self._cis.copy()
        
        return [ci for ci in self._cis if ci.matches_search(query)]
    
    def reload(self):
        """Reload data from file (useful for hot-reload)"""
        self._load_data()
