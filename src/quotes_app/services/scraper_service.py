import httpx


def fetch_data() -> None:
    with httpx.Client() as client:
        response = client.get("https://quotes.toscrape.com/")
        print("Status:", response.status_code)

        # ボディのテキストを取得
        print("Response Body:", response.text)
