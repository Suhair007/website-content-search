from bs4 import BeautifulSoup
import html as _html
from urllib.parse import urljoin, urlparse

# Configurable thresholds
MIN_TEXT_LENGTH = 20
MIN_WORDS = 4

HEADING_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
PARA_TAGS = {"p", "li", "blockquote"}
CONTENT_TAGS = list(HEADING_TAGS | PARA_TAGS | {"a"})


def clean_text(tag) -> str:
    """Extract clean normalized text from a tag."""
    raw = tag.get_text(" ", strip=True)
    return " ".join(raw.split())


def is_meaningful(text: str) -> bool:
    """Check if text is long and meaningful."""
    return len(text) > MIN_TEXT_LENGTH and len(text.split()) >= MIN_WORDS


def make_absolute_urls(soup, base_url: str):
    """Convert all relative URLs to absolute URLs."""
    if not base_url:
        return

    for tag in soup.find_all(href=True):
        tag["href"] = urljoin(base_url, tag["href"])

    for tag in soup.find_all(src=True):
        tag["src"] = urljoin(base_url, tag["src"])


def extract_content_blocks(html_text: str, base_url: str | None = None) -> list:
    """
    Parse HTML, remove junk, then extract combined heading/paragraph blocks.
    """
    soup = BeautifulSoup(html_text, "lxml")

    # Remove junk
    for t in soup(["script", "style", "meta", "link", "noscript", "nav", "footer", "form", "svg", "iframe"]):
        t.decompose()

    make_absolute_urls(soup, base_url)

    nodes = [t for t in soup.find_all(CONTENT_TAGS)]
    blocks = []
    seen_texts = set()
    page_path = urlparse(base_url).path if base_url else ""

    i = 0
    while i < len(nodes):
        tag = nodes[i]
        text = clean_text(tag)
        html_snippet = _html.unescape(str(tag))

        # heading + paragraph grouping
        if tag.name in HEADING_TAGS and i + 1 < len(nodes):
            nxt = nodes[i + 1]
            if nxt.name in PARA_TAGS:
                nxt_text = clean_text(nxt)
                combined = f"{text} {nxt_text}".strip()
                combined_html = _html.unescape(str(tag) + "<hr/>" + str(nxt))

                if is_meaningful(combined) and combined not in seen_texts:
                    seen_texts.add(combined)
                    blocks.append({
                        "text": combined,
                        "html": combined_html[:2000],
                        "path": page_path
                    })
                i += 2
                continue

        # single node fallback
        if is_meaningful(text) and text not in seen_texts:
            seen_texts.add(text)
            blocks.append({
                "text": text,
                "html": html_snippet[:2000],
                "path": page_path
            })

        i += 1

    return blocks
