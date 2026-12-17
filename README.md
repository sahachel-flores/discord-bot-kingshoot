# Kingshot Alliance Assistant

Discord bot that helps Kingshot alliance officers manage event announcements and send automated reminders to Discord channels.

## Status

Phase 1 — Foundation: bot connects to Discord, syncs the `/hello` command to the development guild, loads settings from `.env`, logs in UTC, and shuts down gracefully.

See `docs/development_plan.md` for the roadmap and `project_description.md` for the full requirements.

## Setup

1. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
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
