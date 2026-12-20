
#!/usr/bin/env python3
"""Build a combined IPTV playlist from local source files."""

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]

SOURCE_FILES = [
    ROOT / "sources" / "approved.m3u",
    ROOT.parent / "kurdi.m3u",
    ROOT.parent / "benim-listem.m3u",
]

OUTPUT_FILE = ROOT / "output" / "television.m3u"

BLOCKED_NAMES = {
    "bein sports",
    "tivibu",
    "s sport",
    "exxen",
    "d-smart",
    "smart spor",
    "tabii spor",
    "lig tv",
    "tod",
}


def parse_playlist(content):
    metadata = None

    for raw in content.splitlines():
        line = raw.strip()

        if not line or line == "#EXTM3U":
            continue

        if line.startswith("#EXTINF:"):
            metadata = line
            continue

        if line.startswith("#"):
            continue

        if metadata:
            yield metadata, line
            metadata = None


def channel_name(metadata):
    match = re.search(r",\s*(.*)$", metadata)
    return match.group(1).strip().casefold() if match else ""


def is_blocked(name):
    normalized = re.sub(r"[^a-z0-9]+", " ", name).strip()
    return any(
        re.search(rf"(?<!\w){re.escape(term)}(?!\w)", normalized)
        for term in BLOCKED_NAMES
    )


def main():
    records = []
    seen = set()
    total = 0

    for source in SOURCE_FILES:
        if not source.is_file():
            print(f"Source not found: {source}")
            continue

        print(f"Reading: {source.name}")

        content = source.read_text(
            encoding="utf-8-sig",
            errors="replace"
        )

        for metadata, url in parse_playlist(content):
            total += 1
            name = channel_name(metadata)

            if not name or is_blocked(name):
                continue

            if not url.lower().startswith("https://"):
                continue

            if url in seen:
                continue

            seen.add(url)
            records.append((metadata, url))

    if not records:
        print("ERROR: No valid streams found.")
        print("Existing output was not changed.")
        sys.exit(1)

    output = ["#EXTM3U"]

    for metadata, url in records:
        output.extend([metadata, url])

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    temporary = OUTPUT_FILE.with_suffix(".tmp")
    temporary.write_text(
        "\n".join(output) + "\n",
        encoding="utf-8"
    )
    temporary.replace(OUTPUT_FILE)

    print("--------------------------------")
    print(f"Source entries read: {total}")
    print(f"Unique HTTPS channels: {len(records)}")
    print(f"Output: {OUTPUT_FILE}")
    print("--------------------------------")


if __name__ == "__main__":
    main()
