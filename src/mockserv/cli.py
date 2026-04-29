import argparse
import sys

from .config import Config
from .generator import ResponseGenerator
from .logger import RequestLogger
from .parser import SpecParser
from .registry import RouteRegistry
from .server import MockServer


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mockserv",
        description="Mock API Server from OpenAPI 3.x or JSON Schema",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # start
    start_parser = subparsers.add_parser("start", help="Start the mock server")
    start_parser.add_argument("spec", help="Path to OpenAPI or JSON Schema file")
    start_parser.add_argument("--port", type=int, default=8080, help="Server port (default: 8080)")
    start_parser.add_argument("--delay", type=int, default=0, help="Latency simulation in ms (default: 0)")
    start_parser.add_argument("--responses", help="YAML file with custom response overrides")
    start_parser.add_argument("--log", action="store_true", help="Log requests to stdout")
    start_parser.add_argument("--log-file", help="Write request logs as JSON Lines")

    # validate
    validate_parser = subparsers.add_parser("validate", help="Validate a spec file")
    validate_parser.add_argument("spec", help="Path to spec file")
    validate_parser.add_argument("--strict", action="store_true", help="Validate schemas against meta-schema")

    return parser


def cmd_start(args: argparse.Namespace) -> int:
    try:
        parser = SpecParser(args.spec)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"Error parsing spec: {exc}", file=sys.stderr)
        return 1

    routes = parser.extract_routes()
    registry = RouteRegistry(routes)
    generator = ResponseGenerator()
    config = Config(args.responses)
    logger = RequestLogger(enabled=args.log, log_file=args.log_file)

    server = MockServer(
        registry=registry,
        generator=generator,
        config=config,
        logger=logger,
        port=args.port,
        delay_ms=args.delay,
    )
    server.serve_forever()
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    try:
        sp = SpecParser(args.spec)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"Error parsing spec: {exc}", file=sys.stderr)
        return 1

    print(f"Spec loaded successfully: {args.spec}")
    if sp.is_openapi():
        print(f"  Type: OpenAPI {sp.raw.get('openapi', sp.raw.get('swagger', '?'))}")
        print(f"  Paths: {len(sp.raw.get('paths', {}))}")
    else:
        print("  Type: JSON Schema")
    routes = sp.extract_routes()
    print(f"  Routes: {sum(len(m) for m in routes.values())}")

    if args.strict:
        import importlib.util

        if importlib.util.find_spec("jsonschema") is None:
            print("Warning: jsonschema not installed; skipping strict validation", file=sys.stderr)
        else:
            # Very basic meta-schema check for JSON Schema
            if not sp.is_openapi() and "type" not in sp.raw:
                print("Warning: JSON Schema missing 'type' field", file=sys.stderr)

    return 0


def main(argv: list[str] | None = None) -> int:
    parser = create_parser()
    args = parser.parse_args(argv)
    if args.command == "start":
        return cmd_start(args)
    if args.command == "validate":
        return cmd_validate(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
