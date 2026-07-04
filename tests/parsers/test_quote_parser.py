from quotes_app.parsers.quote_parser import QuoteParser


def test_parse_success() -> None:
    """正常なHTMLから名言、作者、タグを正しく抽出できるかテスト"""
    html_content = """
    <html>
        <body>
            <div class="quote">
                <span class="text">"The world as we have created it..."</span>
                <span>by <small class="author">Albert Einstein</small></span>
                <div class="tags">
                    <a class="tag">change</a>
                    <a class="tag">deep-thoughts</a>
                </div>
            </div>
        </body>
    </html>
    """
    parser = QuoteParser()
    quotes = parser.parse(html_content)

    assert len(quotes) == 1
    assert quotes[0].author == "Albert Einstein"
    assert quotes[0].text == '"The world as we have created it..."'
    assert quotes[0].tags == ["change", "deep-thoughts"]

def test_parse_empty_or_broken_html() -> None:
    """HTML構造が空、あるいは必要なクラス名が存在しない場合の挙動テスト"""
    broken_html = "<html><body><p>名言がどこにもないHTML</p></body></html>"
    parser = QuoteParser()

    # 構造エラー時に空リストを返す仕様か、例外を投げる仕様かに合わせてアサーションを調整してください
    quotes = parser.parse(broken_html)
    assert len(quotes) == 0
