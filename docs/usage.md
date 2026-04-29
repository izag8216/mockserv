# Usage Guide

## Basic Usage

### Start a Mock Server from OpenAPI

Given a file `petstore.yaml`:

```yaml
openapi: "3.0.0"
info:
  title: Pet Store
  version: "1.0.0"
paths:
  /pets:
    get:
      responses:
        "200":
          description: List pets
          content:
            application/json:
              schema:
                type: array
                items:
                  type: object
                  properties:
                    id: { type: integer, example: 1 }
                    name: { type: string, example: Fluffy }
```

Run:

```bash
mockserv start petstore.yaml --port 8080 --log
```

Test it:

```bash
curl http://localhost:8080/pets
# => [{"id": 1, "name": "Fluffy"}]
```

### JSON Schema Mode

For a JSON Schema file `product.json`:

```json
{
  "title": "Product",
  "type": "object",
  "required": ["id", "name"],
  "properties": {
    "id": { "type": "integer", "example": 10 },
    "name": { "type": "string" }
  }
}
```

Run:

```bash
mockserv start product.json --port 8080
```

Endpoints created automatically:

- `GET /products`
- `POST /products`
- `GET /products/{id}`
- `PUT /products/{id}`
- `DELETE /products/{id}`

## Custom Response Overrides

Create `overrides.yaml`:

```yaml
# Exact path, method, status
"/pets:get:200":
  - id: 99
    name: Thunder
    tag: dog

# Wildcard method
"/pets:*:200":
  message: fallback
```

Run:

```bash
mockserv start petstore.yaml --responses overrides.yaml
```

## Latency Simulation

Simulate a slow API:

```bash
mockserv start api.yaml --delay 500
```

## Request Logging

Stdout only:

```bash
mockserv start api.yaml --log
```

JSON Lines file:

```bash
mockserv start api.yaml --log --log-file requests.jsonl
```

Each line is a JSON object:

```json
{"timestamp": "2024-01-15T12:00:00+00:00", "method": "GET", "path": "/pets", "status": 200, "duration_ms": 1.234}
```

## Validation

Check if a spec is well-formed:

```bash
mockserv validate petstore.yaml
```

Strict mode (requires `jsonschema`):

```bash
mockserv validate petstore.yaml --strict
```
