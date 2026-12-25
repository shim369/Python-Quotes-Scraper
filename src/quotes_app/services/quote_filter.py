from quotes_app.models.quote import Quote


def filter_quotes(quotes: list[Quote], keyword: str) -> list[Quote]:
    """本文・作者・タグのどれかにキーワードを含む名言だけを返す"""
    needle = keyword.strip().lower()
    if not needle:
        return quotes
    return [q for q in quotes if needle in " ".join([q.text, q.author, *q.tags]).lower()]
