import customtkinter as ctk

from quotes_app.database.quote_repository import SQLiteQuoteRepository
from quotes_app.parsers.quote_parser import QuoteParser
from quotes_app.services.scraper_service import ScraperService

ctk.set_appearance_mode("Light")


class QuotesApp(ctk.CTk):  # type: ignore[misc]

    def __init__(
        self,
        scraper_service: ScraperService,
        repository: SQLiteQuoteRepository,
    ) -> None:
        super().__init__()

        self.scraper_service = scraper_service
        self.repository = repository
        self.parser = QuoteParser()

        self.title("Python Quote Scraper")
        self.geometry("800x800")

        # 全体の背景（クリーム / ビターブラウン）
        self.configure(fg_color=("#F9F6EE", "#231F1D"))

        # 左右分割のレイアウト設定
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)

        # ==========================================
        # 左カラム：操作・検索パネルフレーム
        # ==========================================
        self.left_panel = ctk.CTkFrame(
            master=self,
            width=260,
            corner_radius=10,
            fg_color=("#D9CDBC", "#36302C"),
        )
        self.left_panel.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        label_title = ctk.CTkLabel(
            master=self.left_panel,
            text="名言データ検索・一覧",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=("#4A3B32", "#F4F0EA"),
        )
        label_title.pack(padx=20, pady=(20, 15))

        # 最新データをスクレイピングするボタン
        self.scrape_button = ctk.CTkButton(
            master=self.left_panel,
            text="最新データを取得",
            command=self._on_scrape_clicked,
            width=220,
            height=35,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color=("#2E7D32", "#1B5E20"),
            hover_color=("#1B5E20", "#0D3311"),
            text_color="#FFFFFF",
        )
        self.scrape_button.pack(padx=20, pady=(0, 5))

        # ボタンの真下にシンプルに状態を伝えるステータスラベル
        self.status_label = ctk.CTkLabel(
            master=self.left_panel,
            text="",
            font=ctk.CTkFont(size=12, weight="bold"),
        )
        self.status_label.pack(padx=20, pady=(0, 10))

        self.view_switch = ctk.CTkSegmentedButton(
            master=self.left_panel,
            values=["全件一覧", "検索結果"],
            command=self._on_view_changed,
            fg_color=("#C7B9A5", "#231F1D"),
            selected_color=("#BD6B42", "#9E542F"),
            selected_hover_color=("#A35A34", "#824323"),
            unselected_hover_color=("#BAAB97", "#2D2724"),
            text_color=("#4A3B32", "#F4F0EA"),
        )
        self.view_switch.pack(padx=20, pady=10, fill="x")
        self.view_switch.set("全件一覧")

        ctk.CTkLabel(master=self.left_panel, text="", font=("", 1)).pack(pady=5)

        self.entry = ctk.CTkEntry(
            master=self.left_panel,
            placeholder_text="キーワードを入力...",
            width=220,
            fg_color=("#FFFDF9", "#231F1D"),
            border_color=("#B5A693", "#5C5146"),
            text_color=("#4A3B32", "#F4F0EA"),
        )
        self.entry.pack(padx=20, pady=10)

        button = ctk.CTkButton(
            master=self.left_panel,
            text="検索を実行",
            command=self._on_search_clicked,
            width=140,
            fg_color=("#BD6B42", "#9E542F"),
            hover_color=("#A35A34", "#824323"),
            text_color="#FFFFFF",
        )
        button.pack(padx=20, pady=10)

        # ==========================================
        # 右カラム：データ表示エリア
        # ==========================================
        self.display_frame = ctk.CTkScrollableFrame(
            master=self,
            corner_radius=10,
            fg_color=("#D9CDBC", "#36302C"),
        )
        self.display_frame.grid(row=0, column=1, padx=(0, 10), pady=10, sticky="nsew")

        self.content_label = ctk.CTkLabel(
            master=self.display_frame,
            text="",
            justify="left",
            anchor="nw",
            wraplength=480,
            font=ctk.CTkFont(size=14, weight="normal"),
            text_color=("#4A3B32", "#F4F0EA"),
        )
        self.content_label.pack(padx=15, pady=15, fill="both", expand=True)

        self._last_search_result = (
            "左の検索ボタンを押すと、ここに結果が表示されます"
        )

        # 起動時にデータベースの全件をロードして表示
        self._refresh_list_display()

    def _refresh_list_display(self) -> None:
        """データベースから最新の名言を読み込んで中段の一覧に反映する"""
        lists = self.repository.find_all()

        if not lists:
            self._all_list_text = "まだデータベースに名言はありません"
        else:
            self._all_list_text = f"【保存されている名言全件: {len(lists)}件】\n"
            self._all_list_text += "-----------------------------------\n\n"
            self._all_list_text += "".join(
                f"• {quote.author}: {quote.text}\n\n" for quote in lists
            ).strip()

        if self.view_switch.get() == "全件一覧":
            self.content_label.configure(text=self._all_list_text)

    def _on_scrape_clicked(self) -> None:
        """ボタン押下でスクレイピング・パース・DB保存・画面更新を連動実行する"""
        # 開始時に前回のステータスをクリアし、ボタンを取得中にする
        self.status_label.configure(text="")
        self.scrape_button.configure(state="disabled", text="取得中...")
        self.update()

        try:
            html_pages = self.scraper_service.fetch_quotes()

            for html_text in html_pages:
                quotes = self.parser.parse(html_text)
                for quote in quotes:
                    self.repository.save(quote)

            # 右側の表示を「全件一覧」に戻して最新データに更新
            self.view_switch.set("全件一覧")
            self._refresh_list_display()

            # 左側のボタンの下に、シンプルかつ分かりやすく「取得完了」を出す
            self.status_label.configure(
                text="✓ 最新データの取得完了",
                text_color=("#2E7D32", "#81C784"),  # 成功を表すグリーン
            )

        except RuntimeError as e:
            # 致命的な通信エラーなどは、見落とさないように右側に大きく出します
            error_text = (
                f"⚠️ データの取得中にエラーが発生しました。\n\n"
                f"【原因】: {e}\n\n"
                f"ログファイルを確認するか、時間をおいて再度お試しください。"
            )
            self.content_label.configure(text=error_text)
            self.status_label.configure(
                text="✕ 取得失敗",
                text_color=("#C62828", "#E57373"),  # エラーを表すレッド
            )

        finally:
            self.scrape_button.configure(state="normal", text="最新データを取得")

    def _on_view_changed(self, value: str) -> None:
        """左のセグメントボタンが切り替わった時の処理"""
        if value == "全件一覧":
            self.content_label.configure(text=self._all_list_text)
        elif value == "検索結果":
            self.content_label.configure(text=self._last_search_result)

    def _on_search_clicked(self) -> None:
        """検索ボタンが押された時の処理"""
        try:
            input_quote = self.entry.get().strip()
            all_quotes = self.repository.find_all()

            if not input_quote:
                filtered_quotes = all_quotes
                result_title = f"検索結果: 全件（{len(filtered_quotes)}件）を表示中\n"
            else:
                filtered_quotes = [
                    q for q in all_quotes if input_quote.lower() in q.text.lower()
                ]
                result_title = f"検索結果: {len(filtered_quotes)} 件\n"

            if not filtered_quotes:
                display_text = result_title + "\n一致する名言が見つかりませんでした。"
            else:
                display_text = result_title + "-----------------------------------\n\n"
                display_text += "\n\n".join(
                    [f"• {q.text}\n  — {q.author}" for q in filtered_quotes]
                )

            self._last_search_result = display_text
            self.view_switch.set("検索結果")
            self.content_label.configure(text=display_text)

        except RuntimeError as e:
            error_text = (
                f"エラーが発生しました\n\n{e}\n\n名言が正しいか確認してください。"
            )
            self._last_search_result = error_text
            self.view_switch.set("検索結果")
            self.content_label.configure(text=error_text)
