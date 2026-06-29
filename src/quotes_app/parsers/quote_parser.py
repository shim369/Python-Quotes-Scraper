from bs4 import BeautifulSoup

from quotes_app.models.quote import Quote


class QuoteParser:
    def parse(self, html_text: str) -> list[Quote]:
        soup = BeautifulSoup(html_text, "html.parser")

        quote_items = soup.select("div.quote")
        quotes_list: list[Quote] = []
        for quote_div in quote_items:
            text = ""
            author = ""
            tags: list[str] = []
            text_element = quote_div.select_one("span.text")
            if text_element:
                text = text_element.get_text()

            author_element = quote_div.select_one("small.author")
            if author_element:
                author = author_element.get_text()

            tags_list = quote_div.select("a.tag")
            if tags_list:
                tags = [n.get_text() for n in tags_list]

            quote_data = Quote(text=text, author=author, tags=tags)
            quotes_list.append(quote_data)

        return quotes_list
