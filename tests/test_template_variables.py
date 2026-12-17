import pytest

from app.services.errors import InvalidTemplateContentError
from app.services.template_variables import (
    SUPPORTED_VARIABLES,
    UnknownTemplateVariablesError,
    extract_variables,
    find_unknown_variables,
    validate_template_content,
)


def test_supported_variables_match_specification():
    assert set(SUPPORTED_VARIABLES) == {
        "event_name",
        "event_date",
        "event_time",
        "time_until_event",
        "assigned_officer",
    }


def test_extract_variables_returns_names_in_order():
    content = "Hi {event_name} at {event_time} ({event_name})"
    assert extract_variables(content) == ["event_name", "event_time", "event_name"]


def test_validate_accepts_every_supported_variable():
    content = " ".join(f"{{{name}}}" for name in SUPPORTED_VARIABLES)
    validate_template_content(content)


def test_validate_rejects_unknown_variable_with_supported_list():
    with pytest.raises(UnknownTemplateVariablesError) as exc_info:
        validate_template_content("Hello {player_name}")
    exc = exc_info.value
    assert exc.unknown_variables == ["player_name"]
    message = str(exc)
    assert "{player_name}" in message
    assert "{event_name}" in message


def test_validate_reports_all_unknown_variables():
    content = "{bad_one} {event_name} {bad_two} {bad_one}"
    assert find_unknown_variables(content) == ["bad_one", "bad_two"]

    with pytest.raises(UnknownTemplateVariablesError) as exc_info:
        validate_template_content(content)
    assert exc_info.value.unknown_variables == ["bad_one", "bad_two"]
    assert "{bad_one}" in str(exc_info.value)
    assert "{bad_two}" in str(exc_info.value)


def test_validate_rejects_blank_content():
    with pytest.raises(InvalidTemplateContentError):
        validate_template_content("   ")
