"""
Daily System Health Report - Flask Application
Main entry point for the web application
"""
import logging
import sys
from flask import Flask, render_template
from config import Config
from routes import report_bp
from routes.cmdb import cmdb_bp

# Configure logging
logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def create_app():
    """
    Application factory pattern
    Creates and configures the Flask application
    """
    app = Flask(__name__)
    
    # Load configuration
    app.config['SECRET_KEY'] = Config.SECRET_KEY
    app.config['DEBUG'] = Config.DEBUG
    
    # Register blueprints
    app.register_blueprint(report_bp)
    app.register_blueprint(cmdb_bp)
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return render_template('error.html', 
                             error_code=404,
                             error_message="Page not found"), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"Internal server error: {error}", exc_info=True)
        return render_template('error.html',
                             error_code=500,
                             error_message="Internal server error"), 500
    
    logger.info("Daily System Health Report application initialized")
    logger.info(f"Prometheus URL: {Config.PROMETHEUS_URL}")
    logger.info(f"Thresholds - CPU: {Config.CPU_WARNING_THRESHOLD}%, Memory: {Config.MEMORY_WARNING_THRESHOLD}%, Disk: {Config.DISK_WARNING_THRESHOLD}%")
    
    return app


if __name__ == '__main__':
    app = create_app()
    
    logger.info(f"Starting server on {Config.HOST}:{Config.PORT}")
    logger.info(f"Debug mode: {Config.DEBUG}")
    
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )
