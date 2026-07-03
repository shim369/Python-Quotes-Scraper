import customtkinter as ctk

from quotes_app.database.quote_repository import SQLiteQuoteRepository
from quotes_app.services.scraper_service import ScraperService

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class QuotesApp(ctk.CTk):  # type: ignore[misc]

    def __init__(
        self, scraper_service: ScraperService, repository: SQLiteQuoteRepository
    ) -> None:
        super().__init__()

        self.scraper_service = scraper_service
        self.repository = repository

        self.title("Python Quote Scraper")
        self.geometry("800x800")
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=2)
        self.grid_rowconfigure(2, weight=3)
        self.grid_columnconfigure(0, weight=1)

        # ==========================================
        # 1. 上段：検索入力エリア
        # ==========================================
        self.search_frame = ctk.CTkFrame(
            master=self, width=220, corner_radius=10
        )
        self.search_frame.grid(
            row=0, column=0, padx=10, pady=(10, 5), sticky="nsew"
        )

        label_title = ctk.CTkLabel(
            master=self.search_frame,
            text="名言データ検索・一覧",
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        label_title.pack(padx=20, pady=10)

        self.entry = ctk.CTkEntry(
            master=self.search_frame,
            placeholder_text="キーワードを入力...",
            width=250,
        )
        self.entry.pack(padx=20, pady=5)

        button = ctk.CTkButton(
            master=self.search_frame,
            text="検索を実行",
            command=self._on_search_clicked,
            width=120,
        )
        button.pack(padx=20, pady=10)

        # ==========================================
        # 2. 中段：データベース全件一覧エリア
        # ==========================================
        self.list_title_label = ctk.CTkLabel(
            master=self,
            text="【保存されている名言一覧】",
            font=ctk.CTkFont(size=12, weight="bold"),
        )
        self.list_title_label.grid(
            row=1, column=0, padx=10, pady=(5, 0), sticky="w"
        )

        self.list_frame = ctk.CTkScrollableFrame(master=self, corner_radius=10)
        self.list_frame.grid(
            row=1, column=0, padx=10, pady=(25, 5), sticky="nsew"
        )

        # ✨ wraplength=740 を指定して、右端（740ピクセル）で自動改行
        self.list_label = ctk.CTkLabel(
            master=self.list_frame,
            text="",
            justify="left",
            anchor="nw",
            wraplength=740,
        )
        self.list_label.pack(padx=10, pady=10, fill="both", expand=True)

        # ==========================================
        # 3. 下段：検索結果表示エリア
        # ==========================================
        self.detail_frame = ctk.CTkScrollableFrame(
            master=self, corner_radius=10
        )
        self.detail_frame.grid(
            row=2, column=0, padx=10, pady=(5, 10), sticky="nsew"
        )

        # ✨ こちらも wraplength=740 を指定
        self.result_label = ctk.CTkLabel(
            master=self.detail_frame,
            text="検索ボタンを押すと、ここに結果が全件表示されます",
            font=ctk.CTkFont(size=14, weight="normal"),
            justify="left",
            anchor="nw",
            wraplength=740,
        )
        self.result_label.pack(pady=10, padx=10, fill="both", expand=True)

        # 起動時にデータベースの全件を中段にロード
        self._refresh_list_display()

    def _refresh_list_display(self) -> None:
        """データベースから最新の名言を読み込んで中段の一覧に反映する"""
        lists = self.repository.find_all()

        if not lists:
            self.list_label.configure(text="まだデータベースに名言はありません")
        else:
            list_text = "".join(
                f"• {quote.author}: {quote.text}\n\n" for quote in lists
            )
            self.list_label.configure(text=list_text.strip())

    def _on_search_clicked(self) -> None:
        """検索ボタンが押された時の処理"""
        try:
            input_quote = self.entry.get().strip()

            all_quotes = self.repository.find_all()

            if not input_quote:
                filtered_quotes = all_quotes
                result_title = (
                    f"検索結果: 全件（{len(filtered_quotes)}件）"
                    "を表示中\n"
                )
            else:
                filtered_quotes = [
                    q
                    for q in all_quotes
                    if input_quote.lower() in q.text.lower()
                ]
                result_title = f"検索結果: {len(filtered_quotes)} 件\n"

            if not filtered_quotes:
                display_text = (
                    result_title + "\n一致する名言が見つかりませんでした。"
                )
            else:
                display_text = (
                    result_title
                    + "-----------------------------------\n\n"
                )
                display_text += "\n\n".join(
                    [f"• {q.text}\n  — {q.author}" for q in filtered_quotes]
                )

            self.result_label.configure(text=display_text)

        except RuntimeError as e:
            error_text = (
                f"エラーが発生しました\n\n{e}\n\n"
                "名言が正しいか確認してください。"
            )
            self.result_label.configure(text=error_text)
