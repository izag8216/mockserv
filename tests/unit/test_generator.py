
from mockserv.generator import ResponseGenerator


def test_example_priority() -> None:
    gen = ResponseGenerator()
    result = gen.generate({"type": "string", "example": "hello"})
    assert result == "hello"


def test_type_string_default() -> None:
    gen = ResponseGenerator()
    result = gen.generate({"type": "string"})
    assert result == "string"


def test_type_string_email() -> None:
    gen = ResponseGenerator()
    result = gen.generate({"type": "string", "format": "email"})
    assert result == "user@example.com"


def test_type_integer() -> None:
    gen = ResponseGenerator()
    result = gen.generate({"type": "integer"})
    assert result == 0


def test_type_boolean() -> None:
    gen = ResponseGenerator()
    result = gen.generate({"type": "boolean"})
    assert result is True


def test_object_required() -> None:
    gen = ResponseGenerator()
    schema = {
        "type": "object",
        "required": ["id"],
        "properties": {
            "id": {"type": "integer", "example": 1},
            "name": {"type": "string"},
        },
    }
    result = gen.generate(schema)
    assert result == {"id": 1}


def test_array_items() -> None:
    gen = ResponseGenerator()
    schema = {
        "type": "array",
        "items": {"type": "integer", "example": 5},
    }
    result = gen.generate(schema)
    assert result == [5]


def test_enum() -> None:
    gen = ResponseGenerator()
    result = gen.generate({"type": "string", "enum": ["a", "b", "c"]})
    assert result == "a"


def test_none_schema() -> None:
    gen = ResponseGenerator()
    assert gen.generate(None) == {}
