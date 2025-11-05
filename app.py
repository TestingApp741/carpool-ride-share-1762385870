from flask import Flask, jsonify, send_from_directory, request
from pathlib import Path
import os
import sys
import argparse
import socket
import logging

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)

@app.route("/")
def serve_smoke_test():
    """
    Serve the smoke-test HTML page for quick UI preview.
    The file 'test_index.html' must be located in the same directory as this app.py.
    """
    base_dir = Path(__file__).resolve().parent
    file_path = base_dir / "test_index.html"
    if not file_path.is_file():
        app.logger.error(f"Smoke test HTML file not found at {file_path}")
        return "Smoke test page not found.", 404
    return send_from_directory(base_dir, "test_index.html")


@app.route("/api/health")
def health_check():
    """
    Health check endpoint for automated monitoring.
    Returns JSON with status 'ok'.
    """
    response = jsonify({"status": "ok"})
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    return response


def find_free_port():
    """
    Find a free port on localhost by binding to port 0.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


def parse_cli_args():
    """
    Parse command line arguments for host and port.
    """
    parser = argparse.ArgumentParser(description="Run the Carpool Flask backend server.")
    parser.add_argument(
        "--host",
        type=str,
        default="0.0.0.0",
        help="Host IP to bind the server (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port",
        type=int,
        help="Port number to bind the server (default: env PREVIEW_SERVER_PORT or PORT or random free port)"
    )
    args = parser.parse_args()
    return args.host, args.port


if __name__ == "__main__":
    host, port = parse_cli_args()

    # Environment variable overrides for port
    env_port = os.getenv("PREVIEW_SERVER_PORT") or os.getenv("PORT")
    if port is None:
        if env_port:
            try:
                port = int(env_port)
            except ValueError:
                app.logger.warning(f"Invalid port value in environment: {env_port}. Falling back to random free port.")
                port = find_free_port()
        else:
            port = find_free_port()

    app.logger.info(f"Starting Carpool Flask backend server on {host}:{port}")
    # Critical: debug=False to avoid multiprocessing semaphore leaks
    app.run(host=host, port=port, debug=False)