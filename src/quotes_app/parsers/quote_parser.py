from typing import Protocol

from bs4 import BeautifulSoup

from quotes_app.models.quote import Quote


class BaseQuoteParser(Protocol):
    """パーサーのインターフェース（DI用）"""

    def parse(self, html_text: str) -> list[Quote]:
        ...


class QuoteParser:
    """実際のBeautifulSoupを使った解析クラス"""

    def parse(self, html_text: str) -> list[Quote]:
        soup = BeautifulSoup(html_text, "html.parser")
        quote_elements = soup.select("div.quote")
        quotes: list[Quote] = []

        for element in quote_elements:
            # テキストの抽出
            text_element = element.select_one("span.text")
            text = text_element.get_text() if text_element else ""

            # 作者の抽出
            author_element = element.select_one("small.author")
            author = author_element.get_text() if author_element else ""

            # div.quote の中にある class="tag" の要素をすべて集めてリストにする
            tag_elements = element.select("a.tag")
            tags = [tag.get_text().strip() for tag in tag_elements]

            quote_obj = Quote(text=text, author=author, tags=tags)
            quotes.append(quote_obj)

        return quotes
