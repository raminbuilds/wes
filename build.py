"""Build Wes Pages from the app ZIPs, using only Python's standard library."""
import hashlib
import html
from pathlib import Path
import plistlib
import re
import shutil
import struct
import sys
import zipfile

BASE = Path(__file__).resolve().parent
APP = "Wes.app/Contents/"
ARCH = {0x0100000C: "Apple silicon", 0x01000007: "Intel"}

def chips(binary):
    magic, count = struct.unpack(">II", binary[:8])
    if magic in (0xcafebabe, 0xcafebabf):
        stride = 20 if magic == 0xcafebabe else 32
        ids = {struct.unpack_from(">I", binary, 8+i*stride)[0] for i in range(count)}
    elif magic == 0xcffaedfe:
        ids = {struct.unpack_from("<I", binary, 4)[0]}
    else:
        raise ValueError("Expected a macOS executable")
    if not ids or ids.difference(ARCH):
        raise ValueError("Unknown Mac architecture")
    return " &amp; ".join(name for cpu,name in ARCH.items() if cpu in ids)

def version(text):
    if not re.fullmatch(r"[0-9]+\.[0-9]+(?:\.[0-9]+)?",text):
        raise ValueError("Use a stable version number such as 5.3 or 5.3.1")
    return tuple(map(int,(text+".0").split(".")[:3]))

def inspect(path):
    m = re.fullmatch(r"Wes-([0-9.]+)-macOS\.zip",path.name)
    if not m or path.is_symlink():
        raise ValueError(f"Expected Wes-VERSION-macOS.zip, got {path.name}")
    key = version(m[1])
    with zipfile.ZipFile(path) as archive:
        info = plistlib.loads(archive.read(APP+"Info.plist"))
        if info.get("CFBundleExecutable")!="Wes" or info.get("CFBundleIdentifier")!="com.fretfoundry.guitarlab":
            raise ValueError(f"{path.name} is not a Wes build")
        if version(info["CFBundleShortVersionString"])!=key:
            raise ValueError(f"{path.name} does not match the app version")
        if archive.testzip():
            raise ValueError("Corrupt archive "+path.name)
        with archive.open(APP+"MacOS/Wes") as executable:
            cpu = chips(executable.read(4096))
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1048576),b""):
            digest.update(block)
    return key,dict(title=m[1],url="downloads/"+path.name,size=f"{path.stat().st_size/1e6:.1f} MB",
                    os=html.escape(info["LSMinimumSystemVersion"]),cpu=cpu,checksum=digest.hexdigest())

def build(publish=False):
    releases = {}
    folder = BASE/"downloads"
    for path in folder.glob("*.zip"):
        key,item = inspect(path)
        if key in releases:
            raise ValueError("Duplicate version "+item["title"])
        releases[key] = item
    if not releases:
        raise ValueError("Add a Wes Mac ZIP to downloads/")
    latest = releases[max(releases)]
    rows = []
    for key in sorted(releases,reverse=True):
        item = releases[key]
        note = (folder/("Wes-"+item["title"]+".txt"))
        description = html.escape(note.read_text().strip()) if note.exists() else ""
        badge = '<span class="badge">Latest</span>' if key==max(releases) else ''
        rows.append(('''<article><div><h3>Wes {title} {badge}</h3>
<p>{description}</p><small>macOS {os}+ &nbsp; · &nbsp; {cpu} &nbsp; · &nbsp; {size}</small>
<details><summary>SHA-256</summary><code>{checksum}</code></details></div>
<a class="outline" href="{url}" download aria-label="Download Wes {title} for Mac">Download <span aria-hidden="true">↓</span></a></article>''').format(**item,description=description,badge=badge))
    page = (BASE/"page.html").read_text()
    for k,v in dict(latest,rows="\n".join(rows)).items():
        page = page.replace("@@"+k+"@@",v)
    dest = BASE
    if publish:
        dest = BASE/"_site"
        dest.mkdir(exist_ok=False)
        shutil.copytree(BASE/"assets",dest/"assets")
        (dest/"downloads").mkdir()
        for item in releases.values():
            shutil.copyfile(BASE/item["url"],dest/item["url"])
    (dest/"index.html").write_text(page)
    print("Latest Wes",latest["title"],"·",len(rows),"releases")

if __name__=="__main__":
    build("--publish" in sys.argv)

