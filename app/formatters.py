import html
from typing import Any


def _esc(value: str | None) -> str:
    return html.escape(value or "")


def _link(url: str, label: str) -> str:
    return f'<a href="{_esc(url)}">{_esc(label)}</a>'


def _repo_link(payload: dict[str, Any]) -> str:
    repo = payload.get("repository", {})
    name = repo.get("full_name", "unknown")
    url = repo.get("html_url", "")
    return _link(url, name) if url else _esc(name)


def format_event(event_type: str, payload: dict[str, Any]) -> str | None:
    formatters = {
        "ping": _format_ping,
        "push": _format_push,
        "pull_request": _format_pull_request,
        "issues": _format_issues,
        "issue_comment": _format_issue_comment,
        "release": _format_release,
        "create": _format_create,
        "delete": _format_delete,
    }
    formatter = formatters.get(event_type)
    if formatter is None:
        return None
    return formatter(payload)


def _format_ping(payload: dict[str, Any]) -> str:
    repo = payload.get("repository", {})
    name = repo.get("full_name", "unknown")
    url = repo.get("html_url", "")
    repo_line = _link(url, name) if url else _esc(name)
    return f"<b>Webhook connected</b>\nRepo: {repo_line}"


def _format_push(payload: dict[str, Any]) -> str:
    ref = payload.get("ref", "")
    branch = ref.removeprefix("refs/heads/") if ref.startswith("refs/heads/") else ref
    pusher = payload.get("pusher", {}).get("name", "unknown")
    commits = payload.get("commits", [])
    commit_count = len(commits)
    compare_url = payload.get("compare", "")

    lines = [
        f"<b>Push</b> to <code>{_esc(branch)}</code> in {_repo_link(payload)}",
        f"by <b>{_esc(pusher)}</b> — {commit_count} commit{'s' if commit_count != 1 else ''}",
    ]
    if compare_url:
        lines.append(_link(compare_url, "View changes"))
    return "\n".join(lines)


def _format_pull_request(payload: dict[str, Any]) -> str:
    action = payload.get("action", "updated")
    pr = payload.get("pull_request", {})
    number = pr.get("number", "?")
    title = pr.get("title", "Untitled")
    user = pr.get("user", {}).get("login", "unknown")
    url = pr.get("html_url", "")

    action_labels = {
        "opened": "opened",
        "closed": "merged" if pr.get("merged") else "closed",
        "reopened": "reopened",
        "synchronize": "updated",
        "edited": "edited",
        "ready_for_review": "marked ready for review",
        "converted_to_draft": "converted to draft",
    }
    action_text = action_labels.get(action, action)

    lines = [
        f"<b>Pull Request #{number}</b> {action_text} in {_repo_link(payload)}",
        f"<b>{_esc(title)}</b>",
        f"by <b>{_esc(user)}</b>",
    ]
    if url:
        lines.append(_link(url, "View PR"))
    return "\n".join(lines)


def _format_issues(payload: dict[str, Any]) -> str:
    action = payload.get("action", "updated")
    issue = payload.get("issue", {})
    number = issue.get("number", "?")
    title = issue.get("title", "Untitled")
    user = issue.get("user", {}).get("login", "unknown")
    url = issue.get("html_url", "")

    lines = [
        f"<b>Issue #{number}</b> {action} in {_repo_link(payload)}",
        f"<b>{_esc(title)}</b>",
        f"by <b>{_esc(user)}</b>",
    ]
    if url:
        lines.append(_link(url, "View issue"))
    return "\n".join(lines)


def _format_issue_comment(payload: dict[str, Any]) -> str:
    issue = payload.get("issue", {})
    comment = payload.get("comment", {})
    number = issue.get("number", "?")
    title = issue.get("title", "Untitled")
    user = comment.get("user", {}).get("login", "unknown")
    url = comment.get("html_url", "")

    is_pr = "pull_request" in issue
    kind = "Pull Request" if is_pr else "Issue"

    lines = [
        f"<b>New comment</b> on {kind} #{number} in {_repo_link(payload)}",
        f"<b>{_esc(title)}</b>",
        f"by <b>{_esc(user)}</b>",
    ]
    if url:
        lines.append(_link(url, "View comment"))
    return "\n".join(lines)


def _format_release(payload: dict[str, Any]) -> str:
    action = payload.get("action", "published")
    release = payload.get("release", {})
    tag = release.get("tag_name", "unknown")
    name = release.get("name") or tag
    user = release.get("author", {}).get("login", "unknown")
    url = release.get("html_url", "")

    lines = [
        f"<b>Release</b> {action} in {_repo_link(payload)}",
        f"<b>{_esc(name)}</b> (<code>{_esc(tag)}</code>)",
        f"by <b>{_esc(user)}</b>",
    ]
    if url:
        lines.append(_link(url, "View release"))
    return "\n".join(lines)


def _format_create(payload: dict[str, Any]) -> str:
    ref_type = payload.get("ref_type", "ref")
    ref = payload.get("ref", "unknown")
    sender = payload.get("sender", {}).get("login", "unknown")

    return (
        f"<b>{_esc(ref_type.capitalize())} created</b> in {_repo_link(payload)}\n"
        f"<code>{_esc(ref)}</code>\n"
        f"by <b>{_esc(sender)}</b>"
    )


def _format_delete(payload: dict[str, Any]) -> str:
    ref_type = payload.get("ref_type", "ref")
    ref = payload.get("ref", "unknown")
    sender = payload.get("sender", {}).get("login", "unknown")

    return (
        f"<b>{_esc(ref_type.capitalize())} deleted</b> in {_repo_link(payload)}\n"
        f"<code>{_esc(ref)}</code>\n"
        f"by <b>{_esc(sender)}</b>"
    )
