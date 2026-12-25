# Python Quotes Scraper

**English** | [日本語](README.ja.md)

![Main window: one quote by Marilyn Monroe in large yellow letters on deep green](docs/images/main.png)

A desktop app that collects quotes from [Quotes to Scrape](https://quotes.toscrape.com/), a practice site for web scraping, and shows them one at a time in large type. Built with Python and CustomTkinter.

I built it to practise what the **Python 3 エンジニア認定実践試験** (a Japanese certification exam for Python engineers) covers, using web scraping, a GUI and a database.

## Screenshots

Each page that arrives turns to a new quote: the next color spreads across the window and the words appear one by one.

<img src="docs/images/demo.gif" width="720" alt="Fetching five pages of quotes, then moving to the next quote">

Search narrows the quotes as you type. Long quotes shrink to fit.

<img src="docs/images/search.png" width="720" alt="Searching for love shows 13 matching quotes">

## Features

- Collects five pages of quotes (50) with one click, waiting a second between pages to go easy on the site
- Searches quote text, authors and tags together
- Saves quotes in SQLite and skips ones it already has
- Fetches on a separate thread, so the animation keeps moving
- Logs to the console and to a daily file, including how long each fetch took

### Controls

| Action | Result |
|---|---|
| Left / right arrow keys, or the round buttons | Previous / next quote |
| Click the bar at the bottom | Jump to that quote (hover to see the author) |
| Ctrl+F (or Cmd+F on macOS) | Go to the search box |
| Esc | Clear the search |
| Ctrl+R (or Cmd+R on macOS) | Get the latest quotes |

## Tech stack

| | Stack |
|---|---|
| Language | Python 3.15 |
| GUI | CustomTkinter 6 / Tkinter Canvas |
| HTTP client | httpx |
| HTML parser | Beautiful Soup 4 |
| Database | SQLite (`sqlite3`) |
| Package manager | uv |
| Quality | pytest / Ruff / mypy (strict) / GitHub Actions |

## Getting started

You need [uv](https://docs.astral.sh/uv/). It installs Python 3.15 if you do not have it.

```bash
git clone https://github.com/shim369/Python-Quotes-Scraper.git
cd Python-Quotes-Scraper
uv sync
uv run quotes-app
```

Quotes are saved to `quote.db` and logs to `logs/`, both in the folder you start the app from.

## Tests and checks

```bash
uv run ruff check .
uv run mypy src tests
uv run pytest
```

The tests mock HTTP, so they make no network calls. The window tests are skipped where there is no display, including CI.
GitHub Actions runs all three on every push and pull request to `main`.

## Project structure

```text
src/quotes_app/
├── main.py                      # entry point; wires up the dependencies
├── gui/
│   ├── main_window.py           # fetching, search and keyboard control
│   ├── quote_stage.py           # draws and animates the quotes
│   ├── text_layout.py           # line wrapping and font size
│   └── theme.py                 # colors and easing
├── models/
│   └── quote.py                 # one quote
├── parsers/
│   └── quote_parser.py          # HTML → quotes
├── services/
│   ├── scraper_service.py       # fetch, parse and save each page
│   └── quote_filter.py          # keyword search
├── database/
│   └── quote_repository.py      # quotes in SQLite
└── utils/                       # logging and decorators
tests/
docs/                            # design documents (Japanese)
```

The parser and repository are passed into `ScraperService` (dependency injection through `Protocol`), which keeps the network, HTML, database and screen code separate.

## What I practised

- **Python:** dataclass, `Protocol`, type hints, exception handling, stacked decorators (`functools.wraps`), logging, threads and queues
- **Design:** dependency injection, the repository pattern, separation of concerns
- **Testing:** pytest, `unittest.mock`, in-memory SQLite

## Ideas for later

- Test coverage with pytest-cov
- Fetching pages at the same time with `httpx.AsyncClient`

## License

[MIT](LICENSE)
