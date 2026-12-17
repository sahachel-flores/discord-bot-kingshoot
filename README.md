# Kingshot Alliance Assistant

Discord bot that helps Kingshot alliance officers manage event announcements and send automated reminders to Discord channels.

## Status

Phase 1 — Foundation: bot connects to Discord, syncs the `/hello` command to the development guild, loads settings from `.env`, logs in UTC, and shuts down gracefully.

See `docs/development_plan.md` for the roadmap and `project_description.md` for the full requirements.

## Setup

1. Create and activate a virtual environment:

   ```bash
   python3 -m venv .kingshotEnv
   source .kingshotEnv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements-dev.txt
   ```

3. Copy `.env.example` to `.env` and fill in at least `DISCORD_TOKEN` and `DISCORD_GUILD_ID` (use a development Discord server).

4. Run the bot:

   ```bash
   python -m app.main
   ```

5. Run the tests:

   ```bash
   pytest
   ```

## Architecture

- `app/main.py` — process entry point: loads settings, configures logging, starts the bot, and handles graceful shutdown (SIGINT/SIGTERM).
- `app/bot/` — Discord-facing layer:
  - `client.py` — `KingshotBot`: cog loading, slash-command syncing, and lifecycle logging.
  - `extensions.py` — auto-discovers command cogs in `app/bot/commands/`.
  - `commands/` — one module per command cog (e.g. `hello.py`); each defines a `commands.Cog` and an async `setup(bot)` function.
- `app/core/` — cross-cutting infrastructure:
  - `config.py` — typed `Settings` loaded from `.env` / environment variables.
  - `logging.py` — UTC timestamp logging setup.
- Planned layers (see `docs/development_plan.md`): `app/services/` for business logic, `app/database/` for models, repositories, and sessions, and `app/core/permissions.py` for officer checks. Command handlers stay thin and delegate to services so features are easy to add and unit-test.

### Adding a command cog

Create a module in `app/bot/commands/` (for example `template.py`) containing a `commands.Cog` and an async `setup(bot)` function. It is discovered and loaded automatically on startup; no edits to `main.py` or `client.py` are required.
