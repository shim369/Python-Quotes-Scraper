import httpx

from quotes_app.utils.logger import get_logger

logger = get_logger(__name__)

class ScraperService:
    def fetch_quotes(self) -> list[str]:
        list_res: list[str] = []
        with httpx.Client(timeout=10.0) as client:
            try:
                for page_num in range(1, 6):
                    url = f'https://quotes.toscrape.com/page/{page_num}/'
                    headers = {
                        'User-Agent': 'QuotesScraper/0.1.0'
                    }

                    logger.info(f"ページ {page_num} の取得を開始します: {url}")
                    response = client.get(url, headers=headers)

                    # ステータスコードがエラー（4xx, 5xx）だった場合に自動で例外が走る
                    response.raise_for_status()

                    list_res.append(response.text)
                    logger.info("HTTP Status: %s", response.status_code)
                    logger.info("HTMLを取得しました")

                return list_res

            except httpx.TimeoutException as e:
                # タイムアウト（応答なし）時の処理
                logger.error(f"通信がタイムアウトしました(10秒): {e}")
                raise RuntimeError(
                    "接続がタイムアウトしました。ネットワークを確認してください。"
                ) from e

            except httpx.HTTPStatusError as e:
                # 404 Not Found や 500 Internal Server Error など
                logger.error(
                    f"サーバーエラーが発生しました(Status: {e.response.status_code}): {e}"
                )
                raise RuntimeError(
                    f"サイトへのアクセスを拒否されました (Status: {e.response.status_code})"
                ) from e

            except httpx.HTTPError as e:
                # その他の一般的なHTTPエラー（リクエストエラーなど）
                logger.error(f"HTTP通信中にエラーが発生しました: {e}")
                raise RuntimeError(
                    f"名言データの取得に失敗しました: {e}"
                ) from e
