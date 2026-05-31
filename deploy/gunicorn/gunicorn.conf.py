# Gunicorn configuration for PDPL Compliance Tool
import multiprocessing

# Server socket
bind = "0.0.0.0:8000"
backlog = 2048

# Worker processes
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
timeout = 120
keepalive = 5

# Logging
accesslog = "-"
errorlog = "-"
loglevel = "info"

# Process naming
proc_name = "pdpl_compliance"

# Server mechanics
preload_app = True
reload = False

# SSL (handled by Nginx)
forwarded_allow_ips = "*"
secure_scheme_headers = {'X-Forwarded-Proto': 'https'}
