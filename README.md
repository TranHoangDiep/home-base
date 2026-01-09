# Daily System Health Report

A production-ready Python web application that displays daily system health metrics from Prometheus for IT Operations and MSP teams.

![Dashboard Preview](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)
![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-lightgrey)
![Docker](https://img.shields.io/badge/Docker-Ready-blue)

## 🎯 Features

### System Monitoring Dashboard
- **Real-time System Monitoring**: Display current snapshot of system health
- **Multi-Metric Dashboard**: CPU, Memory, Disk, and Availability metrics
- **Color-Coded Status**: Green (OK), Yellow (Warning), Red (Critical)
- **Auto-Refresh**: Optional automatic dashboard refresh every 5 minutes
- **Modern UI**: Premium dark mode design with glassmorphism effects
- **Production-Ready**: Comprehensive error handling and logging
- **Docker Support**: Easy deployment with Docker and Docker Compose

### CMDB (Configuration Management Database)
- **ITSM-Aligned CI Data Model**: Configuration Items with full lifecycle management
- **6 CI Types**: Server, VM, Network, Storage, Endpoint, Application
- **Enterprise Filtering**: Filter by type, environment, status, owner, criticality
- **Advanced Search**: Search by CI name, hostname, IP address
- **Monitoring Integration**: Link CIs to Prometheus monitoring status
- **Relationship Tracking**: Parent-child and service relationships
- **Read-Only Operations**: Phase 1 focuses on visibility and reporting
- **Future-Ready**: Designed for ITSM tool integration and database migration

## 📋 Architecture

```
Browser → Python Web App → Service Layer → Prometheus HTTP API
```

- **Browser**: Modern web interface with responsive design
- **Python Web App**: Flask application serving the dashboard
- **Service Layer**: Abstraction layer for Prometheus queries
- **Prometheus HTTP API**: Data source for metrics

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- Prometheus server with node_exporter metrics
- pip (Python package manager)

### Installation

1. **Clone or download the project**

```bash
cd daily_system_report
```

2. **Create a virtual environment** (recommended)

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Configure environment variables**

```bash
cp .env.example .env
# Edit .env with your Prometheus URL and preferences
```

5. **Run the application**

```bash
python app.py
```

6. **Access the dashboard**

Open your browser and navigate to: `http://localhost:5000`

## 🐳 Docker Deployment

### Using Docker Compose (Recommended)

```bash
# Build and start the application
docker-compose up -d

# View logs
docker-compose logs -f

# Stop the application
docker-compose down
```

### Using Docker

```bash
# Build the image
docker build -t daily-system-report .

# Run the container
docker run -d \
  -p 5000:5000 \
  -e PROMETHEUS_URL=http://your-prometheus:9090 \
  --name daily-system-report \
  daily-system-report

# View logs
docker logs -f daily-system-report
```

## ⚙️ Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `PROMETHEUS_URL` | `http://localhost:9090` | Prometheus server URL |
| `PROMETHEUS_TIMEOUT` | `30` | Query timeout in seconds |
| `CPU_WARNING_THRESHOLD` | `80` | CPU warning threshold (%) |
| `CPU_CRITICAL_THRESHOLD` | `90` | CPU critical threshold (%) |
| `MEMORY_WARNING_THRESHOLD` | `85` | Memory warning threshold (%) |
| `MEMORY_CRITICAL_THRESHOLD` | `95` | Memory critical threshold (%) |
| `DISK_WARNING_THRESHOLD` | `90` | Disk warning threshold (%) |
| `DISK_CRITICAL_THRESHOLD` | `95` | Disk critical threshold (%) |
| `HOST` | `0.0.0.0` | Application host |
| `PORT` | `5000` | Application port |
| `DEBUG` | `false` | Debug mode |
| `LOG_LEVEL` | `INFO` | Logging level |

### Customizing Thresholds

Edit the `.env` file or set environment variables:

```bash
export CPU_WARNING_THRESHOLD=75
export MEMORY_WARNING_THRESHOLD=80
export DISK_WARNING_THRESHOLD=85
```

## 📊 Metrics & PromQL Queries

### CPU Usage

**Query**: Calculate CPU usage percentage (100 - idle)

```promql
100 - (avg by(instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)
```

**Status Classification**:
- OK: < 80%
- WARNING: 80-90%
- CRITICAL: > 90%

### Memory Usage

**Query**: Calculate memory usage percentage

```promql
(1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)) * 100
```

**Status Classification**:
- OK: < 85%
- WARNING: 85-95%
- CRITICAL: > 95%

### Disk Usage

**Query**: Calculate disk usage percentage (excluding tmpfs)

```promql
(node_filesystem_size_bytes{fstype!~"tmpfs|devtmpfs|overlay"} - 
 node_filesystem_avail_bytes{fstype!~"tmpfs|devtmpfs|overlay"}) / 
node_filesystem_size_bytes{fstype!~"tmpfs|devtmpfs|overlay"} * 100
```

**Status Classification**:
- OK: < 90%
- WARNING: 90-95%
- CRITICAL: > 95%

### Node Availability

**Query**: Check if node_exporter is up

```promql
up{job="node_exporter"}
```

**Status**:
- UP: Value = 1
- DOWN: Value = 0

### Uptime Percentage (24 hours)

**Query**: Calculate average uptime over 24 hours

```promql
avg_over_time(up{job="node_exporter"}[24h])
```

## 📁 Project Structure

```
daily_system_report/
├── app.py                      # Flask application entry point
├── config.py                   # Configuration management
├── requirements.txt            # Python dependencies
├── services/                   # Service layer
│   ├── __init__.py
│   ├── prometheus_client.py   # Prometheus HTTP API client
│   ├── cpu.py                  # CPU metrics service
│   ├── memory.py               # Memory metrics service
│   ├── disk.py                 # Disk metrics service
│   └── availability.py         # Availability metrics service
├── routes/                     # Web routes
│   ├── __init__.py
│   └── report.py               # Dashboard route handler
├── templates/                  # HTML templates
│   ├── base.html               # Base layout
│   └── daily_report.html       # Dashboard template
├── static/                     # Static assets
│   ├── css/
│   │   └── style.css           # Stylesheet
│   └── js/
│       └── main.js             # JavaScript
├── Dockerfile                  # Docker image definition
├── docker-compose.yml          # Docker Compose configuration
├── .env.example                # Example environment variables
├── .gitignore                  # Git ignore patterns
└── README.md                   # This file
```

## 🎨 UI Features

- **Modern Dark Mode**: Premium design with vibrant colors
- **Glassmorphism Effects**: Subtle transparency and blur effects
- **Color-Coded Status**: Instant visual feedback
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Auto-Refresh**: Optional automatic updates every 5 minutes
- **Table Sorting**: Click column headers to sort
- **Smooth Animations**: Polished user experience

## 🔧 Troubleshooting

### Cannot connect to Prometheus

**Error**: `Cannot connect to Prometheus at http://localhost:9090`

**Solution**:
1. Verify Prometheus is running: `curl http://localhost:9090/-/healthy`
2. Check the `PROMETHEUS_URL` environment variable
3. Ensure network connectivity between the app and Prometheus

### No data available

**Error**: Empty tables or "No data available"

**Solution**:
1. Verify node_exporter is running and scraping metrics
2. Check Prometheus targets: `http://localhost:9090/targets`
3. Test queries in Prometheus UI: `http://localhost:9090/graph`
4. Ensure the job name is `node_exporter` or update queries accordingly

### Permission denied (Docker)

**Error**: Permission errors when running Docker

**Solution**:
```bash
# Add your user to the docker group
sudo usermod -aG docker $USER
# Log out and log back in
```

### Port already in use

**Error**: `Address already in use`

**Solution**:
```bash
# Change the port in .env or docker-compose.yml
PORT=5001

# Or stop the conflicting service
lsof -ti:5000 | xargs kill
```

## 🔒 Security Considerations

- **No Authentication**: This application does not include authentication. Deploy behind a reverse proxy with authentication for production use.
- **Internal Use**: Designed for internal IT operations networks
- **Secret Key**: Change the `SECRET_KEY` in production
- **Network Isolation**: Use Docker networks or firewall rules to restrict access

## 📈 Performance

- **Lightweight**: Minimal resource usage
- **Fast Queries**: Optimized PromQL queries
- **Caching**: Optional caching support (set `ENABLE_CACHE=true`)
- **Async Ready**: Can be deployed with Gunicorn for production

### Production Deployment with Gunicorn

```bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## 🛠️ Development

### Running in Development Mode

```bash
# Enable debug mode
export DEBUG=true
export LOG_LEVEL=DEBUG

# Run the application
python app.py
```

### Adding New Metrics

1. Create a new service in `services/` (e.g., `network.py`)
2. Implement PromQL queries and data normalization
3. Import and use in `routes/report.py`
4. Update the template to display the new metrics

## 📝 License

This project is provided as-is for IT Operations and MSP teams.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## 📧 Support

For issues and questions:
- Check the [Troubleshooting](#-troubleshooting) section
- Review Prometheus documentation: https://prometheus.io/docs/
- Check Flask documentation: https://flask.palletsprojects.com/

## 🙏 Acknowledgments

- **Prometheus**: Metrics collection and storage
- **Flask**: Web framework
- **node_exporter**: System metrics exporter
- **Inter Font**: Typography by Rasmus Andersson

---

**Built with ❤️ for IT Operations Teams**
