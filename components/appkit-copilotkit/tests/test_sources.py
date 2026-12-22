"""The list of web sources below an answer."""

from pydantic_ai.messages import Citation, TextPart, WebCitationSource

from appkit_copilotkit.sources import source_list


def _answer(*sources: WebCitationSource) -> TextPart:
    return TextPart("Hello", citations=[Citation([source]) for source in sources])


def test_an_answer_without_citations_gets_no_list() -> None:
    assert source_list([TextPart("Hello")]) is None


def test_each_source_is_listed_once() -> None:
    page = WebCitationSource("https://example.com/a", title="A [draft]")
    other = WebCitationSource("https://example.com/b")

    found = source_list([_answer(page, other), _answer(page)])

    assert found is not None
    assert found.content.splitlines()[-2:] == [
        "1. [A (draft)](<https://example.com/a>)",
        "2. [https://example.com/b](<https://example.com/b>)",
    ]
