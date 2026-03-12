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

## PR comment routing via GitHub Actions

This repository includes `.github/workflows/pr-comment-router.yml` for routing PR discussion events through **GitHub Actions only**.

### What it listens to

- `issue_comment` for top-level PR conversation comments
- `pull_request_review` for full PR reviews
- `pull_request_review_comment` for inline code review comments

### What it does

1. Normalizes the GitHub event payload with `pr_comment_router.py`
2. Filters events using optional repository variables
3. POSTs the normalized JSON to a configured webhook URL

### Repository configuration

Set these values in **Settings → Secrets and variables → Actions**:

#### Required secret

- `OPENCLAW_COMMENT_WEBHOOK_URL` — destination endpoint that should receive normalized PR comment events

#### Optional secret

- `OPENCLAW_COMMENT_WEBHOOK_TOKEN` — bearer token sent as `Authorization: Bearer ...`

#### Optional repository variables

- `OPENCLAW_ALLOWED_USERS` — comma-separated GitHub logins allowed to trigger dispatches, for example `Artem4590`
- `OPENCLAW_TRIGGER_PREFIX` — require comments to start with a command prefix, for example `/openclaw`

### Normalized payload shape

The workflow sends a JSON payload with these top-level keys:

- `event_name`
- `action`
- `repository`
- `sender`
- `pull_request`
- `comment`
- `should_dispatch`
- `skip_reason`
- `filters`

### Local verification

```bash
uv run pytest
uv run ruff check .
uv run ty check .
```
