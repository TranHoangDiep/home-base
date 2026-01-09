"""
Configuration Item (CI) Data Model
ITSM-aligned CMDB data model for device management
"""
from enum import Enum
from dataclasses import dataclass, field, asdict
from typing import Optional, Dict, Any
from datetime import datetime


class CIType(Enum):
    """Configuration Item Types"""
    SERVER = "server"
    VM = "vm"
    NETWORK = "network"
    STORAGE = "storage"
    ENDPOINT = "endpoint"
    APPLICATION = "application"


class CIStatus(Enum):
    """CI Lifecycle Status"""
    ACTIVE = "active"          # In production use, operational
    STANDBY = "standby"        # Ready but not actively used
    RETIRED = "retired"        # Decommissioned, historical record
    MAINTENANCE = "maintenance"  # Temporarily offline for updates


class Environment(Enum):
    """Environment Types"""
    PROD = "prod"
    UAT = "uat"
    DEV = "dev"
    DR = "dr"


class Criticality(Enum):
    """Business Criticality Levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class ConfigurationItem:
    """
    Configuration Item (CI) - ITSM-aligned data model
    Represents a managed device or component in the infrastructure
    """
    
    # === Common Fields (Mandatory for all CIs) ===
    ci_id: str
    ci_name: str
    ci_type: CIType
    status: CIStatus
    environment: Environment
    owner_name: str
    owner_department: str
    business_service: str
    location: str
    criticality: Criticality
    created_date: datetime
    last_updated: datetime
    
    # === Technical Fields (Infrastructure) ===
    hostname: Optional[str] = None
    ip_address: Optional[str] = None
    operating_system: Optional[str] = None
    cpu: Optional[str] = None
    memory: Optional[str] = None
    disk: Optional[str] = None
    virtualization: Optional[str] = None  # baremetal, vmware, cloud
    monitoring_status: Optional[str] = None  # up, down, unknown
    
    # === Relationship Fields ===
    parent_ci: Optional[str] = None  # CI ID of parent (e.g., VM -> Host)
    related_service: Optional[str] = None
    related_application: Optional[str] = None
    
    # === Additional Metadata ===
    notes: Optional[str] = None
    tags: list = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert CI to dictionary for JSON serialization"""
        data = asdict(self)
        
        # Convert enums to strings
        data['ci_type'] = self.ci_type.value
        data['status'] = self.status.value
        data['environment'] = self.environment.value
        data['criticality'] = self.criticality.value
        
        # Convert datetime to ISO format
        data['created_date'] = self.created_date.isoformat()
        data['last_updated'] = self.last_updated.isoformat()
        
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ConfigurationItem':
        """Create CI from dictionary (JSON deserialization)"""
        # Convert string enums back to enum types
        data['ci_type'] = CIType(data['ci_type'])
        data['status'] = CIStatus(data['status'])
        data['environment'] = Environment(data['environment'])
        data['criticality'] = Criticality(data['criticality'])
        
        # Convert ISO strings to datetime
        data['created_date'] = datetime.fromisoformat(data['created_date'])
        data['last_updated'] = datetime.fromisoformat(data['last_updated'])
        
        return cls(**data)
    
    def get_status_color(self) -> str:
        """Get CSS color class for status"""
        status_colors = {
            CIStatus.ACTIVE: 'status-ok',
            CIStatus.STANDBY: 'status-neutral',
            CIStatus.MAINTENANCE: 'status-warning',
            CIStatus.RETIRED: 'status-muted'
        }
        return status_colors.get(self.status, 'status-unknown')
    
    def get_monitoring_color(self) -> str:
        """Get CSS color class for monitoring status"""
        if self.monitoring_status == 'up':
            return 'status-ok'
        elif self.monitoring_status == 'down':
            return 'status-critical'
        else:
            return 'status-muted'
    
    def get_criticality_color(self) -> str:
        """Get CSS color class for criticality"""
        criticality_colors = {
            Criticality.LOW: 'status-ok',
            Criticality.MEDIUM: 'status-warning',
            Criticality.HIGH: 'status-critical'
        }
        return criticality_colors.get(self.criticality, 'status-unknown')
    
    def get_type_icon(self) -> str:
        """Get icon name for CI type"""
        type_icons = {
            CIType.SERVER: 'server',
            CIType.VM: 'cloud',
            CIType.NETWORK: 'network',
            CIType.STORAGE: 'database',
            CIType.ENDPOINT: 'monitor',
            CIType.APPLICATION: 'package'
        }
        return type_icons.get(self.ci_type, 'box')
    
    def matches_search(self, query: str) -> bool:
        """Check if CI matches search query"""
        query = query.lower()
        search_fields = [
            self.ci_name,
            self.hostname or '',
            self.ip_address or '',
            self.owner_name,
            self.business_service
        ]
        return any(query in field.lower() for field in search_fields)
