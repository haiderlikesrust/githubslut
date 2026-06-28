# GitHub → Telegram Notification Bot

Receives GitHub webhooks for pushes, pull requests, issues, releases, and other repo events, then posts formatted notifications to a Telegram group.

## Requirements

- A VPS with Docker and Docker Compose
- A public HTTPS URL (GitHub webhooks require HTTPS)
- A Telegram bot token ([@BotFather](https://t.me/BotFather))
- A Telegram group where the bot can post messages

## Quick start

### 1. Telegram setup

1. Open [@BotFather](https://t.me/BotFather) in Telegram and create a new bot (`/newbot`).
2. Copy the bot token.
3. Add the bot to your target group.
4. Send any message in the group.
5. Get the group chat ID:

```bash
curl "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates"
```

Look for `"chat":{"id":-1001234567890,...}` — group IDs are negative numbers.

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env`:

| Variable | Description |
|----------|-------------|
| `TELEGRAM_BOT_TOKEN` | Token from BotFather |
| `TELEGRAM_CHAT_ID` | Group chat ID (e.g. `-1001234567890`) |
| `GITHUB_WEBHOOK_SECRET` | A long random string you choose (must match GitHub webhook config) |
| `ALLOWED_REPOS` | Optional comma-separated list like `owner/repo1,owner/repo2`. Leave empty to accept all repos. |
| `PORT` | Server port (default `8000`) |

### 3. Run with Docker

```bash
docker compose up -d --build
```

Health check:

```bash
curl http://localhost:8000/health
```

### 4. HTTPS reverse proxy (required for GitHub)

GitHub will not deliver webhooks to plain HTTP URLs. Put Caddy or Nginx in front of the container.

**Caddy example** (`/etc/caddy/Caddyfile`):

```
yourdomain.com {
    reverse_proxy localhost:8000
}
```

Then reload Caddy. It will obtain a Let's Encrypt certificate automatically.

Open firewall ports 80 and 443 on your VPS.

### 5. GitHub webhook setup

#### Option A: Per-repo webhooks

For each repo you want to watch:

1. Go to **Settings → Webhooks → Add webhook**
2. **Payload URL:** `https://yourdomain.com/webhook`
3. **Content type:** `application/json`
4. **Secret:** same value as `GITHUB_WEBHOOK_SECRET` in your `.env`
5. **Events:** choose "Send me everything" or select:
   - Pushes
   - Pull requests
   - Issues
   - Issue comments
   - Releases
   - Branch or tag creation
   - Branch or tag deletion

#### Option B: Organization webhook (all org repos)

1. Go to your org **Settings → Webhooks → Add webhook**
2. Use the same URL, secret, and events as above
3. Set `ALLOWED_REPOS` in `.env` to limit which repos trigger notifications

When the webhook is saved, GitHub sends a `ping` event. You should see a **Webhook connected** message in your Telegram group.

## Supported events

| Event | Notification |
|-------|----------------|
| `push` | Branch, pusher, commit count, compare link |
| `pull_request` | Opened, closed, merged, reopened, updated |
| `issues` | Opened, closed, reopened |
| `issue_comment` | New comment on issue or PR |
| `release` | Published release |
| `create` | New branch or tag |
| `delete` | Branch or tag deleted |
| `ping` | Webhook connection confirmation |

Other events are ignored.

## Local development (without Docker)

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

For local testing, use a tunnel like [ngrok](https://ngrok.com/) to expose HTTPS:

```bash
ngrok http 8000
```

Use the ngrok HTTPS URL as your GitHub webhook payload URL.

## Project structure

```
app/
├── main.py        # FastAPI routes (/webhook, /health)
├── config.py      # Environment settings
├── github.py      # Signature verification + repo filter
├── formatters.py  # Event → Telegram message
└── telegram.py    # Telegram Bot API client
```

## Security

- Webhook signatures are verified on every request (HMAC SHA-256).
- Never commit your `.env` file.
- Use `ALLOWED_REPOS` to restrict which repositories can trigger notifications.
