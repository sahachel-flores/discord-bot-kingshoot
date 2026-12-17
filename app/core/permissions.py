"""Officer permission checks for management commands."""

from __future__ import annotations

import discord

from app.core.config import Settings

OFFICER_ONLY_MESSAGE = "Only alliance officers can use this command."


def is_officer(user: discord.abc.User, settings: Settings) -> bool:
    """Return True if the user is in the configured officer allowlist.

    The prototype uses user IDs (owner-only via ``OFFICER_USER_IDS``).
    Discord role checks can be added here later without changing callers.
    """
    return user.id in settings.officer_ids
