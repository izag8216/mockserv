# mockserv -- PRD v0.1.0

## Problem Statement

Frontend developers and integration testers need mock API servers matching their OpenAPI or JSON Schema specifications. Existing solutions require Node.js (Prism, json-server), Docker (WireMock), or manual stub writing. No Python-native CLI instantly spins up a spec-compliant mock server from a local file using only stdlib.

## Solution Overview

`mockserv` reads OpenAPI 3.x specs or JSON Schema files and launches a local HTTP mock server using only Python's stdlib `http.server`. It generates realistic mock responses from schema examples, type inference, and pattern-based data generation. Supports custom response overrides via YAML, latency simulation, and request logging.

```
mockserv start api.yaml --port 8080 --delay 200
mockserv start schema.json --responses custom-responses.yaml
mockserv validate api.yaml --strict
mockserv logs --output requests.jsonl
```

## Architecture

### System Diagram

```
[CLI] -> [ConfigLoader] -> [SpecParser] -> [RouteRegistry]
                                    |
                              [ResponseGenerator]
                                    |
                            [MockHTTPHandler]
                                    |
                              [RequestLogger]
```

### Directory Structure

```
mockserv/
  src/mockserv/
    __init__.py
    __main__.py          # python -m mockserv entry point
    cli.py               # argparse + command dispatch
    config.py            # response overrides, delay, port
    parser.py            # OpenAPI 3.x / JSON Schema loader
    registry.py          # path -> method -> response mapping
    generator.py         # schema -> realistic mock data
    server.py            # http.server handler + launcher
    logger.py            # request/response logging
  tests/
    unit/                # per-module tests
    integration/         # server spin-up tests
    fixtures/            # sample OpenAPI/JSON Schema files
  examples/
    petstore/            # OpenAPI Petstore mock demo
  docs/
    usage.md
    api.md
  assets/
    header.svg           # original SVG header
  README.md
  README.ja.md
  LICENSE
  CONTRIBUTING.md
  CHANGELOG.md
  pyproject.toml
  .gitignore
  .github/workflows/ci.yml
```

### Technology Choices

| Component | Choice | Rationale |
|-----------|--------|-----------|
| HTTP Server | `http.server` (stdlib) | Zero external dependencies for core runtime |
| CLI | `argparse` (stdlib) | No click/typer dependency |
| YAML Parsing | `PyYAML` | De-facto standard; only external runtime dep |
| JSON Schema Validation | `jsonschema` (optional) | Strict validation mode; graceful fallback |
| Testing | `pytest` | Industry standard |
| Lint/Format | `ruff` | Fast, unified linter/formatter |
| Type Checking | `mypy` | Static analysis for CLI contracts |

### Project Type

CLI Tool (Python package with console script entry point).

## Feature Specifications

### F1: OpenAPI 3.x Spec Loading

- Accept `.yaml`, `.yml`, `.json` files
- Resolve `$ref` references inline (limited to local file)
- Extract paths, methods, responses, and schemas
- **AC1:** `mockserv start petstore.yaml` loads without error
- **AC2:** Missing file produces clear error message with exit code 2

### F2: JSON Schema Support

- Accept JSON Schema draft-07+ files defining a single object/array
- Derive REST-like endpoints from schema title or filename
- **AC1:** `mockserv start user.json` exposes GET/POST `/users`
- **AC2:** Array schema generates list endpoint returning `[]` by default

### F3: Mock Response Generation

- Priority: `example` > `examples` > `default` > type inference
- Type inference rules:
  - `string`: `"string"` or pattern-based (e.g., `"user@example.com"` for email format)
  - `integer`: `0`
  - `number`: `0.0`
  - `boolean`: `true`
  - `array`: `[]`
  - `object`: `{}` (with required fields populated recursively)
- **AC1:** Schema with `example` returns exact example value
- **AC2:** Object with required fields populates all required keys

### F4: Custom Response Overrides (YAML)

- `--responses` flag points to YAML file mapping `path:method:status` -> response body
- Supports JSON body inline or `body` key
- **AC1:** Override file changes specific endpoint response
- **AC2:** Unmapped endpoints still use generated mocks

### F5: Latency Simulation

- `--delay` flag in milliseconds (default 0)
- Applied uniformly before every response
- **AC1:** `--delay 500` adds ~500ms sleep per request

### F6: Request Logging

- `--log` flag enables stdout logging (method, path, status, duration)
- `--log-file` writes JSON Lines format for test assertions
- **AC1:** Log file is valid JSONL with one object per line
- **AC2:** Log includes timestamp, method, path, status code, response time ms

### F7: Validation Mode

- `mockserv validate <spec>` checks spec well-formedness
- `--strict` validates schemas against JSON Schema meta-schema (requires jsonschema)
- **AC1:** Valid spec exits 0
- **AC2:** Invalid spec exits 1 with error details

## Testing Strategy

- **Unit:** parser, generator, registry, config (pytest, target 80%+)
- **Integration:** spin up server on random port, curl endpoints, assert responses (pytest)
- **E2E:** CLI subprocess tests for each command variant
- **Fixtures:** OpenAPI Petstore minimal spec, JSON Schema samples

## CI/CD Pipeline

GitHub Actions `.github/workflows/ci.yml`:
1. Lint with ruff
2. Type check with mypy
3. Test with pytest (Python 3.10, 3.11, 3.12)
4. Build wheel with `python -m build`

## Milestones

| ID | Milestone | Done Criteria | Effort |
|----|-----------|---------------|--------|
| M1 | Core parser + server | `mockserv start` serves basic OpenAPI spec; tests pass | M |
| M2 | CLI + overrides + latency + logging | All CLI flags work; integration tests pass | M |
| M3 | Docs + packaging + README/SVG | README renders, wheel builds, SVG header valid | S |

## Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| `$ref` resolution complex | Limit to local file refs only; document limitation |
| Context exhaustion during build | Use Template mode fallback if needed; save HANDOFF |
| Large spec files slow startup | Parse once at startup; cache registry in memory |

## Out of Scope

- Remote `$ref` resolution (URL-based)
- WebSocket mocking
- Stateful CRUD persistence ( purely static mocks )
- Authentication/authorization simulation
- GUI / web dashboard

## Dependency License Audit

| Dependency | License | Compatible |
|------------|---------|------------|
| PyYAML | MIT | Yes |
| jsonschema (optional) | MIT | Yes |
| pytest | MIT | Dev only |
| ruff | MIT | Dev only |
| mypy | MIT | Dev only |
| build | MIT | Dev only |

All compatible with MIT output license.
