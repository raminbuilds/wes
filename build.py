"""Build Wes Pages from the app ZIPs, using only Python's standard library."""
import argparse
from array import array
import hashlib
import math
import subprocess
import wave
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

def preview(label, filename, selected):
    """Each bar measures its own slice of the audio in both channels."""
    bars = 56
    with wave.open(str(BASE/"assets"/filename), "rb") as audio:
        if audio.getsampwidth() != 2 or audio.getnframes() < bars:
            raise ValueError("Expected 16-bit PCM audio for "+filename)
        frames = audio.getnframes()
        duration = frames/audio.getframerate()
        levels = []
        for i in range(bars):
            data = array("h", audio.readframes((i+1)*frames//bars - i*frames//bars))
            if sys.byteorder != "little":
                data.byteswap()
            levels.append(math.sqrt(sum(sample*sample for sample in data)/len(data)))
    peak = max(levels)
    if not peak:
        raise ValueError("Silent preview "+filename)
    values = ",".join(str(round(26*level/peak)) for level in levels)
    return (f'<button type="button" data-audio="assets/{filename}" data-duration="{duration:.3f}" '
            f'data-wave="{values}" aria-pressed="{str(selected).lower()}">{label}</button>')


def added_date(url):
    if not (BASE/".git").exists():
        return ""
    try:
        result = subprocess.check_output(
            ["git", "log", "-1", "--diff-filter=A", "--format=%as", "--", url],
            cwd=BASE, text=True, stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return ""
    return f' <span class="added">Added {result}</span>' if re.fullmatch(r"\d{4}-\d{2}-\d{2}",result) else ""


def build(dest):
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
        description = html.escape(note.read_text(encoding="utf-8").strip()) if note.exists() else ""
        item["added"] = added_date(item["url"])
        badge = '<span class="badge">Latest</span>' if key==max(releases) else ''
        rows.append(('''<article><div><h3>Wes {title} {badge}</h3>
<p>{description}</p><small>macOS {os}+ &nbsp; · &nbsp; {cpu} &nbsp; · &nbsp; {size}{added}</small>
<details><summary>SHA-256</summary><code>{checksum}</code> <button class="copy" aria-live="polite" hidden>Copy checksum</button></details></div>
<a class="outline" href="{url}" download aria-label="Download Wes {title} for Mac">Download <span aria-hidden="true">↓</span></a></article>''').format(**item,description=description,badge=badge))
    page = (BASE/"page.html").read_text()
    tracks = [("Swing","band.wav"),("Bossa nova","bossa.wav"),("Ballad","ballad.wav")]
    previews = "".join(preview(name,file,i==0) for i,(name,file) in enumerate(tracks))
    values = dict(latest,rows="\n".join(rows),previews=previews)
    page = re.sub(r"@@(\w+)@@",lambda token:values[token[1]],page)
    if dest.resolve() == BASE or any(parent in dest.resolve().parents or dest.resolve()==parent
                                     for parent in (BASE/"assets", BASE/"downloads", BASE/".git")):
        raise ValueError("Use a separate output directory")
    dest.mkdir(exist_ok=True,parents=True)
    shutil.copytree(BASE/"assets",dest/"assets",dirs_exist_ok=True)
    (dest/"downloads").mkdir(exist_ok=True)
    size = 0
    for item in releases.values():
        src = BASE/item["url"]
        size += src.stat().st_size
        shutil.copyfile(src,dest/item["url"])
    if size > 500_000_000:
        print("Archive exceeds 500 MB. Review older downloads and GitHub release storage.",file=sys.stderr)
    (dest/"index.html").write_text(page,encoding="utf-8")
    print("Latest Wes",latest["title"],"·",len(rows),"releases ·",dest/"index.html")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument("--publish",action="store_true")
    mode.add_argument("--output",type=Path)
    args=parser.parse_args()
    dest=args.output or BASE/("_site" if args.publish else "_preview")
    if args.publish and dest.exists():
        parser.error("Use a fresh _site directory for publication.")
    build(dest)
