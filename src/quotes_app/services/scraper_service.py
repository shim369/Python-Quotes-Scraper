import httpx

from quotes_app.utils.logger import get_logger

logger = get_logger(__name__)

class ScraperService:
    def fetch_quotes(self) -> str:
        with httpx.Client(timeout=10.0) as client:
            try:
                url = 'https://quotes.toscrape.com/'
                headers = {
                    'User-Agent': 'QuotesScraper/0.1.0'
                }
                response = client.get(url, headers=headers)
                # ステータスコードがエラー（4xx, 5xx）だった場合に自動で例外が走る
                response.raise_for_status()
                logger.info("HTTP Status: %s", response.status_code)
                logger.info("HTMLを取得しました")

                return response.text

            except httpx.HTTPError as e:
                raise RuntimeError(f"HTTP error occurred:{e}") from e
