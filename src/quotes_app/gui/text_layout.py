"""名言を単語ごとに配置するための計算（Tkに依存しない）"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class PlacedWord:
    text: str
    x: float
    line: int


def wrap_words(
    words: Sequence[str],
    max_width: float,
    space: float,
    measure: Callable[[str], float],
) -> list[PlacedWord]:
    """単語を左から並べ、max_width を超えたら次の行へ送る"""
    placed: list[PlacedWord] = []
    x, line = 0.0, 0
    for word in words:
        width = measure(word)
        if x > 0 and x + width > max_width:
            x, line = 0.0, line + 1
        placed.append(PlacedWord(word, x, line))
        x += width + space
    return placed


def largest_fitting_size(
    sizes: Sequence[int],
    count_lines: Callable[[int], int],
    max_height: float,
    line_height: float,
) -> int:
    """高さに収まる最大の文字サイズを返す（どれも収まらなければ最小のサイズ）

    sizes は大きい順に渡す
    """
    for size in sizes:
        if count_lines(size) * size * line_height <= max_height:
            return size
    return sizes[-1]
