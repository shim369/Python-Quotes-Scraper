from bs4 import BeautifulSoup

from quotes_app.models.quote import Quote
from quotes_app.utils.logger import get_logger

logger = get_logger(__name__)

class QuoteParser:
    def parse(self, html_text: str) -> list[Quote]:
        parsed_data: list[Quote] = []
        soup = BeautifulSoup(html_text, "html.parser")

        quote_blocks = soup.find_all("div", class_="quote")

        if not quote_blocks:
            # 1件も取れない＝サイト全体のデザインやクラス名がガラッと変わった可能性が高い
            logger.error(
                "名言ブロック(div.quote)が1件も見つかりません。"
                "HTML構造が大幅に変更された可能性があります。"
            )
            return parsed_data

        for block in quote_blocks:
            try:
                # 子要素（本文や作者）が個別に取れるか？
                text_elem = block.find("span", class_="text")
                author_elem = block.find("small", class_="author")

                # 要素が見つからない(None)場合は、明示的にAttributeErrorを発生させる
                if text_elem is None:
                    raise AttributeError("名言本文の要素(span.text)が見つかりません。")
                if author_elem is None:
                    raise AttributeError("作者の要素(small.author)が見つかりません。")

                quote_obj = Quote(
                    text=text_elem.text.strip(),
                    author=author_elem.text.strip(),
                    tags=[],
                )
                parsed_data.append(quote_obj)

            except AttributeError as e:
                # 1件のデザインが崩れていても、全体を巻き添えにせず、
                # ログを残して次の名言の処理（continue）に進む！
                logger.warning(f"特定の名言データの解析中にスキップが発生しました: {e}")
                continue

        return parsed_data
