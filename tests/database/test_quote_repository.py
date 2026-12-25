import threading
from pathlib import Path
from typing import Generator

import pytest

from quotes_app.database.quote_repository import SQLiteQuoteRepository
from quotes_app.models.quote import Quote


@pytest.fixture
def in_memory_repo()-> Generator[SQLiteQuoteRepository, None, None]:
    import sqlite3
    # テスト専用にインメモリ接続を作成して注入
    conn = sqlite3.connect(":memory:")
    repo = SQLiteQuoteRepository(conn=conn)
    yield repo
    conn.close()

def test_repository_save_and_find_all(in_memory_repo: SQLiteQuoteRepository) -> None:
    """DBへの保存と、全件取得が正常に機能するかテスト"""
    quote = Quote(
        text="Life is what happens when you're busy making other plans.",
        author="John Lennon",
        tags=["life", "plans"]
    )

    # 保存の実行
    in_memory_repo.save(quote)

    # 取得の実行
    all_quotes = in_memory_repo.find_all()

    assert len(all_quotes) == 1
    assert all_quotes[0].author == "John Lennon"
    assert all_quotes[0].text == "Life is what happens when you're busy making other plans."
    # tagsはDB保存時に文字列（カンマ区切りなど）に変換されて永続化されているケースが多いので、
    # 復元が正しくリストになっているか確認
    assert all_quotes[0].tags == ["life", "plans"]

def test_repository_sql_injection_defense(in_memory_repo: SQLiteQuoteRepository) -> None:
    """シングルクォーテーションなどを含むデータがプレースホルダによって安全に保存できるか検証"""
    malicious_quote = Quote(
        text="Don't cry because it's over.', '', ''); DROP TABLE quotes; --",
        author="Dr. Seuss",
        tags=["life"]
    )

    # SQLインジェクション攻撃を模した文字列が含まれていても、エラーにならず安全に保存できること
    in_memory_repo.save(malicious_quote)
    all_quotes = in_memory_repo.find_all()

    assert len(all_quotes) == 1
    assert "DROP TABLE" in all_quotes[0].text


def test_save_returns_whether_quote_was_new(in_memory_repo: SQLiteQuoteRepository) -> None:
    quote = Quote(text="same", author="someone", tags=[])
    assert in_memory_repo.save(quote) is True
    assert in_memory_repo.save(quote) is False
    assert len(in_memory_repo.find_all()) == 1


def test_repository_can_be_used_from_another_thread(tmp_path: Path) -> None:
    """取得用の別スレッドで保存し、元のスレッドで読み出せること"""
    repo = SQLiteQuoteRepository(str(tmp_path / "quote.db"))
    thread = threading.Thread(target=repo.save, args=(Quote("t", "a", ["x"]),))
    thread.start()
    thread.join()
    assert [q.text for q in repo.find_all()] == ["t"]
    repo.conn.close()
