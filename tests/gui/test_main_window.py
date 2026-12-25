import sqlite3
import tkinter as tk
from collections.abc import Generator
from typing import Any
from unittest.mock import MagicMock

import pytest

from quotes_app.database.quote_repository import SQLiteQuoteRepository
from quotes_app.gui.main_window import QuotesApp
from quotes_app.models.quote import Quote
from quotes_app.services.scraper_service import ScraperService


@pytest.fixture
def app() -> Generator[QuotesApp, None, None]:
    conn = sqlite3.connect(":memory:")
    repository = SQLiteQuoteRepository(conn=conn)
    for name in "abc":
        repository.save(Quote(name, name, []))
    try:
        window = QuotesApp(MagicMock(spec=ScraperService), repository)
    except tk.TclError:
        conn.close()
        pytest.skip("画面のない環境ではウィンドウを開けない")
    window.update()
    window.stage._draw_all()
    yield window
    window.destroy()
    conn.close()


def _shown(app: QuotesApp) -> list[str]:
    stage: Any = app.stage
    return [stage.itemcget(i, "text") for i in stage.find_all() if stage.type(i) == "text"]


def test_step_moves_and_wraps_around(app: QuotesApp) -> None:
    assert "1 / 3" in _shown(app)
    app.stage.step(-1)
    assert "3 / 3" in _shown(app)


def test_failed_fetch_after_a_search_shows_every_quote_again(app: QuotesApp) -> None:
    app._keyword = "b"
    app._show([app._all_quotes[1]])
    assert "1 / 1" in _shown(app)
    app._on_fetch()
    app._finish_fetch(RuntimeError("offline"))
    assert "1 / 3" in _shown(app)
    assert "offline" in _shown(app)
