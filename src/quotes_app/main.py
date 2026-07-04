import logging
import sys

from quotes_app.database.quote_repository import SQLiteQuoteRepository
from quotes_app.gui.main_window import QuotesApp
from quotes_app.parsers.quote_parser import QuoteParser
from quotes_app.services.scraper_service import ScraperService
from quotes_app.utils.logger import setup_logger

logger = logging.getLogger(__name__)


def main() -> None:
    setup_logger()
    try:
        logger.info("アプリケーションを起動しています...")

        # 1. 各コンポーネント（部品）の生成
        repository = SQLiteQuoteRepository()
        # (SQLiteQuoteRepositoryの内部の __init__ で自動的に create_table が走る設計に
        #  リファクタリングしたため、ここでの明示的な呼び出しは不要になりました)

        parser = QuoteParser()

        # 2. 依存性の注入（DI）: 生成した部品をScraperServiceに叩き込む
        service = ScraperService(parser=parser, repository=repository)

        # 3. GUIの起動（GUIが内部で名言データを表示・検索するために、repositoryも一緒に渡す）
        app = QuotesApp(scraper_service=service, repository=repository)

        logger.info("メインウィンドウのループを開始します。")
        app.mainloop()

        logger.info("アプリケーションが正常に終了しました。")

    except Exception:
        # アプリ全体がクラッシュするような致命的エラーを最後にここで一網打尽にする
        logger.critical(
            "アプリケーションの起動または実行中に"
            "致命的なエラーが発生しました。",
            exc_info=True,  # これをつけるとエラーの発生場所（スタックトレース）が丸ごとログに出る！
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
