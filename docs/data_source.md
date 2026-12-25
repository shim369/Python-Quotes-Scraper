# データソース定義書 (Data Source Definition)

外部APIの代わりに、以下のスクレイピング学習用サイトからデータを取得します。

## 1. 対象サイト
* **名称**: Quotes to Scrape
* **URL**: https://quotes.toscrape.com/
* **目的**: スクレイピングの練習・学習用に公開されているサンドボックスサイト

## 2. 収集対象データとHTML構造 (CSSセレクタ)

| 項目 | CSSセレクタ | 抽出データの型 | 備考 |
| :--- | :--- | :--- | :--- |
| **名言ブロック** | `div.quote` | - | 1ページに複数並ぶ |
| **名言テキスト** | `span.text` | `str` | 前後の引用符（“”）を含めて保存し、表示するときに外す |
| **作者名** | `small.author` | `str` | 例: "Albert Einstein" |
| **タグ一覧** | `a.tag` | `list[str]` | 1つの名言に複数のタグが付く |

テキストや作者の要素がない場合は、空文字として扱います。

## 3. 取得方針
* **対象ページ**: `https://quotes.toscrape.com/page/{番号}/` の1〜5ページ目。ページ数は `TOTAL_PAGES` で固定し、「Next」リンクはたどらない
* **アクセス方法**: 1ページずつ順番に取得し、同時アクセスはしない。サーバーの負荷を抑えるため、ページ間に1秒待つ（`PAGE_INTERVAL_SEC`）
* **User-Agent**: アプリ名とバージョン（`QuotesScraper/2.0.1`）を名乗る
* **タイムアウト**: 10秒（`TIMEOUT_SEC`）
* **失敗したとき**: その時点で取得を中止する。すでに保存したページの名言は残る

## 4. 保存先
起動したフォルダの `quote.db`（SQLite）にある `quotes` テーブル。

| 列 | 型 | 内容 |
| :--- | :--- | :--- |
| `text` | TEXT NOT NULL | 名言の本文 |
| `author` | TEXT NOT NULL | 作者名 |
| `tags` | TEXT NOT NULL | タグをカンマ区切りでつないだ文字列 |

`UNIQUE(text, author)` と `INSERT OR IGNORE` により、同じ名言は二重に保存しません。
