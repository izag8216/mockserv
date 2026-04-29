from typing import Any


class ResponseGenerator:
    """Generate realistic mock data from JSON Schema definitions."""

    def generate(self, schema: dict[str, Any] | None) -> Any:
        if schema is None:
            return {}
        if "example" in schema:
            return schema["example"]
        if "examples" in schema and isinstance(schema["examples"], list) and schema["examples"]:
            return schema["examples"][0]
        if "default" in schema:
            return schema["default"]
        return self._from_type(schema)

    def _from_type(self, schema: dict[str, Any]) -> Any:
        schema_type = schema.get("type", "object")
        if "enum" in schema and isinstance(schema["enum"], list) and schema["enum"]:
            return schema["enum"][0]

        if schema_type == "object":
            return self._object(schema)
        if schema_type == "array":
            return self._array(schema)
        if schema_type == "string":
            return self._string(schema)
        if schema_type == "integer":
            return self._integer(schema)
        if schema_type == "number":
            return self._number(schema)
        if schema_type == "boolean":
            return True
        return None

    def _object(self, schema: dict[str, Any]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        props = schema.get("properties", {})
        required = set(schema.get("required", []))
        for key, subschema in props.items():
            if key in required:
                result[key] = self.generate(subschema)
            elif "default" in subschema:
                result[key] = subschema["default"]
        # handle additionalProperties
        if "additionalProperties" in schema and isinstance(schema["additionalProperties"], dict) and not result:
            result["extra"] = self.generate(schema["additionalProperties"])
        return result

    def _array(self, schema: dict[str, Any]) -> list[Any]:
        items = schema.get("items", {})
        min_items = schema.get("minItems", 0)
        max_items = schema.get("maxItems", min_items + 2)
        count = min(max(min_items, 1), max_items)
        if not items:
            return []
        return [self.generate(items) for _ in range(count)]

    def _string(self, schema: dict[str, Any]) -> str:
        fmt = schema.get("format", "")
        pattern = schema.get("pattern", "")
        if fmt == "email":
            return "user@example.com"
        if fmt == "uri" or fmt == "url":
            return "https://example.com"
        if fmt == "date":
            return "2024-01-01"
        if fmt == "date-time":
            return "2024-01-01T00:00:00Z"
        if fmt == "uuid":
            return "550e8400-e29b-41d4-a716-446655440000"
        if pattern:
            return self._pattern_to_example(pattern)
        min_len = schema.get("minLength", 0)
        max_len = schema.get("maxLength", 50)
        sample = "string"
        if min_len > len(sample):
            sample = "x" * min_len
        return sample[:max_len]

    def _integer(self, schema: dict[str, Any]) -> int:
        minimum = int(schema.get("minimum", 0))
        return max(minimum, 0)

    def _number(self, schema: dict[str, Any]) -> float:
        minimum = schema.get("minimum", 0.0)
        return float(max(minimum, 0.0))

    def _pattern_to_example(self, pattern: str) -> str:
        # Very naive fallback for regex patterns
        return "sample"
