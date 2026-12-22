"""The JSX renderers cover every component of the Mantine catalog."""

import re
from pathlib import Path

from appkit_a2ui import components
from appkit_a2ui.catalogs import mantine_catalog_json
from appkit_a2ui.components import (
    A2UI_LIB_DEPENDENCIES,
    a2ui_catalog_var,
    a2ui_surface,
)
from appkit_mantine.maps_base import MAPLIBRE_GL_DEPENDENCY

JSX = Path(components.__file__).with_name("a2ui_mantine.jsx").read_text()


def _renderer_names() -> set[str]:
    body = JSX.split("const renderers = {", 1)[1].split("\n};\n", 1)[0]
    return set(re.findall(r"^  ([A-Z]\w*): ", body, re.MULTILINE))


def test_every_catalog_component_has_a_renderer() -> None:
    catalog = set(mantine_catalog_json()["components"])
    assert catalog <= _renderer_names()


def test_every_renderer_is_in_the_catalog() -> None:
    assert _renderer_names() <= set(mantine_catalog_json()["components"])


def test_every_icon_has_a_jsx_import() -> None:
    icons = mantine_catalog_json()["components"]["Icon"]["properties"]["name"]["enum"]
    for name in icons:
        assert f'"{name}":' in JSX


def test_surface_component_renders_catalog() -> None:
    assert "AppkitA2uiSurface" in str(a2ui_surface("[]", "s", action_url="/x"))
    assert "catalogId" in str(a2ui_catalog_var())


def test_surface_uses_a2ui_web_core_018() -> None:
    assert "@a2ui/web_core@0.18.0" in A2UI_LIB_DEPENDENCIES


def test_maps_work_in_an_app_without_its_own_map() -> None:
    assert MAPLIBRE_GL_DEPENDENCY in A2UI_LIB_DEPENDENCIES


def test_surface_brings_the_mantine_provider() -> None:
    surface = a2ui_surface("[]", "s")
    names = {name for _, name in surface._get_app_wrap_components()}
    assert "MantineProvider" in names
    assert any(dep.startswith("@mantine/core@") for dep in A2UI_LIB_DEPENDENCIES)
