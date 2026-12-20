#!/usr/bin/env python3
"""Build a clean M3U from manually approved source files.

This script does not determine copyright/licensing status. Only add streams
after checking that the broadcaster permits this form of access/use.
"""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE_FILES = [
    ROOT / "sources" / "approved.m3u",
    ROOT / "kurdi.m3u",  # optional legacy input; manually review before enabling
]
OUTPUT_DIR = ROOT / "output"
OUTPUT_FILE = OUTPUT_DIR / "television.m3u"

# Exact channel-name exclusions only. Avoid broad substring filtering of URLs.
BLOCKED_NAMES = {
    "bein sports", "tivibu", "s sport", "exxen", "d-smart",
    "smart spor", "tabii spor", "lig tv", "tod",
}

def parse_m3u(text: str):
    """Yield (metadata lines, stream URL) records; preserve EXT* options."""
    current = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line == "#EXTM3U":
            continue
        if line.startswith("#EXTINF:"):
            if current:
                yield from finish(current)
            current = [line]
        elif current:
            if line.startswith("#"):
                current.append(line)
            else:
                current.append(line)
                yield from finish(current)
                current = []
    if current:
        yield from finish(current)

def finish(block):
    urls = [x for x in block if not x.startswith("#")]
    if not urls:
        return
    url = urls[-1]
    metadata = [x for x in block if x.startswith("#")]
    yield metadata, url

def channel_name(metadata):
    extinf = next((x for x in metadata if x.startswith("#EXTINF:")), "")
    return extinf.rsplit(",", 1)[-1].strip().casefold()

def main():
    records = []
    seen = set()
    input_count = 0

    for source in SOURCE_FILES:
        if not source.is_file():
            continue
        text = source.read_text(encoding="utf-8", errors="replace")
        for metadata, url in parse_m3u(text):
            input_count += 1
            name = channel_name(metadata)

            # Do not silently drop non-HTTPS URLs: flag them for manual review.
            if not url.startswith("https://"):
                print(f"SKIP non-HTTPS (review manually): {name} -> {url}")
                continue
            if name in BLOCKED_NAMES:
                print(f"SKIP excluded channel name: {name}")
                continue
            if url in seen:
                continue
            if not metadata:
                continue

            seen.add(url)
            records.append((metadata, url))

    if not records:
        # Never replace a previously generated playlist with an empty file.
        print("ERROR: no valid records found; existing output was left untouched.")
        sys.exit(1)

    lines = ["#EXTM3U"]
    for metadata, url in records:
        lines.extend(metadata)
        lines.append(url)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    tmp = OUTPUT_FILE.with_suffix(".m3u.tmp")
    tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    tmp.replace(OUTPUT_FILE)

    print(f"Read {input_count} records; wrote {len(records)} unique HTTPS streams.")
    print("Note: URL reachability and broadcast rights are not verified by this build.")

if __name__ == "__main__":
    main()
