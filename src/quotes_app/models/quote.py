from dataclasses import dataclass


@dataclass(frozen=True)
class Quote:
    """名言データを保持する不変（Immutable）なデータクラス"""

    text: str
    author: str
    tags: list[str]

    def to_dict(self) -> dict[str, str | list[str]]:
        """辞書型に変換するヘルパーメソッド（後のCSVやSQLite保存で便利）"""
        return {"text": self.text, "author": self.author, "tags": self.tags}
