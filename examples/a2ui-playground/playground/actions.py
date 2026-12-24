"""Answers clicks on the surfaces.

An answer is a list of A2UI messages, here only changes of the data model. The surface
redraws what is bound to the changed data.
"""

import re
from typing import Any, Final

from appkit_a2ui.actions import A2uiAction
from appkit_a2ui.constants import A2UI_VERSION

PLACES: Final = {
    "gate": "Brandenburg Gate: built in 1791, the best-known landmark of the city.",
    "museum": "Museum Island: five museums. Plan half a day.",
    "eastside": "East Side Gallery: 1.3 km of the Berlin Wall, full of murals.",
}
# Only one dot of the domain can match `\.`, so a long wrong value stays fast.
_EMAIL: Final = re.compile(r"[^@\s]+@[^@\s][^@\s.]*\.[^@\s]+")


def answer(action: A2uiAction) -> list[dict[str, Any]]:
    """The messages that show the result of a click."""
    match action.name:
        case "select_place":
            changes = _select_place(str(action.context.get("id", "")))
        case "sign_up":
            changes = _sign_up(action.context.get("form"))
        case _:
            changes = {}
    return [
        update_data(action.surface_id, path, value) for path, value in changes.items()
    ]


def update_data(surface_id: str, path: str, value: Any) -> dict[str, Any]:
    """The message that puts `value` at `path` of the data model."""
    body = {"surfaceId": surface_id, "path": path, "value": value}
    return {"version": A2UI_VERSION, "updateDataModel": body}


def _select_place(place: str) -> dict[str, Any]:
    return {"/selected": place, "/detail": PLACES.get(place, "Unknown place.")}


def _sign_up(form: object) -> dict[str, Any]:
    # The browser sends the values, so they can be anything.
    values = form if isinstance(form, dict) else {}
    name = str(values.get("name") or "").strip()
    email = str(values.get("email") or "").strip()
    errors = {
        "name": "" if name else "Please enter your name.",
        "email": "" if _EMAIL.fullmatch(email) else "Please enter an email address.",
    }
    if any(errors.values()):
        return {"/errors": errors, "/status": "Please correct the marked fields."}
    return {"/errors": errors, "/status": f"Welcome, {name}! Your workspace is ready."}
