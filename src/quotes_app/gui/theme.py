"""配色と、色・動きの計算（Tkに依存しない純粋な関数だけを置く）"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Palette:
    """1枚の名言に使う2色（地の色と文字の色）"""

    ground: str
    ink: str


PALETTES: tuple[Palette, ...] = (
    Palette("#12473A", "#F6E58D"),  # 深緑 / 淡い黄
    Palette("#F2C230", "#2A2350"),  # 山吹 / 濃紺
    Palette("#1F3FA8", "#FFDCCB"),  # 青 / 薄桃
    Palette("#B0301E", "#FFF3D9"),  # 朱 / 生成り
)


def palette_for(index: int) -> Palette:
    """名言の並び順に応じて配色を順番に割り当てる"""
    return PALETTES[index % len(PALETTES)]


def blend(start: str, end: str, amount: float) -> str:
    """start から end へ amount（0〜1）だけ近づけた色を返す"""
    ratio = min(max(amount, 0.0), 1.0)
    channels = []
    for pos in (1, 3, 5):
        a, b = int(start[pos : pos + 2], 16), int(end[pos : pos + 2], 16)
        channels.append(round(a + (b - a) * ratio))
    return "#{:02X}{:02X}{:02X}".format(*channels)


def ease_in_out(t: float) -> float:
    """ゆっくり始まり、ゆっくり止まる"""
    t = min(max(t, 0.0), 1.0)
    return 4 * t**3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def ease_out_back(t: float) -> float:
    """少しだけ行き過ぎてから止まる"""
    t = min(max(t, 0.0), 1.0)
    overshoot = 1.4
    return 1 + (overshoot + 1) * (t - 1) ** 3 + overshoot * (t - 1) ** 2
