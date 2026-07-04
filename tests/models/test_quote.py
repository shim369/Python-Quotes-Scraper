from quotes_app.models.quote import Quote


def test_quote_dataclass_initialization() -> None:
    quote = Quote(text="Test quote", author="Author A", tags=["tag1", "tag2"])
    assert quote.text == "Test quote"
    assert quote.author == "Author A"
    assert quote.tags == ["tag1", "tag2"]

def test_quote_to_dict() -> None:
    quote = Quote(text="Test text", author="Author B", tags=["life"])
    expected = {"text": "Test text", "author": "Author B", "tags": ["life"]}
    assert quote.to_dict() == expected
