import sqlite3

from quotes_app.models.quote import Quote
from quotes_app.utils.logger import get_logger

logger = get_logger(__name__)

class QuoteRepository:
    def save(self, quote: Quote) -> None:
        raise NotImplementedError

    def find_all(self) -> list[Quote]:
        raise NotImplementedError

class SQLiteQuoteRepository(QuoteRepository):

    def __init__(self, db_name: str = "quote.db", conn: sqlite3.Connection | None = None) -> None:  # noqa: E501
        self.db_name = db_name
        # もし外から conn（接続）が渡されてきたらそれを使い、なければ None
        self._shared_conn = conn

    def _get_connection(self) -> sqlite3.Connection:
        # 共有された接続があればそれを返し、なければ毎回新しく開く
        if self._shared_conn:
            return self._shared_conn
        return sqlite3.connect(self.db_name)

    def create_table(self) -> None:
        conn = self._get_connection()
        cur = conn.cursor()
        sql_query = '''
        CREATE TABLE IF NOT EXISTS quotes (
            text TEXT NOT NULL,
            author TEXT NOT NULL,
            tags TEXT NOT NULL
        )
        '''
        cur.execute(sql_query)
        conn.commit()
        cur.close()
        if not self._shared_conn:
            conn.close()

    def save(self, quote: Quote) -> None:
        try:
            conn = self._get_connection()
            cur = conn.cursor()
            sql = 'INSERT INTO quotes(text, author, tags) VALUES (?, ?, ?)'
            tags_str = ",".join(quote.tags)
            values = (
                quote.text,
                quote.author,
                tags_str
            )
            cur.execute(sql, values)
            conn.commit()
            logger.info("名言データを保存しました")
            cur.close()
            # もし共有接続（テスト環境）なら閉じず、通常（本番環境）なら閉じる
            if not self._shared_conn:
                conn.close()
        except sqlite3.Error as e:
            logger.error("データベースエラーが発生しました: %s", e)

    def find_all(self) -> list[Quote]:
        quotes: list[Quote] = []
        try:
            conn = self._get_connection()
            cur = conn.cursor()
            cur.execute("SELECT * FROM quotes")
            rows = cur.fetchall()
            cur.close()
            if not self._shared_conn:
                conn.close()
            quotes = []
            for row in rows:
                tags_raw = row[2]
                tags_list = row[2].split(sep=',') if tags_raw else []
                quotes_data = Quote(text=row[0], author=row[1], tags=tags_list)
                quotes.append(quotes_data)
            return quotes

        except sqlite3.Error as e:
            logger.error("データベースエラーが発生しました: %s", e)
            return []
