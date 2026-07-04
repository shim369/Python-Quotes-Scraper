from unittest.mock import MagicMock

import httpx
import pytest

from quotes_app.database.quote_repository import QuoteRepository
from quotes_app.parsers.quote_parser import BaseQuoteParser
from quotes_app.services.scraper_service import ScraperService


def test_scraper_service_run_pipeline_success(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """ScraperServiceが5ページ分正しく通信し、パーサーとリポジトリを呼び出すかテスト"""
    # 1. httpx.get のレスポンスのモックを作成
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.text = "<html><body>Quotes</body></html>"
    mock_response.raise_for_status.return_value = None

    mock_get = MagicMock(return_value=mock_response)
    monkeypatch.setattr(httpx, "get", mock_get)

    # 2. DI（依存性注入）用のモックオブジェクト（パーサーとリポジトリ）を作成
    # MagicMockを使うことで、任意のインターフェース構造をシミュレートできます
    mock_parser = MagicMock(spec=BaseQuoteParser)
    mock_parser.parse.return_value = []  # 空のリストを返すように設定

    mock_repository = MagicMock(spec=QuoteRepository)
    mock_repository.save.return_value = None

    # 3. 新しい仕様に合わせて、モックを注入（DI）してサービスを生成
    service = ScraperService(parser=mock_parser, repository=mock_repository)

    # 4. パイプラインを実行
    service.run_pipeline()

    # 5. 検証（アサーション）
    assert mock_get.call_count == 5  # 5ページ分通信したか
    assert mock_parser.parse.call_count == 5  # 5回パース処理が呼ばれたか
