import pytest

from quotes_app.gui.theme import PALETTES, blend, ease_in_out, ease_out_back, palette_for


def _luminance(color: str) -> float:
    channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def test_blend_reaches_both_ends() -> None:
    assert blend("#000000", "#FFFFFF", 0) == "#000000"
    assert blend("#000000", "#FFFFFF", 0.5) == "#808080"
    assert blend("#000000", "#FFFFFF", 1.4) == "#FFFFFF"  # 範囲外は端の色になる


@pytest.mark.parametrize("ease", [ease_in_out, ease_out_back])
def test_easing_starts_at_zero_and_ends_at_one(ease: object) -> None:
    assert callable(ease)
    assert ease(0) == pytest.approx(0)
    assert ease(1) == pytest.approx(1)


def test_palettes_are_readable_and_cycle() -> None:
    """文字と地の色のコントラスト比が 4.5:1 以上あり、順番に繰り返されること"""
    for palette in PALETTES:
        light, dark = sorted((_luminance(palette.ground), _luminance(palette.ink)), reverse=True)
        assert (light + 0.05) / (dark + 0.05) >= 4.5
    assert palette_for(len(PALETTES)) == palette_for(0)
