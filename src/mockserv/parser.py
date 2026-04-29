import json
import re
from pathlib import Path
from typing import Any


class SpecParser:
    """Parse OpenAPI 3.x or JSON Schema files into an internal route map."""

    def __init__(self, spec_path: str) -> None:
        self.spec_path = Path(spec_path).resolve()
        self.raw: dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        if not self.spec_path.exists():
            raise FileNotFoundError(f"Spec file not found: {self.spec_path}")
        text = self.spec_path.read_text(encoding="utf-8")
        if self.spec_path.suffix in (".yaml", ".yml"):
            try:
                import yaml
                self.raw = yaml.safe_load(text) or {}
            except ImportError as exc:
                raise ImportError("PyYAML is required for YAML specs. Install: pip install pyyaml") from exc
        else:
            self.raw = json.loads(text)
        self._resolve_refs(self.raw)

    def _resolve_refs(self, node: Any, seen: set[str] | None = None) -> Any:
        if seen is None:
            seen = set()
        if isinstance(node, dict):
            if "$ref" in node and isinstance(node["$ref"], str):
                ref = node["$ref"]
                if ref in seen:
                    return node
                seen.add(ref)
                resolved = self._resolve_local_ref(ref)
                if isinstance(resolved, dict):
                    node.pop("$ref")
                    node.update(resolved)
                return self._resolve_refs(node, seen)
            for k, v in list(node.items()):
                node[k] = self._resolve_refs(v, seen)
        elif isinstance(node, list):
            for i, item in enumerate(node):
                node[i] = self._resolve_refs(item, seen)
        return node

    def _resolve_local_ref(self, ref: str) -> Any:
        if ref.startswith("#"):
            parts = ref.lstrip("#").lstrip("/").split("/")
            target: Any = self.raw
            for part in parts:
                part = part.replace("~1", "/").replace("~0", "~")
                if isinstance(target, dict) and part in target:
                    target = target[part]
                else:
                    return {}
            return target
        elif ref.startswith("http://") or ref.startswith("https://"):
            return {}
        else:
            local_path = self.spec_path.parent / ref
            if local_path.exists():
                text = local_path.read_text(encoding="utf-8")
                if local_path.suffix in (".yaml", ".yml"):
                    import yaml
                    return yaml.safe_load(text) or {}
                return json.loads(text)
            return {}

    def is_openapi(self) -> bool:
        return "openapi" in self.raw or "swagger" in self.raw

    def extract_routes(self) -> dict[str, dict[str, dict[str, Any]]]:
        """Return {path: {method: response_schema}}."""
        if self.is_openapi():
            return self._extract_openapi()
        return self._extract_json_schema()

    def _extract_openapi(self) -> dict[str, dict[str, dict[str, Any]]]:
        routes: dict[str, dict[str, dict[str, Any]]] = {}
        paths = self.raw.get("paths", {})
        for path, methods in paths.items():
            if not isinstance(methods, dict):
                continue
            routes[path] = {}
            for method, operation in methods.items():
                if method.startswith("x-") or not isinstance(operation, dict):
                    continue
                responses = operation.get("responses", {})
                # Pick first success status or first available
                status = self._pick_status(responses)
                schema = self._extract_response_schema(responses, status)
                routes[path][method.lower()] = {
                    "status": int(status) if status.isdigit() else 200,
                    "schema": schema,
                    "operation_id": operation.get("operationId", ""),
                }
        return routes

    def _pick_status(self, responses: dict[str, Any]) -> str:
        for status in ("200", "201", "204", "default"):
            if status in responses:
                return status
        return next(iter(responses.keys()), "200")

    def _extract_response_schema(self, responses: dict[str, Any], status: str) -> dict[str, Any] | None:
        resp = responses.get(status, {})
        content = resp.get("content", {})
        for mime in ("application/json", "text/plain", "*/*"):
            if mime in content:
                return content[mime].get("schema")  # type: ignore[no-any-return]
        return None

    def _extract_json_schema(self) -> dict[str, dict[str, dict[str, Any]]]:
        title = self.raw.get("title", self.spec_path.stem)
        endpoint = "/" + re.sub(r"[^a-zA-Z0-9]", "-", title).lower().strip("-")
        schema = dict(self.raw)
        routes: dict[str, dict[str, dict[str, Any]]] = {}
        if endpoint == "/":
            endpoint = "/items"
        routes[endpoint] = {
            "get": {"status": 200, "schema": schema, "operation_id": f"list_{title}"},
            "post": {"status": 201, "schema": schema, "operation_id": f"create_{title}"},
        }
        item_endpoint = f"{endpoint}/{{id}}"
        routes[item_endpoint] = {
            "get": {"status": 200, "schema": schema, "operation_id": f"get_{title}"},
            "put": {"status": 200, "schema": schema, "operation_id": f"update_{title}"},
            "delete": {"status": 204, "schema": None, "operation_id": f"delete_{title}"},
        }
        return routes
