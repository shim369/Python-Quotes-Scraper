import httpx


def fetch_data() -> str:
    with httpx.Client(timeout=10.0) as client:
        try:
            url = 'https://quotes.toscrape.com/'
            headers = {
                'User-Agent': 'QuotesScraper/0.1.0'
            }
            response = client.get(url, headers=headers)
            # ステータスコードがエラー（4xx, 5xx）だった場合に自動で例外が走る
            response.raise_for_status()
            print("Status:", response.status_code)

            # ボディのテキストを取得
            print("Response Body:", response.text)

            return response.text

        except httpx.HTTPError as e:
            raise RuntimeError(f"HTTP error occurred:{e}") from e
