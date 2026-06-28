# クラス設計・モデル設計

## Quote (src/models/quote.py)
役割：名言データ1件を表すエンティティ
責務：
* 名言のテキスト、作者、タグのリストを不変（Immutable）データとして保持する
* 辞書型への変換ヘルパーメソッドを提供する
使用技術：
* dataclass (frozen=True)

---

## QuoteParser (src/parsers/quote_parser.py)
役割：HTML解析・モデル変換
責務：
* 渡されたHTML文字列（RAWデータ）をBeautifulSoupで解析する
* HTMLから名言、作者、タグのテキストを抽出する
* 抽出したデータを `Quote` オブジェクトのリストに変換する
使用技術：
* BeautifulSoup4

---

## QuoteService (src/services/scraper_service.py)
役割：ネットワーク通信および巡回制御
責務：
* `httpx` を用いて、対象サイトから安全にHTMLを取得する
* User-Agentを設定し、クローリング時のマナーに配慮する
* ページネーション（Nextボタン）を検知し、複数ページを巡回する
* 通信エラーやリクエスト失敗時の例外ハンドリングを行う
使用技術：
* httpx

---

## QuoteRepository (src/database/quote_repository.py)
役割：データ永続化（SQLiteとの仲介）
責務：
* `quotes` テーブルなどの作成および管理
* 取得した `Quote` データの重複を排除して保存する
* 作者別、タグ別、お気に入り条件に応じたデータ取得（フィルタリング）
* お気に入り状態の更新
使用技術：
* sqlite3

---

## QuoteApp (src/quotes_app/main.py)
役割：アプリケーション全体の中央制御（DI・責務分離）
責務：
* 各種サービス（Service, Repository, Parser）のインスタンスを管理し、仲介する
* GUIからのイベントを受け取り、ビジネスロジックを実行してUI側に結果を返す

---

## QuoteGui (src/gui/main_window.py)
役割：ユーザーインターフェース（画面描画）
責務：
* CustomTkinterを用いたモダンなウィンドウ、ボタン、テキストエリアの描画
* ユーザーからの入力（検索ワードなど）の受け付け
* リストボックス等への名言一覧表示およびエラー時のダイアログ表示
使用技術：
* CustomTkinter
