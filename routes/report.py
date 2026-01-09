"""
Report Routes
Handles the main dashboard and report endpoints
"""
import logging
from flask import Blueprint, render_template, jsonify
from datetime import datetime
from services import CPUService, MemoryService, DiskService, AvailabilityService, PrometheusClient
from config import Config

logger = logging.getLogger(__name__)

# Create Blueprint
report_bp = Blueprint('report', __name__)


@report_bp.route('/')
def dashboard():
    """
    Main dashboard page showing daily system health report
    """
    try:
        # Initialize services with shared Prometheus client
        prom_client = PrometheusClient()
        
        # Check Prometheus health first
        if not prom_client.health_check():
            logger.error("Prometheus is not reachable")
            return render_template('daily_report.html', 
                                 error="Cannot connect to Prometheus server",
                                 report_time=datetime.now())
        
        cpu_service = CPUService(prom_client)
        memory_service = MemoryService(prom_client)
        disk_service = DiskService(prom_client)
        availability_service = AvailabilityService(prom_client)
        
        # Fetch all metrics
        logger.info("Fetching system metrics...")
        
        cpu_data = cpu_service.get_cpu_metrics()
        memory_data = memory_service.get_memory_metrics()
        disk_data = disk_service.get_disk_metrics()
        availability_data = availability_service.get_node_status()
        uptime_data = availability_service.get_uptime_percentage(hours=24)
        
        # Calculate overview statistics
        total_hosts = availability_data.get('total_nodes', 0)
        
        # Count hosts by status (based on worst metric)
        ok_count = 0
        warning_count = 0
        critical_count = 0
        
        # Build a status map per host
        host_status = {}
        
        # Check CPU status
        for host in cpu_data.get('hosts', []):
            instance = host['instance']
            if instance not in host_status:
                host_status[instance] = 'OK'
            if host['status'] == 'CRITICAL':
                host_status[instance] = 'CRITICAL'
            elif host['status'] == 'WARNING' and host_status[instance] != 'CRITICAL':
                host_status[instance] = 'WARNING'
        
        # Check Memory status
        for host in memory_data.get('hosts', []):
            instance = host['instance']
            if instance not in host_status:
                host_status[instance] = 'OK'
            if host['status'] == 'CRITICAL':
                host_status[instance] = 'CRITICAL'
            elif host['status'] == 'WARNING' and host_status[instance] != 'CRITICAL':
                host_status[instance] = 'WARNING'
        
        # Check Disk status
        for disk in disk_data.get('all_disks', []):
            instance = disk['instance']
            if instance not in host_status:
                host_status[instance] = 'OK'
            if disk['status'] == 'CRITICAL':
                host_status[instance] = 'CRITICAL'
            elif disk['status'] == 'WARNING' and host_status[instance] != 'CRITICAL':
                host_status[instance] = 'WARNING'
        
        # Check Availability status
        for node in availability_data.get('nodes', []):
            instance = node['instance']
            if not node['is_up']:
                host_status[instance] = 'CRITICAL'
        
        # Count statuses
        for status in host_status.values():
            if status == 'OK':
                ok_count += 1
            elif status == 'WARNING':
                warning_count += 1
            elif status == 'CRITICAL':
                critical_count += 1
        
        # Prepare overview data
        overview = {
            'total_hosts': total_hosts,
            'ok_count': ok_count,
            'warning_count': warning_count,
            'critical_count': critical_count,
            'up_count': availability_data.get('up_count', 0),
            'down_count': availability_data.get('down_count', 0)
        }
        
        # Generate report timestamp
        report_time = datetime.now()
        
        logger.info(f"Dashboard data prepared: {total_hosts} hosts, {ok_count} OK, {warning_count} WARNING, {critical_count} CRITICAL")
        
        return render_template('daily_report.html',
                             overview=overview,
                             cpu_data=cpu_data,
                             memory_data=memory_data,
                             disk_data=disk_data,
                             availability_data=availability_data,
                             uptime_data=uptime_data,
                             report_time=report_time,
                             config=Config,
                             error=None)
    
    except Exception as e:
        logger.error(f"Error generating dashboard: {e}", exc_info=True)
        return render_template('daily_report.html',
                             error=f"Error generating report: {str(e)}",
                             report_time=datetime.now())


@report_bp.route('/api/metrics')
def api_metrics():
    """
    API endpoint to get metrics as JSON (for auto-refresh)
    """
    try:
        prom_client = PrometheusClient()
        
        if not prom_client.health_check():
            return jsonify({'error': 'Prometheus is not reachable'}), 503
        
        cpu_service = CPUService(prom_client)
        memory_service = MemoryService(prom_client)
        disk_service = DiskService(prom_client)
        availability_service = AvailabilityService(prom_client)
        
        data = {
            'cpu': cpu_service.get_cpu_metrics(),
            'memory': memory_service.get_memory_metrics(),
            'disk': disk_service.get_disk_metrics(),
            'availability': availability_service.get_node_status(),
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(data)
    
    except Exception as e:
        logger.error(f"Error in API endpoint: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@report_bp.route('/health')
def health():
    """
    Health check endpoint for the application
    """
    try:
        prom_client = PrometheusClient()
        prom_healthy = prom_client.health_check()
        
        return jsonify({
            'status': 'healthy' if prom_healthy else 'degraded',
            'prometheus': 'connected' if prom_healthy else 'disconnected',
            'timestamp': datetime.now().isoformat()
        }), 200 if prom_healthy else 503
    
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500
