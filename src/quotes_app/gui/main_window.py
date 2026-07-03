import customtkinter as ctk

from quotes_app.database.quote_repository import SQLiteQuoteRepository
from quotes_app.services.scraper_service import ScraperService

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class QuotesApp(ctk.CTk): # type: ignore[misc]

    def __init__(
        self,
        scraper_service: ScraperService,
        repository: SQLiteQuoteRepository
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

        self.search_frame = ctk.CTkFrame(master=self, width=220, corner_radius=10)
        self.search_frame.grid(
            row=0, column=0, padx=(10, 5), pady=(10, 5), sticky="nsew")

        self.list_frame = ctk.CTkFrame(master=self, width=220, corner_radius=10)
        self.list_frame.grid(row=1, column=0, padx=(10, 5), pady=(10, 5), sticky="nsew")

        self.detail_frame = ctk.CTkFrame(master=self, width=220, corner_radius=10)
        self.detail_frame.grid(
            row=2, column=0, padx=(10, 5), pady=(10, 5), sticky="nsew")
