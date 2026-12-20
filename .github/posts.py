from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree
import re

SITE = "https://www.raynorkoh.dev"
START, END = "<!-- posts:start -->", "<!-- posts:end -->"


def refresh(readme, feed):
    channel = ElementTree.fromstring(feed).find("channel")
    if channel is None or readme.count(START) != 1 or readme.count(END) != 1:
        raise ValueError("Expected RSS channel and one pair of README markers")
    before, rest = readme.split(START)
    _, after = rest.split(END)
    posts = []
    for item in channel.findall("item")[:5]:
        title = " ".join(item.findtext("title", "").split())
        url = item.findtext("link", "").strip()
        if not title or not re.fullmatch(re.escape(SITE) + r"/blog/[\w%./~-]+", url):
            raise ValueError("Invalid article title or URL")
        title = re.sub(r"([\\`*_{}\[\]<>~&])", r"\\\1", title)
        posts.append(f"- [{title}]({url})")
    content = "\n".join(posts) or f"[Visit my blog]({SITE}/blog/)"
    return f"{before}{START}\n{content}\n{END}{after}"


if __name__ == "__main__":
    path = Path("README.md")
    request = Request(f"{SITE}/rss.xml", headers={
        "User-Agent": "RaynorProfile/1.0 (+https://github.com/raynor-koh)",
        "Accept": "application/rss+xml, application/xml",
    })
    with urlopen(request, timeout=20) as response:
        updated = refresh(path.read_text(encoding="utf-8"), response.read())
    path.write_text(updated, encoding="utf-8")
