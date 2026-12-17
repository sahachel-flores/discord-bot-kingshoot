from types import SimpleNamespace

from app.core.permissions import is_officer


def test_officer_in_allowlist_is_allowed(make_settings):
    settings = make_settings(officer_user_ids="111,222")
    assert is_officer(SimpleNamespace(id=111), settings) is True


def test_user_not_in_allowlist_is_rejected(make_settings):
    settings = make_settings(officer_user_ids="111,222")
    assert is_officer(SimpleNamespace(id=999), settings) is False


def test_empty_allowlist_allows_nobody(make_settings):
    settings = make_settings(officer_user_ids="")
    assert is_officer(SimpleNamespace(id=111), settings) is False
