"""
CMDB Routes
Web routes for CMDB device management
"""
import logging
from flask import Blueprint, render_template, jsonify, request
from cmdb import CMDBService
from models.ci import CIType, CIStatus, Environment, Criticality

logger = logging.getLogger(__name__)

# Create Blueprint
cmdb_bp = Blueprint('cmdb', __name__, url_prefix='/cmdb')


@cmdb_bp.route('/')
def device_list():
    """
    CMDB device list page
    """
    try:
        cmdb_service = CMDBService()
        
        # Get filter parameters from query string
        ci_type = request.args.get('type')
        status = request.args.get('status')
        environment = request.args.get('environment')
        owner = request.args.get('owner')
        search_query = request.args.get('search', '').strip()
        
        # Build filter dict
        filters = {}
        if ci_type:
            filters['ci_type'] = ci_type
        if status:
            filters['status'] = status
        if environment:
            filters['environment'] = environment
        if owner:
            filters['owner_name'] = owner
        
        # Get CIs (with search or filter)
        if search_query:
            cis = cmdb_service.search_cis(search_query)
        elif filters:
            cis = cmdb_service.filter_cis(**filters)
        else:
            cis = cmdb_service.get_all_cis()
        
        # Get statistics
        stats = cmdb_service.get_statistics()
        
        # Get enum values for filters
        ci_types = [t.value for t in CIType]
        statuses = [s.value for s in CIStatus]
        environments = [e.value for e in Environment]
        
        return render_template('cmdb_list.html',
                             cis=cis,
                             stats=stats,
                             ci_types=ci_types,
                             statuses=statuses,
                             environments=environments,
                             current_filters={
                                 'type': ci_type,
                                 'status': status,
                                 'environment': environment,
                                 'owner': owner,
                                 'search': search_query
                             })
    
    except Exception as e:
        logger.error(f"Error in CMDB device list: {e}", exc_info=True)
        return render_template('cmdb_list.html',
                             error=f"Error loading CMDB data: {str(e)}",
                             cis=[],
                             stats={})


@cmdb_bp.route('/<ci_id>')
def device_detail(ci_id):
    """
    CI detail page
    """
    try:
        cmdb_service = CMDBService()
        
        # Get CI
        ci = cmdb_service.get_ci_by_id(ci_id)
        
        if not ci:
            return render_template('cmdb_detail.html',
                                 error=f"Configuration Item '{ci_id}' not found"), 404
        
        # Get relationships
        relationships = cmdb_service.get_ci_relationships(ci_id)
        
        return render_template('cmdb_detail.html',
                             ci=ci,
                             relationships=relationships)
    
    except Exception as e:
        logger.error(f"Error in CI detail page: {e}", exc_info=True)
        return render_template('cmdb_detail.html',
                             error=f"Error loading CI details: {str(e)}"), 500


@cmdb_bp.route('/api/devices')
def api_devices():
    """
    API endpoint for device list (JSON)
    """
    try:
        cmdb_service = CMDBService()
        
        # Get filter parameters
        ci_type = request.args.get('type')
        status = request.args.get('status')
        environment = request.args.get('environment')
        owner = request.args.get('owner')
        search_query = request.args.get('search', '').strip()
        
        # Build filter dict
        filters = {}
        if ci_type:
            filters['ci_type'] = ci_type
        if status:
            filters['status'] = status
        if environment:
            filters['environment'] = environment
        if owner:
            filters['owner_name'] = owner
        
        # Get CIs
        if search_query:
            cis = cmdb_service.search_cis(search_query)
        elif filters:
            cis = cmdb_service.filter_cis(**filters)
        else:
            cis = cmdb_service.get_all_cis()
        
        # Convert to dict
        ci_list = [ci.to_dict() for ci in cis]
        
        return jsonify({
            'success': True,
            'count': len(ci_list),
            'devices': ci_list
        })
    
    except Exception as e:
        logger.error(f"Error in API devices endpoint: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@cmdb_bp.route('/api/devices/<ci_id>')
def api_device_detail(ci_id):
    """
    API endpoint for device detail (JSON)
    """
    try:
        cmdb_service = CMDBService()
        ci = cmdb_service.get_ci_by_id(ci_id)
        
        if not ci:
            return jsonify({
                'success': False,
                'error': f"CI '{ci_id}' not found"
            }), 404
        
        # Get relationships
        relationships = cmdb_service.get_ci_relationships(ci_id)
        
        return jsonify({
            'success': True,
            'device': ci.to_dict(),
            'relationships': {
                'parent': relationships['parent_ci'].to_dict() if relationships.get('parent_ci') else None,
                'children': [c.to_dict() for c in relationships.get('child_cis', [])],
                'related': [c.to_dict() for c in relationships.get('related_cis', [])]
            }
        })
    
    except Exception as e:
        logger.error(f"Error in API device detail: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@cmdb_bp.route('/api/stats')
def api_stats():
    """
    API endpoint for CMDB statistics (JSON)
    """
    try:
        cmdb_service = CMDBService()
        stats = cmdb_service.get_statistics()
        
        return jsonify({
            'success': True,
            'statistics': stats
        })
    
    except Exception as e:
        logger.error(f"Error in API stats endpoint: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
