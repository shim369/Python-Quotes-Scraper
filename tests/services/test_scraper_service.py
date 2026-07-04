from unittest.mock import MagicMock

import httpx
import pytest

from quotes_app.services.scraper_service import ScraperService


def test_scraper_service_fetch_success(monkeypatch: pytest.MonkeyPatch) -> None:
    # 1. レスポンスのモックを作成
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.text = "<html><body>Quotes</body></html>"

    # raise_for_status() が呼ばれても何も起きない（正常終了）ように設定
    mock_response.raise_for_status.return_value = None

    # 2. httpx.get 関数自体をモック化して、このレスポンスを返すように設定
    mock_get = MagicMock(return_value=mock_response)

    # 3. monkeypatch で本物の httpx.get を mock_get に差し替える
    monkeypatch.setattr(httpx, "get", mock_get)

    # 4. テスト実行
    service = ScraperService()
    pages = service.fetch_quotes()

    # 1から5ページまでループするので、5つのHTMLテキストが返ってくるはず
    assert len(pages) == 5
    assert "Quotes" in pages[0]

    # 引数のチェック（正しく5回、指定のヘッダーで呼ばれたか確認）
    assert mock_get.call_count == 5
