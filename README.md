# envfmt

Format `.env` files with consistent key casing, value quoting, and sorting from the command line.

## About

`envfmt` parses common `.env` files and rewrites them with a stable, predictable style. It preserves comments, handles `export` prefixes, and quotes values only when needed.

## Features

- Consistent key casing, defaulting to lowercase
- Automatic quoting for values with spaces or shell-sensitive characters
- Optional alphabetical key sorting
- Preserve, drop, or rewrite comments and blank lines
- In-place rewrite or stdout/diff modes
- Zero runtime dependencies

## Installation

```bash
python -m pip install -e .
```

## Usage

```bash
# format and print to stdout
envfmt .env

# rewrite in place
envfmt -i .env

# write to a new file
envfmt .env -o formatted.env

# keep original key order
envfmt --no-sort .env

# keep original key casing
envfmt --no-lowercase .env

# drop empty values
envfmt --drop-empty .env

# show diff instead of rewriting
envfmt --diff .env
```

## Project Structure

```text
envfmt/
  src/envfmt/__init__.py
  src/envfmt/cli.py
  src/envfmt/formatter.py
  tests/test_envfmt.py
  pyproject.toml
  .github/workflows/ci.yml
```

## Contributing

Issues and pull requests are welcome. Run the test suite with:

```bash
python -m pytest
```

Run the linter with:

```bash
python -m ruff check .
```
