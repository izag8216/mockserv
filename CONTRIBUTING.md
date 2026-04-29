# Contributing to mockserv

Thank you for your interest in improving mockserv!

## Development Setup

```bash
git clone https://github.com/izag8216/mockserv.git
cd mockserv
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,strict]"
```

## Running Tests

```bash
pytest -v
```

## Linting & Type Checking

```bash
ruff check src tests
mypy src
```

## Pull Request Process

1. Fork the repository and create a feature branch.
2. Add tests for any new functionality.
3. Ensure all tests pass and linting is clean.
4. Update `CHANGELOG.md` with a brief description of your change.
5. Submit a PR with a clear description and linked issue if applicable.

## Commit Convention

We follow conventional commits:

- `feat:` new feature
- `fix:` bug fix
- `docs:` documentation only
- `test:` adding or correcting tests
- `refactor:` code change that neither fixes a bug nor adds a feature
