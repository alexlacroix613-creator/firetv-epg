#!/usr/bin/env python3
"""Merge i.mjh.nz XMLTV guides (Pluto TV CA, Samsung TV Plus CA, Plex CA, Roku) into epg.xml.gz."""
import gzip, sys, urllib.request
from xml.etree import ElementTree as ET

SOURCES = [
    "https://i.mjh.nz/PlutoTV/ca.xml.gz",
    "https://i.mjh.nz/SamsungTVPlus/ca.xml.gz",
    "https://i.mjh.nz/Plex/ca.xml.gz",
    "https://i.mjh.nz/Roku/all.xml.gz",
]

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "firetv-epg/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    return gzip.decompress(data) if data[:2] == b"\x1f\x8b" else data

def main():
    out = ET.Element("tv", {"generator-info-name": "firetv-epg"})
    seen = set(); nch = npr = ok = 0
    for url in SOURCES:
        try:
            root = ET.fromstring(fetch(url))
        except Exception as e:  # keep going if one source is down
            print(f"WARN {url}: {e}", file=sys.stderr); continue
        ok += 1
        c0 = p0 = 0
        for ch in root.findall("channel"):
            if ch.get("id") not in seen:
                seen.add(ch.get("id")); out.append(ch); c0 += 1
        for pr in root.findall("programme"):
            out.append(pr); p0 += 1
        nch += c0; npr += p0
        print(f"{url}: channels+{c0} programmes+{p0}")
    if ok == 0 or npr == 0:
        print("ERROR: no EPG data downloaded", file=sys.stderr); sys.exit(1)
    data = ET.tostring(out, encoding="utf-8", xml_declaration=True)
    with gzip.GzipFile("epg.xml.gz", "wb", compresslevel=9, mtime=0) as f:
        f.write(data)
    print(f"merged: channels={nch} programmes={npr}")

if __name__ == "__main__":
    main()