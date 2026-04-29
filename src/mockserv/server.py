import json
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

from .config import Config
from .generator import ResponseGenerator
from .logger import RequestLogger
from .registry import RouteRegistry


class MockHTTPHandler(BaseHTTPRequestHandler):
    registry: RouteRegistry
    generator: ResponseGenerator
    config: Config
    logger: RequestLogger
    delay_ms: int = 0

    def log_message(self, format: str, *args: Any) -> None:
        # Suppress default logging; we use RequestLogger
        pass

    def _send_json(self, status: int, data: Any) -> None:
        body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, PATCH, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def _handle(self, method: str) -> None:
        start = time.perf_counter()
        path = self.path.split("?")[0]

        if self.delay_ms > 0:
            time.sleep(self.delay_ms / 1000.0)

        match = self.registry.match(path, method)
        if not match:
            self._send_json(404, {"error": "Not found", "path": path, "method": method})
            duration = (time.perf_counter() - start) * 1000
            self.logger.log(method, path, 404, duration)
            return

        route_info, params = match
        status = route_info.get("status", 200)
        schema = route_info.get("schema")

        # Check overrides
        override = self.config.get_override(path, method, status)
        if override is not None:
            body = override
        elif schema is not None:
            body = self.generator.generate(schema)
            if params and isinstance(body, dict):
                body.setdefault("id", params.get("id", ""))
        else:
            body = {}

        self._send_json(status, body)
        duration = (time.perf_counter() - start) * 1000
        self.logger.log(method, path, status, duration)

    def do_GET(self) -> None:
        self._handle("GET")

    def do_POST(self) -> None:
        self._handle("POST")

    def do_PUT(self) -> None:
        self._handle("PUT")

    def do_DELETE(self) -> None:
        self._handle("DELETE")

    def do_PATCH(self) -> None:
        self._handle("PATCH")

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, PATCH, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()


def _make_handler(
    registry: RouteRegistry,
    generator: ResponseGenerator,
    config: Config,
    logger: RequestLogger,
    delay_ms: int,
) -> type[MockHTTPHandler]:
    class Handler(MockHTTPHandler):
        pass

    Handler.registry = registry
    Handler.generator = generator
    Handler.config = config
    Handler.logger = logger
    Handler.delay_ms = delay_ms
    return Handler


class MockServer:
    def __init__(
        self,
        registry: RouteRegistry,
        generator: ResponseGenerator,
        config: Config,
        logger: RequestLogger,
        port: int = 8080,
        delay_ms: int = 0,
    ) -> None:
        self.port = port
        self.delay_ms = delay_ms
        handler_cls = _make_handler(registry, generator, config, logger, delay_ms)
        self.server = HTTPServer(("", port), handler_cls)

    def serve_forever(self) -> None:
        print(f"mockserv running on http://localhost:{self.port}")
        try:
            self.server.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down.")
        finally:
            self.server.server_close()
