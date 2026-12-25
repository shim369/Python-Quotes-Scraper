from quotes_app.models.quote import Quote
from quotes_app.services.quote_filter import filter_quotes

QUOTES = [
    Quote("A day without sunshine", "Steve Martin", ["humor"]),
    Quote("I have not failed", "Thomas A. Edison", ["failure", "inspirational"]),
]


def test_filter_matches_text_author_and_tag() -> None:
    assert filter_quotes(QUOTES, "SUNSHINE") == [QUOTES[0]]
    assert filter_quotes(QUOTES, "edison") == [QUOTES[1]]
    assert filter_quotes(QUOTES, "humor") == [QUOTES[0]]


def test_filter_with_blank_or_unknown_keyword() -> None:
    assert filter_quotes(QUOTES, "  ") == QUOTES
    assert filter_quotes(QUOTES, "zzz") == []
