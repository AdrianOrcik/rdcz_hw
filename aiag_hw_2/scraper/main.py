import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from scrapling.fetchers import Fetcher

HOST = "0.0.0.0"
PORT = 8000
ALLOWED_URL = "https://openai.com/research/index/"
ARTICLE_PREFIX = "https://openai.com/index/"
ORIGIN = "https://openai.com"
MIN_PARAGRAPH = 80


class OutOfRange(Exception):
    def __init__(self, count: int) -> None:
        self.count = count


class ScrapeFailed(Exception):
    def __init__(self, message: str) -> None:
        self.message = message


class BadRequest(Exception):
    def __init__(self, message: str) -> None:
        self.message = message


def fetch_page(url: str):
    try:
        page = Fetcher.get(url, impersonate="chrome")
    except Exception as error:
        raise ScrapeFailed(str(error)) from error
    status = getattr(page, "status", None)
    if status != 200:
        raise ScrapeFailed(f"fetch status {status}")
    return page


def cards_from(page):
    return [
        card
        for card in page.css("div.group.relative")
        if card.css("time") and card.css("div.text-h5")
    ]


def card_fields(card) -> dict:
    category = str(card.css("div.text-meta div::text").get("") or "").strip()
    date = str(card.css("time::text").get("") or "").strip()
    header = str(card.css("div.text-h5::text").get("") or "").strip()
    subheader = str(card.css("p.text-p2::text").get("") or "").strip()
    if not category or not date or not header or not subheader:
        raise ScrapeFailed("card is missing category, date, header, or subheader")
    return {
        "category": category,
        "date": date,
        "header": header,
        "subheader": subheader,
    }


def select_card(url: str, index: int):
    page = fetch_page(url)
    cards = cards_from(page)
    if index < 0 or index >= len(cards):
        raise OutOfRange(len(cards))
    return cards[index]


def article_href(card) -> str:
    href = str(card.css("a[href^='/index/']::attr(href)").get("") or "").strip()
    if not href.startswith("/index/"):
        raise ScrapeFailed("card link is not an /index/ article")
    return href


def article_body(page) -> str:
    articles = page.css("article")
    if len(articles) == 0:
        raise ScrapeFailed("article body is missing")
    parts: list[str] = []
    for node in articles[0].css("p"):
        text = " ".join(str(node.get_all_text(strip=True) or "").split())
        if len(text) >= MIN_PARAGRAPH:
            parts.append(text)
    if not parts:
        raise ScrapeFailed("article text is empty")
    return " ".join(parts)


def scrape(url: str, index: int) -> dict:
    card = select_card(url, index)
    return {
        "url": url,
        "index": index,
        **card_fields(card),
        "article_url": ORIGIN + article_href(card),
    }


def article(url: str) -> dict:
    if not url.startswith(ARTICLE_PREFIX):
        raise BadRequest("url is not allowed")
    return {"article_url": url, "text": article_body(fetch_page(url))}


def target_from_query(query: dict) -> tuple[str, int]:
    url = query.get("url", [None])[0]
    raw_index = query.get("index", [None])[0]
    if url != ALLOWED_URL:
        raise BadRequest("url is not allowed")
    if raw_index is None:
        raise BadRequest("index is required")
    try:
        index = int(raw_index)
    except ValueError:
        raise BadRequest("index must be an integer") from None
    return url, index


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        try:
            if parsed.path == "/scrape":
                url, index = target_from_query(query)
                body = scrape(url, index)
            elif parsed.path == "/article":
                url = query.get("url", [None])[0]
                if not url:
                    raise BadRequest("url is required")
                body = article(url)
            else:
                self._send(404, {"error": "not found"})
                return
        except BadRequest as error:
            self._send(400, {"error": error.message})
            return
        except OutOfRange as error:
            self._send(404, {"error": "index out of range", "count": error.count})
            return
        except ScrapeFailed as error:
            self._send(502, {"error": error.message})
            return

        self._send(200, body)

    def _send(self, status: int, body: dict) -> None:
        payload = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt: str, *args) -> None:
        print(f"{self.address_string()} {fmt % args}")


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"listening on http://{HOST}:{PORT}")
    server.serve_forever()


if __name__ == "__main__":
    main()
