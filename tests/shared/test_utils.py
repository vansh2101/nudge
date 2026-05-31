import re

from shared.utils import resolve_date


class TestResolveDate:
    @staticmethod
    def test_returns_given_date_unchanged():
        assert resolve_date("15-06-2026") == "15-06-2026"

    @staticmethod
    def test_returns_string_when_none():
        result = resolve_date(None)
        assert isinstance(result, str)

    @staticmethod
    def test_format_is_dd_mm_yyyy_when_none():
        result = resolve_date(None)
        assert re.fullmatch(r"\d{2}-\d{2}-\d{4}", result)
