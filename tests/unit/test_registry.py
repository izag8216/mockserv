from mockserv.registry import RouteRegistry


def test_exact_match() -> None:
    registry = RouteRegistry({"/pets": {"get": {"status": 200}}})
    match = registry.match("/pets", "GET")
    assert match is not None
    info, params = match
    assert info["status"] == 200
    assert params == {}


def test_param_match() -> None:
    registry = RouteRegistry({"/pets/{petId}": {"get": {"status": 200}}})
    match = registry.match("/pets/123", "GET")
    assert match is not None
    info, params = match
    assert params == {"petId": "123"}


def test_no_match() -> None:
    registry = RouteRegistry({"/pets": {"get": {"status": 200}}})
    assert registry.match("/users", "GET") is None


def test_method_mismatch() -> None:
    registry = RouteRegistry({"/pets": {"get": {"status": 200}}})
    assert registry.match("/pets", "POST") is None
