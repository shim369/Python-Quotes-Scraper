from quotes_app.database.quote_repository import SQLiteQuoteRepository
from quotes_app.gui.main_window import QuotesApp
from quotes_app.services.scraper_service import ScraperService
from quotes_app.utils.logger import setup_logger


def main() -> None:
    setup_logger()
    repository = SQLiteQuoteRepository()
    repository.create_table()
    service = ScraperService()

    app = QuotesApp(scraper_service=service, repository=repository)

    app.mainloop()

if __name__ == "__main__":
    main()
