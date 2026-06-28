import json
import logging

from fastapi import FastAPI, Header, HTTPException, Request

from app.config import settings
from app.formatters import format_event
from app.github import is_repo_allowed, verify_signature
from app.telegram import send_message

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="GitHub Telegram Bot")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/webhook")
async def webhook(
    request: Request,
    x_github_event: str = Header(..., alias="X-GitHub-Event"),
    x_hub_signature_256: str | None = Header(None, alias="X-Hub-Signature-256"),
):
    body = await request.body()

    if not verify_signature(body, x_hub_signature_256, settings.github_webhook_secret):
        raise HTTPException(status_code=401, detail="Invalid signature")

    payload = json.loads(body)

    if x_github_event != "ping":
        repo_name = payload.get("repository", {}).get("full_name", "")
        if not is_repo_allowed(repo_name, settings.allowed_repo_set):
            logger.info("Ignored event from repo not in allowlist: %s", repo_name)
            return {"status": "ignored"}

    message = format_event(x_github_event, payload)
    if message is None:
        logger.info("No formatter for event: %s", x_github_event)
        return {"status": "ignored"}

    try:
        await send_message(message)
    except Exception:
        logger.exception("Failed to send Telegram message for event: %s", x_github_event)

    return {"status": "ok"}
