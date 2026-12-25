import time
from collections.abc import Callable
from dataclasses import dataclass

import httpx

from quotes_app.database.quote_repository import QuoteRepository
from quotes_app.models.quote import Quote
from quotes_app.parsers.quote_parser import BaseQuoteParser
from quotes_app.utils.decorators import action_logger, time_logger
from quotes_app.utils.logger import get_logger

logger = get_logger(__name__)

TOTAL_PAGES = 5
TIMEOUT_SEC = 10.0
PAGE_INTERVAL_SEC = 1.0  # サイトに負荷をかけないための、ページ間の待ち時間


@dataclass(frozen=True)
class PageProgress:
    """1ページ分の保存が終わったことを画面側に伝えるデータ"""

    page: int
    total_pages: int
    quotes: list[Quote]
    new_count: int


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
    def run_pipeline(
        self, on_page: Callable[[PageProgress], None] | None = None
    ) -> None:
        """通信 -> 解析 -> 保存 の一連のパイプラインを実行する責務

        on_page を渡すと、1ページ保存するたびに進み具合を受け取れる
        """
        try:
            for page_num in range(1, TOTAL_PAGES + 1):
                if page_num > 1:
                    time.sleep(PAGE_INTERVAL_SEC)

                url = f"https://quotes.toscrape.com/page/{page_num}/"
                headers = {"User-Agent": "QuotesScraper/2.0.0"}

                logger.info(f"ページ {page_num} の取得を開始します: {url}")
                response = httpx.get(url, headers=headers, timeout=TIMEOUT_SEC)

                # ステータスコードがエラー（4xx, 5xx）だった場合に自動で例外が走る
                response.raise_for_status()

                logger.info("HTTP Status: %s", response.status_code)
                logger.info("HTMLを取得しました")

                # 注入されたパーサーでHTMLをパースしてQuoteオブジェクトのリストにする
                quotes = self.parser.parse(response.text)

                # 注入されたリポジトリを使ってデータベースへ保存する
                new_count = sum(self.repository.save(quote) for quote in quotes)

                logger.info(
                    "ページ %d の解析・保存が完了しました", page_num
                )
                if on_page is not None:
                    on_page(PageProgress(page_num, TOTAL_PAGES, quotes, new_count))

        except httpx.TimeoutException as e:
            logger.error("通信がタイムアウトしました(%d秒): %s", TIMEOUT_SEC, e)
            raise RuntimeError(
                "The connection timed out. Please check your network."
            ) from e

        except httpx.HTTPStatusError as e:
            logger.error(
                "サーバーエラーが発生しました(Status: %d): %s",
                e.response.status_code,
                e,
            )
            raise RuntimeError(
                f"The site returned an error (status {e.response.status_code})."
            ) from e

        except httpx.HTTPError as e:
            logger.error("HTTP通信中にエラーが発生しました: %s", e)
            raise RuntimeError("Could not get the quotes. Please check your network.") from e
