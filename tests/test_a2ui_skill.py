"""The skill lists the arguments of every component, so it must follow the catalog."""

from pathlib import Path

from appkit_a2ui.constants import APPKIT_MANTINE_CATALOG_ID
from appkit_a2ui.prompts import build_a2ui_prompt

SKILLS = Path(__file__).resolve().parent.parent / "agent-plugin" / "skills"
EXPRESS = SKILLS / "appkit-a2ui" / "references" / "express.md"


def test_the_skill_has_the_signatures_of_the_catalog() -> None:
    prompt = build_a2ui_prompt([APPKIT_MANTINE_CATALOG_ID])
    signatures = {line for line in prompt.splitlines() if line.startswith("• ")}

    documented = {
        line for line in EXPRESS.read_text().splitlines() if line.startswith("• ")
    }

    assert signatures
    assert documented == signatures
