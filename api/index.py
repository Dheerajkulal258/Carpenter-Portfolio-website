import os
import sys

# Ensure root directory is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app as flask_app


class VercelPathFixMiddleware:

    def __init__(self, app):
        self.app = app

    def __call__(self, environ, start_response):
        path = environ.get("PATH_INFO", "")
        if path.startswith("/api/index.py"):
            environ["PATH_INFO"] = path[13:] or "/"
        elif path.startswith("/api/index"):
            environ["PATH_INFO"] = path[10:] or "/"
        elif path.startswith("/api"):
            environ["PATH_INFO"] = path[4:] or "/"
        return self.app(environ, start_response)


app = VercelPathFixMiddleware(flask_app)

