import httpx

from quotes_app.database.quote_repository import QuoteRepository
from quotes_app.parsers.quote_parser import BaseQuoteParser
from quotes_app.utils.decorators import action_logger, time_logger
from quotes_app.utils.logger import get_logger

logger = get_logger(__name__)


class ScraperService:

    def __init__(
        self, parser: BaseQuoteParser, repository: QuoteRepository
    ) -> None:
        """依存性を外部から注入する（DI）

        特定のパーサーやDBに依存せず、インターフェースを介して操作する
        """
        self.parser = parser
        self.repository = repository

    @action_logger
    @time_logger
    def run_pipeline(self) -> None:
        """通信 -> 解析 -> 保存 の一連のパイプラインを実行する責務"""
        try:
            for page_num in range(1, 6):
                url = f"https://quotes.toscrape.com/page/{page_num}/"
                headers = {"User-Agent": "QuotesScraper/0.1.0"}

                logger.info(f"ページ {page_num} の取得を開始します: {url}")
                response = httpx.get(url, headers=headers)

                # ステータスコードがエラー（4xx, 5xx）だった場合に自動で例外が走る
                response.raise_for_status()

                logger.info("HTTP Status: %s", response.status_code)
                logger.info("HTMLを取得しました")

                # 注入されたパーサーでHTMLをパースしてQuoteオブジェクトのリストにする
                quotes = self.parser.parse(response.text)

                # 注入されたリポジトリを使ってデータベースへ保存する
                for quote in quotes:
                    self.repository.save(quote)

                logger.info(
                    "ページ %d の解析・保存が完了しました", page_num
                )

        except httpx.TimeoutException as e:
            logger.error("通信がタイムアウトしました(10秒): %s", e)
            raise RuntimeError(
                "接続がタイムアウトしました。ネットワークを確認してください。"
            ) from e

        except httpx.HTTPStatusError as e:
            logger.error(
                "サーバーエラーが発生しました(Status: %d): %s",
                e.response.status_code,
                e,
            )
            raise RuntimeError(
                f"サイトへのアクセスを拒否されました (Status: {e.response.status_code})"
            ) from e

        except httpx.HTTPError as e:
            logger.error("HTTP通信中にエラーが発生しました: %s", e)
            raise RuntimeError(f"名言データの取得に失敗しました: {e}") from e
