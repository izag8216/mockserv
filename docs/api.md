# API Reference

## Python API

While mockserv is primarily a CLI tool, the internal modules can be imported for advanced use cases.

### SpecParser

```python
from mockserv.parser import SpecParser

parser = SpecParser("api.yaml")
routes = parser.extract_routes()
# routes is dict[path, dict[method, route_info]]
```

### ResponseGenerator

```python
from mockserv.generator import ResponseGenerator

gen = ResponseGenerator()
data = gen.generate({"type": "string", "example": "hello"})
# => "hello"
```

### RouteRegistry

```python
from mockserv.registry import RouteRegistry

registry = RouteRegistry(routes)
match = registry.match("/pets/123", "GET")
# => (route_info, {"petId": "123"})
```

### MockServer

```python
from mockserv.server import MockServer
from mockserv.logger import RequestLogger

server = MockServer(
    registry=registry,
    generator=generator,
    config=config,
    logger=RequestLogger(enabled=True),
    port=8080,
    delay_ms=200,
)
server.serve_forever()
```
