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

    def __init__(
        self,
        db_name: str = "quote.db",
        conn: sqlite3.Connection | None = None,
    ) -> None:
        self.db_name = db_name
        # ✨ 外から接続が渡されればそれを使い、なければ新しく開いて保持する
        self.conn = conn if conn is not None else sqlite3.connect(self.db_name)
        # 初期化時に自動でテーブルを作成する
        self.create_table()

    def create_table(self) -> None:
        cur = self.conn.cursor()
        sql_query = """
        CREATE TABLE IF NOT EXISTS quotes (
            text TEXT NOT NULL,
            author TEXT NOT NULL,
            tags TEXT NOT NULL
        )
        """
        cur.execute(sql_query)
        self.conn.commit()
        cur.close()

    def save(self, quote: Quote) -> None:
        try:
            # ✨ self.conn をそのまま使うだけ（close判定も不要）
            cur = self.conn.cursor()
            sql = "INSERT INTO quotes(text, author, tags) VALUES (?, ?, ?)"
            tags_str = ",".join(quote.tags)
            values = (quote.text, quote.author, tags_str)
            cur.execute(sql, values)
            self.conn.commit()
            logger.info("名言データを保存しました")
            cur.close()
        except sqlite3.Error as e:
            logger.error("データベースエラーが発生しました: %s", e)

    def find_all(self) -> list[Quote]:
        try:
            cur = self.conn.cursor()
            cur.execute("SELECT text, author, tags FROM quotes")
            rows = cur.fetchall()
            cur.close()

            quotes: list[Quote] = []
            for row in rows:
                tags_raw = row[2]
                tags_list = tags_raw.split(sep=",") if tags_raw else []
                quotes_data = Quote(text=row[0], author=row[1], tags=tags_list)
                quotes.append(quotes_data)
            return quotes

        except sqlite3.Error as e:
            logger.error("データベースエラーが発生しました: %s", e)
            return []
