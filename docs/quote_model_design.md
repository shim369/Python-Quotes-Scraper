# クラス設計・モデル設計

パスは `src/quotes_app/` からの相対パスです。

## 全体の構成

```mermaid
flowchart LR
    main["main.py"] --> app["QuotesApp"]
    app --> stage["QuoteStage"]
    app --> filter["filter_quotes"]
    app --> service["ScraperService"]
    app --> repo["SQLiteQuoteRepository"]
    service --> parser["QuoteParser"]
    service --> repo
```

`main.py` が部品を作り、`ScraperService` と `QuotesApp` に渡す（依存性注入）。

---

## Quote (models/quote.py)
役割：名言1件を表すデータ
* 本文・作者・タグを保持する dataclass（`frozen=True`）
* `to_dict()` で辞書に変換する

---

## QuoteParser (parsers/quote_parser.py)
役割：HTMLの解析
* HTML文字列をBeautifulSoupで解析し、`Quote` のリストに変換する
* インターフェースは `BaseQuoteParser`（Protocol）

---

## ScraperService (services/scraper_service.py)
役割：取得・解析・保存の一連の処理
* httpxで1〜5ページ目を順番に取得し、パーサーとリポジトリに渡す
* 1ページ保存するたびに `on_page` を呼び、`PageProgress`（ページ番号・総ページ数・名言・新規件数）を渡す
* 通信の失敗を、画面に表示できる英語の文を持つ `RuntimeError` に変換する
* `action_logger` と `time_logger` で、開始・終了と処理時間をログに残す

---

## filter_quotes (services/quote_filter.py)
役割：キーワード検索
* 本文・作者・タグのどれかにキーワードを含む名言だけを返す関数
* 読み込み済みの一覧を絞り込むため、データベースには問い合わせない

---

## SQLiteQuoteRepository (database/quote_repository.py)
役割：SQLiteへの保存と読み出し
* `quotes` テーブルを作成する
* `save()` は重複を無視して保存し、新しく追加したかどうかを返す
* `find_all()` は全件を返す
* 取得用のスレッドと画面のスレッドの両方から使うため、ロックで同時アクセスを防ぐ
* インターフェースは `QuoteRepository`（Protocol）

---

## QuotesApp (gui/main_window.py)
役割：メインウィンドウと全体の流れ
* キー操作、検索、取得の開始と終了を受け持つ
* 取得は別スレッドで実行し、結果はキュー経由で受け取る。別スレッドから画面には触らない
* 検索欄の内容を250ミリ秒ごとに確認し、変わっていれば絞り込む

---

## QuoteStage (gui/quote_stage.py)
役割：名言の描画とアニメーション
* 名言・検索欄・ボタン・位置バーをCanvasに描く
* 次の配色を円形に広げ、言葉を1語ずつ表示する
* クリックとマウスの動きを受け取る

補助モジュール（どちらもTkに依存せず、単体でテストできる）：
* `gui/text_layout.py`：単語の折り返しと、収まる最大の文字サイズの計算
* `gui/theme.py`：配色と、色や動きの計算

---

## 共通処理 (utils/)
* `logger.py`：コンソールと日ごとのファイルへのログ設定
* `decorators.py`：処理の開始・終了と実行時間を記録するデコレータ
