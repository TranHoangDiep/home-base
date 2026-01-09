"""
Models package for CMDB data structures
"""
from models.ci import (
    ConfigurationItem,
    CIType,
    CIStatus,
    Environment,
    Criticality
)

__all__ = [
    'ConfigurationItem',
    'CIType',
    'CIStatus',
    'Environment',
    'Criticality'
]
