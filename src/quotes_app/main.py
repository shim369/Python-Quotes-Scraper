from quotes_app.database.quote_repository import SQLiteQuoteRepository
from quotes_app.models.quote import Quote
from quotes_app.parsers.quote_parser import QuoteParser
from quotes_app.services.scraper_service import ScraperService
from quotes_app.utils.logger import setup_logger


def main() -> None:
    setup_logger()
    repository = SQLiteQuoteRepository()
    repository.create_table()
    service = ScraperService()
    # 全ページのデータを1つのリストに集約
    parser = QuoteParser()
    html_pages = service.fetch_quotes()
    all_quotes: list[Quote] = []
    for page_html in html_pages:
        # パース結果（list[Quote]）を全体のリストに合流させる
        all_quotes.extend(parser.parse(page_html))

    # 名言のテキスト(q.text)をキーにすることで、重複が自動的に上書きされて消えます
    unique_quotes = list({q.text: q for q in all_quotes}.values())

    print(f"総取得件数（重複除去前）: {len(all_quotes)}")
    print(f"総取得件数（重複除去後）: {len(unique_quotes)}")

    for quote in unique_quotes:
        repository.save(quote)

    saved_quotes: list[Quote] = repository.find_all()
    print(saved_quotes[:3])

if __name__ == "__main__":
    main()
