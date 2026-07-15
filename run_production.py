# run_production.py
"""
Production entry point. Run this instead of app.py once you're
beyond local testing:

    python run_production.py

Uses waitress, a production-grade WSGI server (works natively on
Windows, unlike gunicorn). Handles multiple concurrent users safely
and won't print Flask's "development server" warning.
"""

from waitress import serve
from app import app

if __name__ == "__main__":
    print("=" * 60)
    print("  A.M.A.D.O.U. running in PRODUCTION mode")
    print("  http://0.0.0.0:5000  (accessible on your local network)")
    print("  Press CTRL+C to stop")
    print("=" * 60)
    serve(app, host="0.0.0.0", port=5000, threads=8)