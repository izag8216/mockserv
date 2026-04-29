from pathlib import Path

import pytest

from mockserv.parser import SpecParser

FIXTURES = Path(__file__).parent.parent / "fixtures"


def test_load_petstore_yaml() -> None:
    parser = SpecParser(str(FIXTURES / "petstore.yaml"))
    assert parser.is_openapi()
    routes = parser.extract_routes()
    assert "/pets" in routes
    assert "get" in routes["/pets"]
    assert "post" in routes["/pets"]
    assert "/pets/{petId}" in routes


def test_load_user_json() -> None:
    parser = SpecParser(str(FIXTURES / "user.json"))
    assert not parser.is_openapi()
    routes = parser.extract_routes()
    assert "/user" in routes
    assert "get" in routes["/user"]
    assert "post" in routes["/user"]
    assert "/user/{id}" in routes


def test_missing_file() -> None:
    with pytest.raises(FileNotFoundError):
        SpecParser("nonexistent.yaml")


def test_ref_resolution() -> None:
    parser = SpecParser(str(FIXTURES / "petstore.yaml"))
    routes = parser.extract_routes()
    schema = routes["/pets"]["get"]["schema"]
    assert schema is not None
    # After $ref resolution, items should have properties
    assert "items" in schema
    assert "properties" in schema["items"]
