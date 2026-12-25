from quotes_app.gui.text_layout import largest_fitting_size, wrap_words


def test_wrap_words_moves_overflowing_word_to_next_line() -> None:
    # 1文字10px、空白10pxとして計算
    placed = wrap_words(["aaa", "bbb", "ccc"], 75, 10, lambda w: len(w) * 10)
    assert [(p.text, p.x, p.line) for p in placed] == [("aaa", 0, 0), ("bbb", 40, 0), ("ccc", 0, 1)]


def test_wrap_words_keeps_too_long_word_on_its_own_line() -> None:
    placed = wrap_words(["a" * 20, "b"], 50, 10, lambda w: len(w) * 10)
    assert [p.line for p in placed] == [0, 1]


def test_largest_fitting_size_picks_biggest_that_fits() -> None:
    assert largest_fitting_size((50, 40, 30), lambda _s: 2, 85, 1.0) == 40
    assert largest_fitting_size((50, 40, 30), lambda _s: 9, 85, 1.0) == 30
