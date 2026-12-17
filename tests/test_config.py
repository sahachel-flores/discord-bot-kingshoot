import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_minimal_settings_use_defaults():
    settings = Settings(_env_file=None, discord_token="token", discord_guild_id=1)
    assert settings.discord_token == "token"
    assert settings.discord_guild_id == 1
    assert settings.database_url == "sqlite+aiosqlite:///./kingshot.db"
    assert settings.officer_user_ids == []
    assert settings.officer_ids == frozenset()
    assert settings.occurrence_horizon_days == 5
    assert settings.log_level == "INFO"


def test_officer_ids_parsing(make_settings):
    settings = make_settings(officer_user_ids=" 111 , 222 ")
    assert settings.officer_user_ids == [111, 222]
    assert settings.officer_ids == frozenset({111, 222})


def test_officer_ids_rejects_non_numeric(make_settings):
    with pytest.raises(ValidationError):
        make_settings(officer_user_ids="123,abc")


def test_officer_ids_rejects_non_positive(make_settings):
    with pytest.raises(ValidationError):
        make_settings(officer_user_ids="0")
    with pytest.raises(ValidationError):
        make_settings(officer_user_ids=[111, -1])


def test_guild_id_rejects_non_numeric(make_settings):
    with pytest.raises(ValidationError):
        make_settings(discord_guild_id="not-an-id")


def test_horizon_out_of_range(make_settings):
    with pytest.raises(ValidationError):
        make_settings(occurrence_horizon_days=0)
    with pytest.raises(ValidationError):
        make_settings(occurrence_horizon_days=31)


def test_log_level_normalized_and_validated(make_settings):
    assert make_settings(log_level="debug").log_level == "DEBUG"
    with pytest.raises(ValidationError):
        make_settings(log_level="verbose")


def test_settings_loads_from_env_file(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "DISCORD_TOKEN=env-token\n"
        "DISCORD_GUILD_ID=42\n"
        "OFFICER_USER_IDS=7, 8\n"
        "OCCURRENCE_HORIZON_DAYS=4\n"
        "LOG_LEVEL=debug\n"
    )
    settings = Settings(_env_file=env_file)
    assert settings.discord_token == "env-token"
    assert settings.discord_guild_id == 42
    assert settings.officer_user_ids == [7, 8]
    assert settings.officer_ids == frozenset({7, 8})
    assert settings.occurrence_horizon_days == 4
    assert settings.log_level == "DEBUG"
