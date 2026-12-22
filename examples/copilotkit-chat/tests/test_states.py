"""What the page says when an agent fails."""

import pytest

from chat_app.states import run_error_text


@pytest.mark.parametrize(
    ("code", "help_text"),
    [
        ("model_rate_limited", "openrouter.ai/settings/credits"),
        ("run_failed", "terminal"),
    ],
)
def test_an_error_says_what_to_do(code: str, help_text: str) -> None:
    assert help_text in run_error_text({"code": code, "message": "It failed."})


def test_an_unknown_error_shows_its_own_text() -> None:
    assert run_error_text({"code": "refused", "message": "Not today."}) == "Not today."
