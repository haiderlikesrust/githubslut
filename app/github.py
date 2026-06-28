import hashlib
import hmac


def verify_signature(body: bytes, signature: str | None, secret: str) -> bool:
    if not signature:
        return False
    if not signature.startswith("sha256="):
        return False

    expected = hmac.new(
        secret.encode("utf-8"),
        body,
        hashlib.sha256,
    ).hexdigest()
    received = signature.removeprefix("sha256=")
    return hmac.compare_digest(expected, received)


def is_repo_allowed(repo_name: str, allowed_repos: set[str]) -> bool:
    if not allowed_repos:
        return True
    return repo_name in allowed_repos
