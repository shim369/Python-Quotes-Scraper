import queue
import threading
import tkinter as tk

import customtkinter as ctk

from quotes_app.database.quote_repository import QuoteRepository
from quotes_app.gui.quote_stage import QuoteStage
from quotes_app.models.quote import Quote
from quotes_app.services.quote_filter import filter_quotes
from quotes_app.services.scraper_service import TOTAL_PAGES, PageProgress, ScraperService
from quotes_app.utils.logger import get_logger

logger = get_logger(__name__)

ctk.set_appearance_mode("Light")

POLL_MS = 60
SEARCH_POLL_MS = 250
EMPTY_MESSAGE = "No quotes yet. Press “Get latest quotes” to collect some."


class QuotesApp(ctk.CTk):  # type: ignore[misc]
    """名言を1件ずつ大きく見せるメインウィンドウ"""

    def __init__(
        self,
        scraper_service: ScraperService,
        repository: QuoteRepository,
    ) -> None:
        super().__init__()

        self.scraper_service = scraper_service
        self.repository = repository

        self.title("Quotes Scraper")
        self.geometry("1120x760")
        self.minsize(900, 620)

        self.stage = QuoteStage(self, on_fetch=self._on_fetch)
        self.stage.pack(fill="both", expand=True)

        self._all_quotes = self.repository.find_all()
        self._keyword = ""
        self._events: queue.Queue[PageProgress | Exception | None] = queue.Queue()
        self._fetching = False
        self._new_total = 0
        self._first_new: Quote | None = None

        self.bind("<Left>", lambda e: self._on_arrow(e, -1))
        self.bind("<Right>", lambda e: self._on_arrow(e, 1))
        self.bind("<Escape>", lambda _e: self._clear_search())
        for modifier in ("Control", "Command") if self.tk.call("tk", "windowingsystem") == "aqua" else ("Control",):
            self.bind(f"<{modifier}-f>", lambda _e: self.stage.search_entry.focus_set())
            self.bind(f"<{modifier}-r>", lambda _e: self._on_fetch())

        self._show(self._all_quotes)
        self.stage.focus_set()
        self.after(SEARCH_POLL_MS, self._watch_search)

    def _show(self, quotes: list[Quote], index: int = 0) -> None:
        if quotes or not self._all_quotes:
            message = EMPTY_MESSAGE
        else:
            message = f"No quotes match “{self._keyword}”."
        self.stage.set_quotes(quotes, index, message)

    # ------------------------------------------------------------------
    # 移動と検索
    # ------------------------------------------------------------------
    def _on_arrow(self, event: "tk.Event[tk.Misc]", amount: int) -> None:
        # 検索欄の中では、矢印キーは文字カーソルの移動に使う
        if not isinstance(event.widget, tk.Entry) and not self._fetching:
            self.stage.step(amount)

    def _clear_search(self) -> None:
        self.stage.focus_set()
        # 空のときに delete を呼ぶと、案内文（プレースホルダー）まで消えてしまう
        if self.stage.search_entry.get():
            self.stage.search_entry.delete(0, "end")

    def _watch_search(self) -> None:
        """入力内容の変化を見張って絞り込む（日本語入力の確定も確実に拾うため）"""
        keyword = self.stage.search_entry.get().strip()
        if keyword != self._keyword and not self._fetching:
            self._keyword = keyword
            self.stage.set_status("")
            self._show(filter_quotes(self._all_quotes, keyword))
        self.after(SEARCH_POLL_MS, self._watch_search)

    # ------------------------------------------------------------------
    # 取得
    # ------------------------------------------------------------------
    def _on_fetch(self) -> None:
        if self._fetching:
            return
        self._fetching = True
        self._new_total = 0
        self._first_new = None
        self._clear_search()
        self.stage.set_status("")
        self.stage.set_fetching(f"Fetching 0 / {TOTAL_PAGES}")
        if self._keyword:
            # 検索欄を空にしたので、絞り込みも解く（取得に失敗しても残らないように）
            self._keyword = ""
            self._show(self._all_quotes)
        # 通信を別スレッドで行い、画面のアニメーションを止めない
        threading.Thread(target=self._fetch_in_background, daemon=True).start()
        self.after(POLL_MS, self._watch_fetch)

    def _fetch_in_background(self) -> None:
        """別スレッドで動く。画面には直接触らず、結果をキューに入れるだけにする"""
        try:
            self.scraper_service.run_pipeline(on_page=self._events.put)
            self._events.put(None)
        except Exception as e:
            logger.error("スクレイピング中にエラーが発生しました: %s", e)
            self._events.put(e)

    def _watch_fetch(self) -> None:
        # 色が広がりきるのを待ってから次のページを見せる
        if not self.stage.flooding:
            try:
                event = self._events.get_nowait()
            except queue.Empty:
                pass
            else:
                if not isinstance(event, PageProgress):
                    self._finish_fetch(event)
                    return
                self._show_page(event)
        self.after(POLL_MS, self._watch_fetch)

    def _show_page(self, progress: PageProgress) -> None:
        """届いたページの最初の名言へめくる"""
        known = set(map(_identity, self._all_quotes))
        fresh = [q for q in progress.quotes if _identity(q) not in known]
        self._all_quotes = self._all_quotes + fresh
        self._new_total += progress.new_count
        if self._first_new is None and fresh:
            self._first_new = fresh[0]
        self.stage.set_fetching(f"Fetching {progress.page} / {progress.total_pages}")
        if progress.quotes:
            self._show(self._all_quotes, self._index_of(progress.quotes[0]))

    def _finish_fetch(self, error: Exception | None) -> None:
        self._fetching = False
        self._all_quotes = self.repository.find_all()
        if error is not None:
            status = str(error)
        elif self._new_total:
            status = f"Saved {self._new_total} new quote{'' if self._new_total == 1 else 's'}"
        else:
            status = f"No new quotes ({len(self._all_quotes)} already saved)"
        self.stage.set_fetching(None)
        self.stage.set_status(status)
        if error is None:
            self._show(self._all_quotes, self._index_of(self._first_new) if self._first_new else 0)
        elif not self._all_quotes:
            self.stage.set_quotes([], message=f"{status} Press “Get latest quotes” to try again.")

    def _index_of(self, quote: Quote) -> int:
        target = _identity(quote)
        return next((i for i, q in enumerate(self._all_quotes) if _identity(q) == target), 0)


def _identity(quote: Quote) -> tuple[str, str]:
    """データベースの一意制約と同じ基準で名言を見分ける"""
    return quote.text, quote.author
