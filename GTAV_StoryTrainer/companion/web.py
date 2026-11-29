"""Real internet for the in-game phone (Safari and News apps), text only.

search(q)  -> results (title, url, snippet): a typed web address, DuckDuckGo's Instant Answer API, Wikipedia search
read(url)  -> (title, paragraphs): the page's readable text, like Safari's Reader view
news()     -> current headlines from a public RSS feed

Requests carry a generic user agent and nothing about the player.
"""
from __future__ import annotations

import html
import re
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from xml.etree import ElementTree

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"
NEWS_FEEDS = ["https://feeds.bbci.co.uk/news/world/rss.xml", "https://feeds.npr.org/1001/rss.xml"]


def _get(url: str, timeout: float = 12.0) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.8"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read(3_000_000)
        charset = r.headers.get_content_charset() or "utf-8"
    return raw.decode(charset, errors="replace")


def _clean(s: str) -> str:
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return re.sub(r"\s+", " ", s).strip()


APP_UA = "LeonidaPhone/1.0 (in-game phone for a GTA V single-player mod)"


def _get_json(url: str, timeout: float = 12.0):
    import json as _json
    req = urllib.request.Request(url, headers={"User-Agent": APP_UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return _json.loads(r.read(2_000_000).decode("utf-8", errors="replace"))


def search(q: str, limit: int = 10) -> list[tuple[str, str, str]]:
    """Open APIs only: a typed web address, DuckDuckGo's Instant Answer, then Wikipedia's search."""
    q = q.strip()
    out: list[tuple[str, str, str]] = []
    if re.match(r"^(https?://)?[\w-]+(\.[\w-]+)+(/\S*)?$", q):  # looks like a web address: open it
        url = q if q.startswith("http") else "https://" + q
        out.append((url, url, "Open this website in Reader view"))
    try:
        ia = _get_json("https://api.duckduckgo.com/?" + urllib.parse.urlencode({"q": q, "format": "json", "no_html": 1, "skip_disambig": 1}))
        if ia.get("AbstractText") and ia.get("AbstractURL"):
            out.append((ia.get("Heading") or q, ia["AbstractURL"], ia["AbstractText"][:300]))
        if ia.get("Answer"):
            out.append(("Answer: " + _clean(str(ia["Answer"]))[:140], ia.get("AbstractURL") or "", ""))
    except Exception:
        pass
    try:
        wiki = _get_json("https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(
            {"action": "query", "list": "search", "srsearch": q, "srlimit": limit, "format": "json"}))
        for hit in wiki.get("query", {}).get("search", []):
            title = hit.get("title", "")
            url = "https://en.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"))
            if all(urllib.parse.unquote(url) != urllib.parse.unquote(o[1]) for o in out):
                out.append((title, url, _clean(hit.get("snippet", ""))))
    except Exception:
        pass
    return [o for o in out if o[1]][:limit]


def _read_wikipedia(url: str) -> tuple[str, list[str]]:
    title = urllib.parse.unquote(url.rsplit("/wiki/", 1)[1]).replace("_", " ")
    data = _get_json("https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "query", "prop": "extracts", "explaintext": 1, "redirects": 1, "titles": title, "format": "json"}))
    page = next(iter(data.get("query", {}).get("pages", {}).values()), {})
    text = page.get("extract", "")
    paras = []
    for block in text.split("\n"):
        block = block.strip()
        if not block:
            continue
        if block.startswith("=="):  # section heading
            block = block.strip("= ").upper()
            if block in ("REFERENCES", "EXTERNAL LINKS", "SEE ALSO", "NOTES", "FURTHER READING"):
                break
        paras.append(block)
    return page.get("title", title), paras


class _Reader(HTMLParser):
    SKIP = {"script", "style", "nav", "footer", "header", "aside", "form", "noscript", "svg", "button", "figure"}
    KEEP = {"p", "h1", "h2", "h3", "li", "blockquote"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.cur: list[str] | None = None
        self.paras: list[str] = []
        self.title = ""
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        elif tag == "title":
            self.in_title = True
        elif tag in self.KEEP and not self.skip:
            self.cur = []

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip:
            self.skip -= 1
        elif tag == "title":
            self.in_title = False
        elif tag in self.KEEP and self.cur is not None:
            text = re.sub(r"\s+", " ", "".join(self.cur)).strip()
            if len(text) >= 40 or (tag.startswith("h") and len(text) >= 4):
                self.paras.append(text)
            self.cur = None

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        elif self.cur is not None and not self.skip:
            self.cur.append(data)


def read(url: str, max_paras: int = 60) -> tuple[str, list[str]]:
    if "wikipedia.org/wiki/" in url:
        title, paras = _read_wikipedia(url)
        return title, paras[:max_paras]
    p = _Reader()
    p.feed(_get(url))
    title = re.sub(r"\s+", " ", p.title).strip() or urllib.parse.urlparse(url).netloc
    seen, paras = set(), []
    for t in p.paras:
        if t not in seen:
            seen.add(t)
            paras.append(t)
    return title, paras[:max_paras]


_images: dict[str, str] = {}


def news_image(url: str) -> str:
    return _images.get(url, "")


def news(limit: int = 15) -> list[tuple[str, str, str]]:
    for feed in NEWS_FEEDS:
        try:
            root = ElementTree.fromstring(_get(feed))
        except Exception:
            continue
        out = []
        for item in root.iter("item"):
            t, l, d = item.findtext("title"), item.findtext("link"), item.findtext("description")
            if t and l:
                out.append((_clean(t), l.strip(), _clean(d or "")))
                img = ""
                for el in item:  # media:thumbnail / media:content / enclosure
                    if el.tag.endswith("thumbnail") or el.tag.endswith("content") or el.tag == "enclosure":
                        img = el.attrib.get("url", "") or img
                _images[l.strip()] = img
            if len(out) >= limit:
                break
        if out:
            return out
    return []
