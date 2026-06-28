from quotes_app.services.scraper_service import ScraperService
from quotes_app.utils.logger import setup_logger


def main() -> None:
    setup_logger()

    service = ScraperService()
    html = service.fetch_quotes()

    print(html[:500])


if __name__ == "__main__":
    main()
