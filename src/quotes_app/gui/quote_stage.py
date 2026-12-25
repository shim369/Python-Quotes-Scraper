"""名言を1件ずつ大きく見せるキャンバス"""

import math
import time
import tkinter as tk
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from tkinter import font as tkfont
from typing import Literal

import customtkinter as ctk

from quotes_app.gui.text_layout import PlacedWord, largest_fitting_size, wrap_words
from quotes_app.gui.theme import Palette, blend, ease_in_out, ease_out_back, palette_for
from quotes_app.models.quote import Quote

BASE_WIDTH, BASE_HEIGHT = 1120, 760
FRAME_MS = 16

FLOOD_SEC = 0.75  # 次の色が画面を覆うまでの時間
WORDS_START_SEC = 0.5  # 言葉が現れ始めるまでの時間
WORD_SEC = 0.45  # 1語が現れるのにかかる時間
WORD_STEP_SEC = 0.065  # 語と語の間隔
WORDS_TOTAL_SEC = 1.6  # 長い名言でも、最後の語はこの時間内に現れ始める

LINE_HEIGHT = 1.22
QUOTE_SIZES = (54, 48, 42, 37, 32, 28, 24, 21, 18)  # 大きい順に試す
MAX_TICKS = 100  # 位置バーの本数の上限
FETCH_LABEL = "Get latest quotes"
CAP_CENTER = 0.37  # 文字の中心が、ベースラインから文字サイズの何倍上にあるか
FONTS = ("Avenir Next", "Segoe UI", "Noto Sans CJK JP", "Noto Sans", "Helvetica")


@dataclass
class _Paint:
    """操作部品の1要素。円が中心を通過したら新しい配色に切り替える"""

    item: int
    option: str
    x: float
    y: float
    role: str
    switched: bool = False


@dataclass
class _Word:
    item: int
    x: float
    y: float
    delay: float
    done: bool = False


@dataclass
class _HitArea:
    x0: float
    y0: float
    x1: float
    y1: float
    action: Callable[[], None]


class QuoteStage(tk.Canvas):
    """名言・操作ボタン・位置バーを描画し、切り替えのアニメーションを担当する"""

    def __init__(self, master: tk.Misc, on_fetch: Callable[[], None]) -> None:
        super().__init__(master, highlightthickness=0, borderwidth=0, takefocus=True)
        self._on_fetch = on_fetch
        self._quotes: list[Quote] = []
        self._index = 0
        self._from_index = 0
        self._message = ""
        self._status = ""
        self._fetch_label = FETCH_LABEL
        self._fetching = False

        self._now_palette = palette_for(0)
        self._old_palette = self._now_palette
        self._origin = (0.0, 0.0)
        self._radius = math.inf
        self._started = 0.0
        self._timer: str | None = None
        self._resize_timer: str | None = None

        self._paints: list[_Paint] = []
        self._words: list[_Word] = []
        self._hits: list[_HitArea] = []
        self._tick_items: list[int] = []
        self._status_item = 0
        self._flood_item = 0
        self._entry_item = 0
        self._entry_scale = 0.0

        families = set(tkfont.families(self))
        self._family = next((f for f in FONTS if f in families), "TkDefaultFont")
        self._fonts: dict[tuple[str, int, str], tkfont.Font] = {}

        self.search_entry = ctk.CTkEntry(
            self,
            placeholder_text="Search words, author, tag",
            border_width=0,
            corner_radius=0,
            fg_color="#FFFFFF",
            bg_color="#FFFFFF",
            text_color="#1D1D2B",
            placeholder_text_color="#66667A",
        )

        self.bind("<Configure>", self._on_resize)
        self.bind("<Button-1>", self._on_click)
        self.bind("<Motion>", self._on_motion)
        self.bind("<Leave>", lambda _e: self._draw_status())

    # ------------------------------------------------------------------
    # 外から使う操作
    # ------------------------------------------------------------------
    @property
    def flooding(self) -> bool:
        """背景の色が広がっている途中かどうか"""
        return self._timer is not None and time.perf_counter() - self._started < FLOOD_SEC

    def set_quotes(self, quotes: Sequence[Quote], index: int = 0, message: str = "") -> None:
        """表示対象を入れ替えて、index 番目へ切り替える。0件のときは message を出す"""
        self._quotes = list(quotes)
        self._message = message
        self._go(index)

    def step(self, amount: int) -> None:
        if len(self._quotes) > 1:
            self._go((self._index + amount) % len(self._quotes))

    def set_status(self, text: str) -> None:
        self._status = text
        self._draw_status()

    def set_fetching(self, label: str | None) -> None:
        """取得中のボタン表示。None で通常の表示に戻す"""
        self._fetching = label is not None
        self._fetch_label = label or FETCH_LABEL
        self._draw_chrome()

    # ------------------------------------------------------------------
    # 切り替えのアニメーション
    # ------------------------------------------------------------------
    def _go(self, index: int) -> None:
        self._stop()
        self._old_palette = self._now_palette
        self._from_index = self._index
        self._index = min(max(index, 0), max(len(self._quotes) - 1, 0))
        self._now_palette = palette_for(self._index)

        if self.winfo_width() <= 1:  # まだ画面に出ていない（表示されたときに描画される）
            return

        # 今の言葉は残したまま、その上に次の色を円形に広げて覆う
        self.addtag_withtag("old", "now")
        self.dtag("old", "now")
        scale = self._scale()
        self._origin = (self.winfo_width() - 84 * scale, self.winfo_height() - 60 * scale)
        self._radius = 0.0
        ground = self._now_palette.ground
        self._flood_item = self.create_oval(0, 0, 0, 0, fill=ground, outline=ground, tags="flood")
        self._draw_chrome()
        self._draw_words(animate=True)
        self._started = time.perf_counter()
        self._timer = self.after(FRAME_MS, self._tick)

    def _stop(self) -> None:
        """動いている途中なら、色が広がりきった状態にして終える"""
        if self._timer is not None:
            self.after_cancel(self._timer)
            self._timer = None
        if not math.isinf(self._radius):
            self._finish_flood()

    def _finish_flood(self) -> None:
        self._radius = math.inf
        self.configure(bg=self._now_palette.ground)
        self.delete("old", "flood")
        self._repaint()

    def _tick(self) -> None:
        elapsed = time.perf_counter() - self._started
        spread = ease_in_out(elapsed / FLOOD_SEC)
        if not math.isinf(self._radius):
            if elapsed >= FLOOD_SEC:
                self._finish_flood()
            else:
                self._radius = spread * self._full_radius()
                x, y, r = *self._origin, self._radius
                self.coords(self._flood_item, x - r, y - r, x + r, y + r)
                self._repaint()
            self._place_ticks(spread)

        moving = self._move_words(elapsed)
        if moving or elapsed < FLOOD_SEC:
            self._timer = self.after(FRAME_MS, self._tick)
        else:
            self._timer = None

    def _move_words(self, elapsed: float) -> bool:
        """言葉を1語ずつ浮かび上がらせる。まだ動く語が残っていれば True"""
        moving = False
        rise = 26 * self._scale()
        for word in self._words:
            if word.done:
                continue
            progress = (elapsed - word.delay) / WORD_SEC
            word.done = progress >= 1
            moving = moving or not word.done
            if progress <= 0:
                continue
            self.coords(word.item, word.x, word.y + rise * (1 - ease_out_back(progress)))
            color = blend(self._now_palette.ground, self._now_palette.ink, progress * 1.4)
            self.itemconfigure(word.item, fill=color, state="normal")
        return moving

    def _full_radius(self) -> float:
        """起点から画面のいちばん遠い角までの距離"""
        x, y = self._origin
        return math.hypot(max(x, self.winfo_width() - x), max(y, self.winfo_height() - y)) + 2

    def _palette_at(self, x: float, y: float) -> Palette:
        """その位置まで次の色が届いていれば新しい配色、まだなら前の配色を返す"""
        reached = math.hypot(x - self._origin[0], y - self._origin[1]) <= self._radius
        return self._now_palette if reached else self._old_palette

    def _repaint(self) -> None:
        for paint in self._paints:
            if not paint.switched and self._palette_at(paint.x, paint.y) is self._now_palette:
                paint.switched = True
                self.itemconfigure(paint.item, {paint.option: _role_color(self._now_palette, paint.role)})

    # ------------------------------------------------------------------
    # 描画
    # ------------------------------------------------------------------
    def _scale(self) -> float:
        """ウィンドウの大きさに合わせた拡大率"""
        ratio = min(self.winfo_width() / BASE_WIDTH, self.winfo_height() / BASE_HEIGHT)
        return min(max(ratio, 0.6), 1.6)

    def _font(self, family: str, size: float, weight: Literal["normal", "bold"] = "bold") -> tkfont.Font:
        key = (family, round(size), weight)
        if key not in self._fonts:
            # 負の値にするとポイントではなくピクセルで指定できる
            self._fonts[key] = tkfont.Font(self, family=family, size=-key[1], weight=weight)
        return self._fonts[key]

    def _centered(self, y: float, font: tkfont.Font) -> float:
        """文字の見た目の中心を y に合わせるための座標

        Tkは行の高さで中央をとるため、フォントによっては上下にずれて見える
        """
        ascent, descent = font.metrics("ascent"), font.metrics("descent")
        return y - ((ascent - descent) / 2 - CAP_CENTER * abs(font.cget("size")))

    def _add(self, item: int, x: float, y: float, **roles: str) -> None:
        """操作部品を登録し、今の位置に合った色で塗る"""
        palette = self._palette_at(x, y)
        for option, role in roles.items():
            self.itemconfigure(item, {option: _role_color(palette, role)})
            self._paints.append(_Paint(item, option, x, y, role, palette is self._now_palette))

    def _pill(self, x0: float, y0: float, x1: float, y1: float) -> int:
        """両端が半円のボタンの形（多角形だと端がギザギザになるため、端の丸い太線で描く）"""
        r = (y1 - y0) / 2
        middle = (y0 + y1) / 2
        return self.create_line(x0 + r, middle, x1 - r, middle, width=y1 - y0, capstyle="round", tags="chrome")

    def _draw_all(self) -> None:
        """アニメーションなしで全体を描き直す（表示直後とサイズ変更時）"""
        self._stop()
        self.delete("now")
        self.configure(bg=self._now_palette.ground)
        self._draw_chrome()
        self._draw_words(animate=False)

    def _draw_chrome(self) -> None:
        """見出し・検索欄・ボタン・位置バーを描く"""
        self.delete("chrome")
        self._paints.clear()
        self._hits.clear()
        self._tick_items.clear()
        if self.winfo_width() <= 1:
            return
        s, width, height = self._scale(), self.winfo_width(), self.winfo_height()
        left, right = 56 * s, width - 56 * s
        top, middle = 36 * s, 58 * s

        font = self._font(self._family, 20 * s)
        title = self.create_text(
            left, self._centered(middle, font), text="Quotes Scraper", anchor="w", font=font, tags="chrome"
        )
        self._add(title, left + 60 * s, middle, fill="ink")

        # 取得ボタン
        x0 = right - 176 * s
        center = (x0 + right) / 2
        self._add(self._pill(x0, top, right, top + 44 * s), center, middle, fill="ink")
        font = self._font(self._family, 15 * s)
        label = self.create_text(
            center, self._centered(middle, font), text=self._fetch_label, font=font, tags="chrome"
        )
        self._add(label, center, middle, fill="ground")
        if not self._fetching:
            self._hits.append(_HitArea(x0, top, right, top + 44 * s, self._on_fetch))

        # 検索欄（白い土台の上に入力欄を重ねる）
        x1 = x0 - 12 * s
        x0 = x1 - 260 * s
        self.itemconfigure(self._pill(x0, top, x1, top + 44 * s), fill="#FFFFFF")
        self._place_search_entry((x0 + x1) / 2, middle)

        if not self._quotes:
            self._status_item = 0
            return

        # 位置バーと前後ボタン
        y = height - 60 * s
        self._draw_arrow(right - 28 * s, y, 1)
        self._draw_arrow(right - 96 * s, y, -1)
        font = self._font(self._family, 16 * s)
        position = self.create_text(
            right - 140 * s,
            self._centered(y, font),
            text=f"{self._index + 1} / {len(self._quotes)}",
            anchor="e",
            font=font,
            tags="chrome",
        )
        self._add(position, right - 165 * s, y, fill="ink")
        for _ in self._quotes[:MAX_TICKS]:
            self._tick_items.append(self.create_rectangle(0, 0, 0, 0, width=0, tags="chrome"))
        self._place_ticks(0.0 if not math.isinf(self._radius) else 1.0)
        for number, item in enumerate(self._tick_items):
            tick_x = self.coords(item)[0]
            self._add(item, tick_x, y, fill="ink" if number == self._tick_of(self._index) else "dim")

        self._status_item = self.create_text(
            left, y - 34 * s, anchor="w", font=self._font(self._family, 14 * s), tags="chrome"
        )
        self._add(self._status_item, left + 80 * s, y - 34 * s, fill="ink")
        self._draw_status()

    def _place_search_entry(self, x: float, y: float) -> None:
        """入力欄は作り直さずに動かす（作り直すと入力中のカーソルが外れるため）"""
        s = self._scale()
        if self._entry_scale != s:
            self._entry_scale = s
            self.search_entry.configure(font=ctk.CTkFont(family=self._family, size=round(15 * s)))
        if not self._entry_item:
            self._entry_item = self.create_window(x, y, window=self.search_entry)
        # 土台も入力欄も白いので、入力欄ごと動かして文字を中央に合わせる
        self.coords(self._entry_item, x, self._centered(y, self._font(self._family, 15 * s, "normal")))
        self.itemconfigure(self._entry_item, width=224 * s, height=30 * s)

    def _draw_arrow(self, x: float, y: float, direction: int) -> None:
        s = self._scale()
        r = 28 * s
        filled = direction > 0
        circle = self.create_oval(x - r, y - r, x + r, y + r, width=0 if filled else 2 * s, tags="chrome")
        if filled:
            self._add(circle, x, y, fill="ink")
        else:
            self._add(circle, x, y, outline="ink")
        tip, back, half = 4 * s * direction, -3.5 * s * direction, 7.5 * s
        points = [(x + back, y - half), (x + tip, y), (x + back, y + half)]
        arrow = self.create_line(
            points,
            width=2.6 * s, capstyle="round", joinstyle="round", tags="chrome",
        )
        self._add(arrow, x, y, fill="ground" if filled else "ink")
        self._hits.append(_HitArea(x - r, y - r, x + r, y + r, lambda: self.step(direction)))

    def _tick_of(self, index: int) -> int:
        """index 番目の名言が、位置バーの何本目に当たるか"""
        return index * len(self._tick_items) // max(len(self._quotes), 1)

    def _place_ticks(self, progress: float) -> None:
        """位置バーを並べる。今の位置の1本だけが長く太くなる"""
        count = len(self._tick_items)
        if not count:
            return
        s = self._scale()
        left, right = 56 * s, self.winfo_width() - (56 + 220) * s
        y = self.winfo_height() - 60 * s
        gap = (6 if count <= 20 else 3) * s
        now, before = self._tick_of(self._index), min(self._tick_of(self._from_index), count - 1)
        grow = 3.0 if count <= 20 else 5.0
        weights = [1.0] * count
        weights[before] += grow * (1 - progress)
        weights[now] += grow * progress
        unit = (right - left - gap * (count - 1)) / sum(weights)
        x = left
        for item, weight in zip(self._tick_items, weights, strict=True):
            half = (3 + 3 * (weight - 1) / grow) * s
            self.coords(item, x, y - half, x + unit * weight, y + half)
            x += unit * weight + gap

    def _draw_status(self, hint: str = "") -> None:
        if self._status_item:
            self.itemconfigure(self._status_item, text=hint or self._status)

    def _draw_words(self, animate: bool) -> None:
        """名言と作者・タグを、入る範囲でいちばん大きく描く"""
        self._words = []
        s, height = self._scale(), self.winfo_height()
        left, max_width = 56 * s, min(self.winfo_width() - 112 * s, 1000 * s)
        area_top, area_bottom = 112 * s, height - 124 * s
        credit_height = 62 * s

        quote = self._quotes[self._index] if self._quotes else None
        words = (quote.text.strip("“”\" ") if quote else self._message).split()
        sizes: tuple[int, ...] = QUOTE_SIZES if quote else (30,)

        def place(size: int) -> list[PlacedWord]:
            measure = self._font(self._family, size * s).measure
            return wrap_words(words, max_width, measure(" "), measure)

        size = largest_fitting_size(
            sizes,
            lambda candidate: place(candidate)[-1].line + 1 if words else 0,
            (area_bottom - area_top - credit_height) / s,
            LINE_HEIGHT,
        )
        placed = place(size)
        line = size * s * LINE_HEIGHT
        block = (placed[-1].line + 1 if placed else 0) * line
        top = area_top + max((area_bottom - area_top - block - credit_height) / 2, 0)

        step = min(WORD_STEP_SEC, WORDS_TOTAL_SEC / max(len(placed), 1))
        for number, word in enumerate(placed):
            self._add_word(
                word.text, left + word.x, top + (word.line + 0.5) * line, self._font(self._family, size * s),
                WORDS_START_SEC + number * step, animate,
            )
        if quote is None:
            return
        y = top + block + 42 * s
        delay = WORDS_START_SEC + len(placed) * step + 0.1
        name_font = self._font(self._family, 24 * s)
        self._add_word(quote.author, left, y, name_font, delay, animate)
        tags_x = left + name_font.measure(quote.author) + 22 * s
        tags_font = self._font(self._family, 16 * s, "normal")
        self._add_word("   ".join(quote.tags), tags_x, y + 2 * s, tags_font, delay + 0.1, animate)

    def _add_word(self, text: str, x: float, y: float, font: tkfont.Font, delay: float, animate: bool) -> None:
        item = self.create_text(
            x, y, text=text, anchor="w", font=font, fill=self._now_palette.ink,
            state="hidden" if animate else "normal", tags="now",
        )
        self._words.append(_Word(item, x, y, delay, done=not animate))

    # ------------------------------------------------------------------
    # マウスとウィンドウの操作
    # ------------------------------------------------------------------
    def _on_resize(self, _event: object) -> None:
        if self._resize_timer is not None:
            self.after_cancel(self._resize_timer)
        self._resize_timer = self.after(30, self._after_resize)

    def _after_resize(self) -> None:
        self._resize_timer = None
        self._draw_all()

    def _tick_at(self, x: float, y: float) -> int | None:
        """マウス位置にある位置バーの、名言の番号を返す"""
        if not self._tick_items or abs(y - (self.winfo_height() - 60 * self._scale())) > 22 * self._scale():
            return None
        for number, item in enumerate(self._tick_items):
            x0, _, x1, _ = self.coords(item)
            if x0 - 3 <= x <= x1 + 3:
                # 本数が名言の数より少ないときは、その1本が受け持つ最初の名言
                return math.ceil(number * len(self._quotes) / len(self._tick_items))
        return None

    def _hit_at(self, x: float, y: float) -> _HitArea | None:
        return next((h for h in self._hits if h.x0 <= x <= h.x1 and h.y0 <= y <= h.y1), None)

    def _on_click(self, event: "tk.Event[tk.Misc]") -> None:
        self.focus_set()
        hit = self._hit_at(event.x, event.y)
        if hit:
            hit.action()
            return
        index = self._tick_at(event.x, event.y)
        if index is not None and index != self._index:
            self._go(index)

    def _on_motion(self, event: "tk.Event[tk.Misc]") -> None:
        index = self._tick_at(event.x, event.y)
        self.configure(cursor="hand2" if index is not None or self._hit_at(event.x, event.y) else "")
        self._draw_status(self._quotes[index].author if index is not None else "")


def _role_color(palette: Palette, role: str) -> str:
    if role == "ground":
        return palette.ground
    if role == "dim":
        return blend(palette.ground, palette.ink, 0.45)
    return palette.ink
