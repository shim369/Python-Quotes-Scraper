import logging
import sys

from quotes_app.database.quote_repository import SQLiteQuoteRepository
from quotes_app.gui.main_window import QuotesApp
from quotes_app.services.scraper_service import ScraperService
from quotes_app.utils.logger import setup_logger

logger = logging.getLogger(__name__)

def main() -> None:
    setup_logger()
    try:
        logger.info("アプリケーションを起動しています...")

        repository = SQLiteQuoteRepository()
        repository.create_table()
        service = ScraperService()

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
