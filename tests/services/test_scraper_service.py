from unittest.mock import MagicMock

import httpx
import pytest

from quotes_app.database.quote_repository import QuoteRepository
from quotes_app.models.quote import Quote
from quotes_app.parsers.quote_parser import BaseQuoteParser
from quotes_app.services.scraper_service import PAGE_INTERVAL_SEC, PageProgress, ScraperService


@pytest.fixture(autouse=True)
def sleep(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    """テストでは実際に待たず、待った回数と秒数だけを記録する"""
    mock = MagicMock()
    monkeypatch.setattr("quotes_app.services.scraper_service.time.sleep", mock)
    return mock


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
    mock_repository.save.return_value = True

    # 3. 新しい仕様に合わせて、モックを注入（DI）してサービスを生成
    service = ScraperService(parser=mock_parser, repository=mock_repository)

    # 4. パイプラインを実行
    service.run_pipeline()

    # 5. 検証（アサーション）
    assert mock_get.call_count == 5  # 5ページ分通信したか
    assert mock_parser.parse.call_count == 5  # 5回パース処理が呼ばれたか


def test_run_pipeline_reports_progress_per_page(monkeypatch: pytest.MonkeyPatch) -> None:
    """1ページごとに、新しく保存できた件数が通知されるかテスト"""
    monkeypatch.setattr(httpx, "get", MagicMock())
    quotes = [Quote("a", "A", []), Quote("b", "B", [])]
    parser = MagicMock(spec=BaseQuoteParser)
    parser.parse.return_value = quotes
    repository = MagicMock(spec=QuoteRepository)
    # 1ページ目の2件だけが新規で、残りは重複
    repository.save.side_effect = [True, True] + [False] * 8

    events: list[PageProgress] = []
    ScraperService(parser, repository).run_pipeline(on_page=events.append)

    assert [e.page for e in events] == [1, 2, 3, 4, 5]
    assert [e.new_count for e in events] == [2, 0, 0, 0, 0]
    assert events[0].quotes == quotes


@pytest.mark.parametrize(
    ("cause", "message"),
    [
        (httpx.ReadTimeout("slow"), "timed out"),
        (httpx.ConnectError("offline"), "Could not get the quotes"),
        (httpx.HTTPStatusError("bad", request=MagicMock(), response=MagicMock(status_code=503)), "status 503"),
    ],
)
def test_run_pipeline_explains_network_errors(
    monkeypatch: pytest.MonkeyPatch, cause: Exception, message: str
) -> None:
    """通信の失敗が、画面に出せる文の例外になるかテスト"""
    monkeypatch.setattr(httpx, "get", MagicMock(side_effect=cause))
    service = ScraperService(MagicMock(spec=BaseQuoteParser), MagicMock(spec=QuoteRepository))
    with pytest.raises(RuntimeError, match=message):
        service.run_pipeline()


def test_run_pipeline_waits_between_pages(monkeypatch: pytest.MonkeyPatch, sleep: MagicMock) -> None:
    """5ページの間に4回だけ待つこと（最初のページの前と、最後のページの後は待たない）"""
    order = MagicMock()
    order.attach_mock(sleep, "sleep")
    monkeypatch.setattr(httpx, "get", order.get)
    parser = MagicMock(spec=BaseQuoteParser)
    parser.parse.return_value = []
    ScraperService(parser, MagicMock(spec=QuoteRepository)).run_pipeline()

    calls = [c for c in order.mock_calls if c[0] in ("get", "sleep")]
    assert [c[0] for c in calls] == ["get", "sleep"] * 4 + ["get"]
    assert all(c.args == (PAGE_INTERVAL_SEC,) for c in calls if c[0] == "sleep")
