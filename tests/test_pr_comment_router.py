from __future__ import annotations

from pr_comment_router import build_payload


def test_issue_comment_on_pull_request_dispatches_when_unfiltered() -> None:
    payload = {
        "action": "created",
        "repository": {
            "full_name": "Artem4590/openclaw-maintenance",
            "html_url": "https://github.com/Artem4590/openclaw-maintenance",
        },
        "sender": {"login": "Artem4590", "type": "User"},
        "issue": {
            "number": 12,
            "title": "Add PR comment routing",
            "html_url": "https://github.com/Artem4590/openclaw-maintenance/pull/12",
            "state": "open",
            "pull_request": {"url": "https://api.github.com/repos/x/pulls/12"},
        },
        "comment": {
            "id": 501,
            "body": "please fix the workflow",
            "html_url": "https://github.com/Artem4590/openclaw-maintenance/pull/12#issuecomment-1",
        },
    }

    result = build_payload("issue_comment", payload, allowed_users=[], trigger_prefix="")

    assert result["should_dispatch"] is True
    assert result["comment"]["kind"] == "issue_comment"
    assert result["pull_request"]["number"] == 12


def test_issue_comment_on_regular_issue_is_skipped() -> None:
    payload = {
        "action": "created",
        "repository": {"full_name": "Artem4590/openclaw-maintenance"},
        "sender": {"login": "Artem4590", "type": "User"},
        "issue": {
            "number": 5,
            "title": "Not a PR",
            "html_url": "https://github.com/Artem4590/openclaw-maintenance/issues/5",
            "state": "open",
        },
        "comment": {"id": 1, "body": "hello", "html_url": "https://example.com/comment"},
    }

    result = build_payload("issue_comment", payload, allowed_users=[], trigger_prefix="")

    assert result["should_dispatch"] is False
    assert result["skip_reason"] == "not_pull_request_comment"


def test_trigger_prefix_filters_comments() -> None:
    payload = {
        "action": "submitted",
        "repository": {"full_name": "Artem4590/openclaw-maintenance"},
        "sender": {"login": "Artem4590", "type": "User"},
        "pull_request": {
            "number": 9,
            "title": "CI",
            "html_url": "https://github.com/Artem4590/openclaw-maintenance/pull/9",
            "state": "open",
            "draft": False,
            "base": {"ref": "master"},
            "head": {"ref": "feature/ci"},
        },
        "review": {
            "id": 77,
            "body": "needs one more change",
            "html_url": "https://github.com/Artem4590/openclaw-maintenance/pull/9#pullrequestreview-77",
            "state": "changes_requested",
        },
    }

    result = build_payload(
        "pull_request_review",
        payload,
        allowed_users=[],
        trigger_prefix="/openclaw",
    )

    assert result["should_dispatch"] is False
    assert result["skip_reason"] == "missing_trigger_prefix"


def test_allowed_users_filter_is_applied() -> None:
    payload = {
        "action": "created",
        "repository": {"full_name": "Artem4590/openclaw-maintenance"},
        "sender": {"login": "someone-else", "type": "User"},
        "pull_request": {
            "number": 10,
            "title": "Review comment",
            "html_url": "https://github.com/Artem4590/openclaw-maintenance/pull/10",
            "state": "open",
            "draft": False,
            "base": {"ref": "master"},
            "head": {"ref": "feature/review"},
        },
        "comment": {
            "id": 91,
            "body": "/openclaw please address this",
            "html_url": "https://github.com/Artem4590/openclaw-maintenance/pull/10#discussion_r91",
            "path": "README.md",
            "line": 42,
            "side": "RIGHT",
            "diff_hunk": "@@ -1,3 +1,3 @@",
        },
    }

    result = build_payload(
        "pull_request_review_comment",
        payload,
        allowed_users=["Artem4590"],
        trigger_prefix="/openclaw",
    )

    assert result["should_dispatch"] is False
    assert result["skip_reason"] == "sender_not_allowed"


def test_review_comment_dispatches_when_filters_match() -> None:
    payload = {
        "action": "created",
        "repository": {"full_name": "Artem4590/openclaw-maintenance"},
        "sender": {"login": "Artem4590", "type": "User"},
        "pull_request": {
            "number": 11,
            "title": "Review comment",
            "html_url": "https://github.com/Artem4590/openclaw-maintenance/pull/11",
            "state": "open",
            "draft": False,
            "base": {"ref": "master"},
            "head": {"ref": "feature/review"},
        },
        "comment": {
            "id": 92,
            "body": "  /openclaw учти этот комментарий",
            "html_url": "https://github.com/Artem4590/openclaw-maintenance/pull/11#discussion_r92",
            "path": "main.py",
            "line": 7,
            "side": "RIGHT",
            "diff_hunk": "@@ -1,3 +1,4 @@",
        },
    }

    result = build_payload(
        "pull_request_review_comment",
        payload,
        allowed_users=["Artem4590"],
        trigger_prefix="/openclaw",
    )

    assert result["should_dispatch"] is True
    assert result["comment"]["kind"] == "pull_request_review_comment"
    assert result["comment"]["path"] == "main.py"
