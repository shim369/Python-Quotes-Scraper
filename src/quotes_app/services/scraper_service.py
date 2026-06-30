import httpx

from quotes_app.utils.logger import get_logger

logger = get_logger(__name__)

class ScraperService:
    def fetch_quotes(self) -> list[str]:
        with httpx.Client(timeout=10.0) as client:
            try:
                list_res: list[str] = []
                for page_num in range(1, 6):
                    url = f'https://quotes.toscrape.com/page/{page_num}/'
                    headers = {
                        'User-Agent': 'QuotesScraper/0.1.0'
                    }
                    response = client.get(url, headers=headers)
                    # ステータスコードがエラー（4xx, 5xx）だった場合に自動で例外が走る
                    response.raise_for_status()
                    list_res.append(response.text)
                    logger.info("HTTP Status: %s", response.status_code)
                    logger.info("HTMLを取得しました")

                return list_res

            except httpx.HTTPError as e:
                raise RuntimeError(f"HTTP error occurred:{e}") from e
