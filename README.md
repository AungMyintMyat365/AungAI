# AungAI OS Agent

Production-oriented modular AI operating assistant with:
- CLI + Telegram interfaces
- Multi-LLM routing (Ollama, OpenAI, Claude)
- Supabase-backed task/memory/log/approval persistence
- Approval-first execution model for destructive/external writes
- Google Workspace integration (Sheets/Docs + OAuth2)
- System monitoring tools

## Quick Start

1. Create and activate a virtual environment.
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and fill values.
4. Run CLI:
   - `python -m aungai.main task "check system status"`
   - `python -m aungai.main approve` (auto-approve latest pending for current user)
   - `python -m aungai.main approve <task_id>`
   - `python -m aungai.main cancel` (auto-cancel latest pending for current user)
   - `python -m aungai.main cancel <task_id>`
   - `python -m aungai.main model openai`
   - `python -m aungai.main status`
   - `python -m aungai.main logs`
5. Run Telegram worker (optional):
   - `python -m aungai.main telegram`

## Run 24/7 (PC Off) with GitHub + Railway

1. Push project to GitHub.
2. Create a Railway account and choose `New Project` -> `Deploy from GitHub repo`.
3. Select this repository.
4. In Railway project variables, add all required env vars from `.env`:
   - `SUPABASE_URL`
   - `SUPABASE_SERVICE_ROLE_KEY`
   - `TELEGRAM_BOT_TOKEN`
   - `TOKEN_ENCRYPTION_KEY`
   - LLM keys (`OPENAI_API_KEY` and/or `ANTHROPIC_API_KEY`) and other needed values
5. Railway will build using `Dockerfile` and run:
   - `python -m aungai.main telegram`
6. Keep only one Telegram worker running for this bot token:
   - If cloud worker is active, stop your local `telegram` process.

### Deploy Notes
- `railway.toml` and `Dockerfile` are included for this setup.
- Do not commit `.env`.
- Rotate any API keys/tokens previously exposed.

## Run 24/7 (PC Off) with GitHub + Render

1. Push this project to GitHub.
2. In Render, choose `New` -> `Blueprint` and select your repo.
3. Render will detect `render.yaml` and create worker service:
   - `aungai-telegram-worker`
4. In Render dashboard, set secret env vars:
   - `SUPABASE_URL`
   - `SUPABASE_SERVICE_ROLE_KEY`
   - `TELEGRAM_BOT_TOKEN`
   - `TOKEN_ENCRYPTION_KEY`
   - `OPENAI_API_KEY` and/or `ANTHROPIC_API_KEY`
5. Deploy and verify worker logs show:
   - `Application started`

### Render Notes
- Keep only one Telegram worker running for the same token.
- If Render worker is active, stop local `python -m aungai.main telegram`.

## Required Supabase Tables

- `users`
- `tasks`
- `approvals`
- `memory`
- `logs`
- `settings`

Each table should include at least:
- `id` (uuid/text primary key)
- `created_at` (timestamp)
- JSON/text columns used by this app (`payload`, `metadata`, `plan`, etc.)

## Security Notes

- Secrets are loaded from `.env` only.
- Google OAuth tokens are encrypted locally using Fernet (`TOKEN_ENCRYPTION_KEY`).
- Safe mode is on by default.
- Destructive tasks require double confirmation.
