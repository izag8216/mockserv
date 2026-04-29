from typing import Any


class RouteRegistry:
    """Store and match routes with path parameters."""

    def __init__(self, routes: dict[str, dict[str, dict[str, Any]]]) -> None:
        self.routes = routes

    def match(self, path: str, method: str) -> tuple[dict[str, Any], dict[str, str]] | None:
        """Return (route_info, path_params) or None."""
        method = method.lower()
        # Exact match first
        if path in self.routes and method in self.routes[path]:
            return self.routes[path][method], {}
        # Parameterized match
        for route_path, methods in self.routes.items():
            if method not in methods:
                continue
            params = self._extract_params(route_path, path)
            if params is not None:
                return methods[method], params
        return None

    def _extract_params(self, route_path: str, actual_path: str) -> dict[str, str] | None:
        route_parts = route_path.strip("/").split("/")
        actual_parts = actual_path.strip("/").split("/")
        if len(route_parts) != len(actual_parts):
            return None
        params: dict[str, str] = {}
        for rp, ap in zip(route_parts, actual_parts, strict=True):
            if rp.startswith("{") and rp.endswith("}"):
                params[rp[1:-1]] = ap
            elif rp != ap:
                return None
        return params
