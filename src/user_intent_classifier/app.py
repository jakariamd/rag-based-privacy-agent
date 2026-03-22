import http.server
import socketserver
import json
import yaml
import logging
from datetime import datetime
import os
import sys
from urllib.parse import urlparse
import time

print("Starting application...")

# Load configuration
try:
    config_path = os.path.join(os.path.dirname(__file__), 'config.yaml')
    print(f"Loading config from: {config_path}")
    with open(config_path, 'r') as file:
        config = yaml.safe_load(file)
    print("Config loaded successfully")
except Exception as e:
    print(f"Error loading config: {e}")
    sys.exit(1)

# Setup logging
logging.basicConfig(
    level=getattr(logging, config['logging']['level']),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

print("Importing modules...")
try:
    from services.intent_processor import IntentProcessor
    from classifiers.intent_classifier import IntentClassifier
    print("Modules imported successfully")
except ImportError as e:
    print(f"Import error: {e}")
    sys.exit(1)

print("Initializing intent classifier...")
try:
    intent_classifier = IntentClassifier(
        model_name=config['ollama']['model'],
        base_url=config['ollama']['base_url']
    )
    print("Intent classifier initialized")
except Exception as e:
    print(f"Error initializing intent classifier: {e}")
    sys.exit(1)

print("Initializing intent processor...")
try:
    intent_processor = IntentProcessor(intent_classifier)
    print("Intent processor initialized")
except Exception as e:
    print(f"Error initializing intent processor: {e}")
    sys.exit(1)

class Handler(http.server.BaseHTTPRequestHandler):
    def _set_headers(self, status=200, content_type="application/json"):
        self.send_response(status)
        self.send_header("Content-type", content_type)
        self.end_headers()

    def do_GET(self):
        parsed_path = urlparse(self.path)
        if parsed_path.path == "/health":
            self._set_headers()
            response = {
                "status": "healthy",
                "timestamp": datetime.now(datetime.UTC).isoformat(),
                "model": config['ollama']['model']
            }
            self.wfile.write(json.dumps(response).encode())
        elif parsed_path.path == "/intents":
            self._set_headers()
            response = {
                "intents": [
                    "privacy-query",
                    "device-functionality-query",
                    "device-status-related-information",
                    "device-action-command"
                ],
                "examples": intent_processor.get_example_queries()
            }
            self.wfile.write(json.dumps(response).encode())
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "Not found"}).encode())

    def do_POST(self):
        parsed_path = urlparse(self.path)
        if parsed_path.path == "/classify":
            start_time = time.time()  # Start timer
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            try:
                data = json.loads(post_data)
                if not data or 'user_input' not in data:
                    self._set_headers(400)
                    self.wfile.write(json.dumps({"error": "Missing 'user_input' in request body"}).encode())
                    return
                user_input = data['user_input']
                if not user_input.strip():
                    self._set_headers(400)
                    self.wfile.write(json.dumps({"error": "Empty user input"}).encode())
                    return
                result = intent_processor.process_input(user_input)
                self._set_headers()
                self.wfile.write(json.dumps(result).encode())
            except Exception as e:
                logger.error(f"Error processing intent: {str(e)}")
                self._set_headers(500)
                self.wfile.write(json.dumps({"error": "Internal server error"}).encode())
            finally:
                elapsed = time.time() - start_time
                logger.info(f"POST /classify processed in {elapsed:.3f} seconds")
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "Not found"}).encode())

if __name__ == '__main__':
    print("Starting main execution...")
    try:
        print("Testing connection to Ollama...")
        logger.info("Testing connection to Ollama...")
        intent_classifier.test_connection()
        print("Successfully connected to Ollama")
        logger.info("Successfully connected to Ollama")

        host = config['api']['host']
        port = config['api']['port']
        print(f"Starting HTTP server on {host}:{port}")

        with socketserver.TCPServer((host, port), Handler) as httpd:
            print("Server started. Press Ctrl+C to stop.")
            httpd.serve_forever()
            # TODO: implement graceful shutdown
    except Exception as e:
        logger.error(f"Failed to start application: {str(e)}")
        print(f"Error: {str(e)}")
        print("Make sure Ollama is running and the specified model is available.")
        import traceback
        traceback.print_exc()