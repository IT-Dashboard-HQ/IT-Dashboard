# Telegram decisions for IT-Dashboard

Your IT-Dashboard asks before it changes anything sensitive. This plugin brings those requests to your phone: read them in Telegram, then approve, reject or ask back.

**You need [IT-Dashboard](https://github.com/IT-Dashboard-HQ/it-dashboard).** Without it the plugin does nothing.

## Set up

1. Connect Telegram in Hermes and put your own Telegram ID first in the allow list.
2. Run `hermes plugins install telegram-decisions` and restart Hermes.
3. On the computer, open the dashboard: **Settings**, **Password and login**, **Approvals in Telegram**, **Set up**.

IT-Dashboard already ships its own version of this plugin. That one can also decide on risky commands. Use either one, not both.

## How it protects you

- Every decision needs a fresh code from your authenticator app. The dashboard checks it, not the plugin.
- Only the first user in your allow list, and only in the private chat with your bot.
- Requests with hidden credentials can be rejected here, but approved only in the dashboard.
- No answer means nothing happens. After three wrong codes the request is invalid.
- Your code never reaches an agent, a log or a file, and its message is deleted.

It does not touch Hermes's own approvals. Risky commands stay in the dashboard and in Hermes.

## What it accesses

| | |
|---|---|
| Network | `api.telegram.org`, and the dashboard on this computer (`127.0.0.1`) |
| Reads | `it-dashboard/settings.json` and `it-dashboard/approval-token` in your Hermes folder, `TELEGRAM_BOT_TOKEN` and `TELEGRAM_ALLOWED_USERS` through Hermes |
| Writes | state and a log without message text, in its own data folder |
| Background | one task in the Hermes gateway that asks the dashboard for new requests every five seconds |
| Telemetry | none |

The text of a request passes through Telegram. Addresses and credentials are hidden first.

Licence: MIT with Commons Clause, see the main project.
