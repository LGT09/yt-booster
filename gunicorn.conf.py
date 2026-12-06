import os

bind = f"0.0.0.0:{os.getenv('PORT', os.getenv('FLASK_PORT', '8000'))}"
# One sync worker holds the background job threads; many threads serve SSE.
worker_class = "gthread"
workers = int(os.getenv("WEB_CONCURRENCY", "1"))
threads = int(os.getenv("GUNICORN_THREADS", "16"))
timeout = 3600
graceful_timeout = 65
keepalive = 75
accesslog = "-"
errorlog = "-"
loglevel = "info"