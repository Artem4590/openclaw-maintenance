from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def parse_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def starts_with_prefix(body: str, trigger_prefix: str) -> bool:
    if not trigger_prefix:
        return True
    return body.lstrip().startswith(trigger_prefix)


def _base_payload(event_name: str, payload: dict[str, Any]) -> dict[str, Any]:
    repository = payload.get("repository", {})
    sender = payload.get("sender", {})

    return {
        "event_name": event_name,
        "action": payload.get("action"),
        "repository": {
            "full_name": repository.get("full_name"),
            "html_url": repository.get("html_url"),
        },
        "sender": {
            "login": sender.get("login"),
            "type": sender.get("type"),
            "html_url": sender.get("html_url"),
        },
    }


def normalize_event(event_name: str, payload: dict[str, Any]) -> dict[str, Any]:
    normalized = _base_payload(event_name, payload)

    if event_name == "issue_comment":
        issue = payload.get("issue", {})
        comment = payload.get("comment", {})
        normalized["comment"] = {
            "kind": "issue_comment",
            "id": comment.get("id"),
            "body": comment.get("body") or "",
            "html_url": comment.get("html_url"),
        }
        normalized["pull_request"] = {
            "number": issue.get("number"),
            "title": issue.get("title"),
            "html_url": issue.get("html_url"),
            "state": issue.get("state"),
            "is_pull_request": bool(issue.get("pull_request")),
        }
        return normalized

    if event_name == "pull_request_review":
        review = payload.get("review", {})
        pull_request = payload.get("pull_request", {})
        normalized["comment"] = {
            "kind": "pull_request_review",
            "id": review.get("id"),
            "body": review.get("body") or "",
            "html_url": review.get("html_url"),
            "review_state": review.get("state"),
        }
        normalized["pull_request"] = {
            "number": pull_request.get("number"),
            "title": pull_request.get("title"),
            "html_url": pull_request.get("html_url"),
            "state": pull_request.get("state"),
            "draft": pull_request.get("draft"),
            "base_ref": pull_request.get("base", {}).get("ref"),
            "head_ref": pull_request.get("head", {}).get("ref"),
            "is_pull_request": True,
        }
        return normalized

    if event_name == "pull_request_review_comment":
        comment = payload.get("comment", {})
        pull_request = payload.get("pull_request", {})
        normalized["comment"] = {
            "kind": "pull_request_review_comment",
            "id": comment.get("id"),
            "body": comment.get("body") or "",
            "html_url": comment.get("html_url"),
            "path": comment.get("path"),
            "line": comment.get("line"),
            "side": comment.get("side"),
            "diff_hunk": comment.get("diff_hunk"),
        }
        normalized["pull_request"] = {
            "number": pull_request.get("number"),
            "title": pull_request.get("title"),
            "html_url": pull_request.get("html_url"),
            "state": pull_request.get("state"),
            "draft": pull_request.get("draft"),
            "base_ref": pull_request.get("base", {}).get("ref"),
            "head_ref": pull_request.get("head", {}).get("ref"),
            "is_pull_request": True,
        }
        return normalized

    raise ValueError(f"Unsupported event: {event_name}")


def evaluate_dispatch(
    normalized: dict[str, Any],
    *,
    allowed_users: list[str],
    trigger_prefix: str,
) -> dict[str, Any]:
    sender_login = (normalized.get("sender") or {}).get("login") or ""
    comment_body = ((normalized.get("comment") or {}).get("body") or "").strip()
    pull_request = normalized.get("pull_request") or {}

    if not pull_request.get("is_pull_request"):
        return {
            **normalized,
            "should_dispatch": False,
            "skip_reason": "not_pull_request_comment",
        }

    if allowed_users and sender_login not in allowed_users:
        return {
            **normalized,
            "should_dispatch": False,
            "skip_reason": "sender_not_allowed",
            "filters": {
                "allowed_users": allowed_users,
                "trigger_prefix": trigger_prefix,
            },
        }

    if trigger_prefix and not starts_with_prefix(comment_body, trigger_prefix):
        return {
            **normalized,
            "should_dispatch": False,
            "skip_reason": "missing_trigger_prefix",
            "filters": {
                "allowed_users": allowed_users,
                "trigger_prefix": trigger_prefix,
            },
        }

    return {
        **normalized,
        "should_dispatch": True,
        "skip_reason": None,
        "filters": {
            "allowed_users": allowed_users,
            "trigger_prefix": trigger_prefix,
        },
    }


def build_payload(
    event_name: str,
    payload: dict[str, Any],
    *,
    allowed_users: list[str],
    trigger_prefix: str,
) -> dict[str, Any]:
    normalized = normalize_event(event_name, payload)
    return evaluate_dispatch(
        normalized,
        allowed_users=allowed_users,
        trigger_prefix=trigger_prefix,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Normalize GitHub PR comment/review events for downstream routing.",
    )
    parser.add_argument("--event-name", required=True)
    parser.add_argument("--event-path", required=True, type=Path)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--github-output", type=Path)
    parser.add_argument("--allowed-users", default="")
    parser.add_argument("--trigger-prefix", default="")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    payload = json.loads(args.event_path.read_text())
    built = build_payload(
        args.event_name,
        payload,
        allowed_users=parse_csv(args.allowed_users),
        trigger_prefix=args.trigger_prefix.strip(),
    )

    args.output_json.write_text(json.dumps(built, ensure_ascii=False, indent=2) + "\n")

    if args.github_output:
        with args.github_output.open("a", encoding="utf-8") as fh:
            fh.write(f"should_dispatch={'true' if built['should_dispatch'] else 'false'}\n")
            fh.write(f"skip_reason={built['skip_reason'] or ''}\n")
            fh.write(
                f"pr_number={(built.get('pull_request') or {}).get('number') or ''}\n",
            )
            fh.write(
                f"comment_kind={(built.get('comment') or {}).get('kind') or ''}\n",
            )


if __name__ == "__main__":
    main()
