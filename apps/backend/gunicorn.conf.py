import multiprocessing
import os
import tempfile
import sys

# Gunicorn config
bind = f"0.0.0.0:{os.getenv('PORT', '8000')}"
worker_class = "uvicorn.workers.UvicornWorker"

# Worker configuration - optimized for containers and cross-platform
workers = int(os.getenv('APP_WEB_CONCURRENCY', 2))  # Default to 2 workers
worker_connections = 1000
threads = int(os.getenv('APP_PYTHON_MAX_THREADS', 1))

default_tmp = tempfile.gettempdir()

worker_tmp_dir = os.getenv('WORKER_TMP_DIR', default_tmp)

# Platform-specific settings
if sys.platform == 'win32':
    # Windows-specific optimizations
    timeout = 240  # Longer timeout for Windows
    graceful_timeout = 30
else:
    timeout = 120
    graceful_timeout = 20

# Common settings
keepalive = 65
wsgi_env_behavior = "worker"

# Logging
accesslog = "-"
errorlog = "-"
loglevel = os.getenv('APP_LOG_LEVEL', 'info')

# Restart workers after this many requests, to help with memory leaks
max_requests = 1000
max_requests_jitter = 50

# Security
limit_request_line = 0
limit_request_fields = 32768
limit_request_field_size = 0
