# openclaw-maintenance

Minimal Python starter project managed with **uv**.

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)

## Setup

```bash
uv sync --dev
```

## Run

```bash
uv run python main.py
```

## Dev checks

```bash
uv run ruff check .
uv run ty check .
uv run pytest
```

## Dependency management

```bash
# add runtime dependency
uv add <package>

# add development dependency
uv add --dev <package>
```
