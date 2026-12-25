# Python Quotes Scraper

[English](README.md) | **日本語**

![メイン画面: 深緑の背景に、マリリン・モンローの名言が大きな黄色い文字で表示されている](docs/images/main.png)

スクレイピング練習用サイト [Quotes to Scrape](https://quotes.toscrape.com/) から名言を集め、1件ずつ大きな文字で見せるデスクトップアプリです。PythonとCustomTkinterで作りました。画面の表示は英語です。

**Python 3 エンジニア認定実践試験**の学習範囲を、Webスクレイピング・GUI・データベースを使ったアプリ開発を通して学ぶために作りました。

## スクリーンショット

1ページ届くたびに、次の色が画面に広がり、言葉が1語ずつ現れて新しい名言に切り替わります。

<img src="docs/images/demo.gif" width="720" alt="5ページ分の名言を取得し、次の名言へ移動する様子">

検索は入力と同時に絞り込みます。長い名言は、画面に収まる大きさに縮めて表示します。

<img src="docs/images/search.png" width="720" alt="loveで検索し、一致した13件を表示した画面">

## 主な機能

- ボタン1つで5ページ分（50件）の名言を取得。サイトに負荷をかけないよう、ページ間に1秒待つ
- 本文・作者・タグをまとめて検索
- 名言をSQLiteに保存し、保存済みのものは自動で除外
- 取得は別スレッドで行うため、アニメーションが止まらない
- 取得にかかった時間を含むログを、コンソールと日ごとのファイルに出力

### 操作方法

| 操作 | 動作 |
|---|---|
| 左右の矢印キー / 右下の丸いボタン | 前後の名言へ移動 |
| 下のバーをクリック | その名言へ移動（マウスを重ねると作者名を表示） |
| Ctrl+F（macOSはCmd+Fも可） | 検索欄へ移動 |
| Esc | 検索を解除 |
| Ctrl+R（macOSはCmd+Rも可） | 最新の名言を取得 |

## 使用技術

| | 技術 |
|---|---|
| 言語 | Python 3.15 |
| GUI | CustomTkinter 6 / Tkinter Canvas |
| HTTPクライアント | httpx |
| HTML解析 | Beautiful Soup 4 |
| データベース | SQLite（`sqlite3`） |
| パッケージ管理 | uv |
| 品質管理 | pytest / Ruff / mypy（strict） / GitHub Actions |

## 起動方法

[uv](https://docs.astral.sh/uv/) が必要です。Python 3.15がなければ、uvが自動でインストールします。

```bash
git clone https://github.com/shim369/Python-Quotes-Scraper.git
cd Python-Quotes-Scraper
uv sync
uv run quotes-app
```

名言は `quote.db` に、ログは `logs/` に、どちらも起動したフォルダに保存されます。

## テストと静的解析

```bash
uv run ruff check .
uv run mypy src tests
uv run pytest
```

テストではHTTP通信をモックするため、実際の通信は発生しません。ウィンドウを開くテストは、CIなど画面のない環境ではスキップします。
GitHub Actionsが、`main` へのpushとpull requestのたびに3つすべてを実行します。

## ディレクトリ構成

```text
src/quotes_app/
├── main.py                      # 起動処理。依存関係を組み立てる
├── gui/
│   ├── main_window.py           # 取得・検索・キー操作
│   ├── quote_stage.py           # 名言の描画とアニメーション
│   ├── text_layout.py           # 折り返しと文字サイズの計算
│   └── theme.py                 # 配色と動きの計算
├── models/
│   └── quote.py                 # 名言1件
├── parsers/
│   └── quote_parser.py          # HTML → 名言
├── services/
│   ├── scraper_service.py       # ページごとの取得・解析・保存
│   └── quote_filter.py          # キーワード検索
├── database/
│   └── quote_repository.py      # 名言の保存（SQLite）
└── utils/                       # ログとデコレータ
tests/
docs/                            # 設計資料
```

パーサーとリポジトリは `ScraperService` に外から渡し（`Protocol` を使った依存性注入）、通信・HTML解析・データベース・画面のコードを分けています。

## 学習したこと

- **Python:** dataclass、`Protocol`、型ヒント、例外処理、デコレータの重ねがけ（`functools.wraps`）、logging、スレッドとキュー
- **設計:** 依存性注入（DI）、Repositoryパターン、責務分離
- **テスト:** pytest、`unittest.mock`、インメモリSQLite

## 今後の改善案

- pytest-covによるカバレッジ測定
- `httpx.AsyncClient` による複数ページの同時取得

## ライセンス

[MIT](LICENSE)
