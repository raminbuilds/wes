"""Offline smoke checks for a generated preview or Pages artifact."""
import hashlib
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

from build import BASE, version


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.ids = set()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, "Duplicate id "+attrs["id"]
            self.ids.add(attrs["id"])
        self.tags.append(attrs)


def check(root):
    html = (root/"index.html").read_text(encoding="utf-8")
    assert not re.search(r"@@(?:title|url|os|cpu|size|rows|previews)@@", html), "Unrendered template"
    page = Page()
    page.feed(html)
    links = set()
    for attrs in page.tags:
        for key in ("href", "src", "data-audio", "data-img"):
            if key not in attrs:
                continue
            url = attrs[key] if key != "data-img" else "assets/"+attrs[key]+".png"
            links.add(url)
            parts = urlsplit(url)
            if parts.scheme:
                assert parts.scheme == "https" and parts.netloc, url
            elif parts.path:
                local = (root/parts.path).resolve()
                assert root in local.parents and local.is_file() and local.stat().st_size, url
            else:
                assert parts.fragment in page.ids, url
    assert {"https://github.com/raminbuilds/"+name for name in ("wes", "wes-app", "wes-app/issues")} <= links
    zips = list((BASE/"downloads").glob("*.zip"))
    zips.sort(key=lambda z:version(z.name[4:-10]), reverse=True)
    expected = ["downloads/"+z.name for z in zips]
    downloads = [a["href"] for a in page.tags if "download" in a]
    assert downloads == [expected[0]]+expected, "Wrong main download or archive order"
    for src, url in zip(zips, expected):
        fingerprint = hashlib.sha256(src.read_bytes()).hexdigest()
        assert hashlib.sha256((root/url).read_bytes()).hexdigest() == fingerprint, url
        assert "<code>"+fingerprint+"</code>" in html, "Missing checksum "+url
    assert len([a for a in page.tags if "data-img" in a]) >= 7
    tracks = [a for a in page.tags if "data-wave" in a]
    assert len(tracks) == 3 and len({a["data-wave"] for a in tracks}) == 3
    for a in tracks:
        assert float(a["data-duration"]) > 0 and len(a["data-wave"].split(",")) == 56
    print(f"Checked local links, project URLs, audio, gallery and {len(zips)} downloads including SHA-256")


if __name__ == "__main__":
    check(Path(sys.argv[1] if len(sys.argv)>1 else "_preview").resolve())
