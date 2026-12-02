"""Fetch the SVG icon set from the MIT-licensed Fluent UI System Icons.

The glyph fonts (``Segoe Fluent Icons``, ``Segoe MDL2 Assets``) are Windows
only, so a deck that uses them shows empty boxes on a Mac or in the web app.
SVG pictures travel inside the file and render anywhere, and unlike the glyphs
they can be recoloured, which is what the builder does with a palette token.

These SVGs come from ``@fluentui/svg-icons`` (MIT, part of
microsoft/fluentui-system-icons) — not from the Segoe fonts.  Extracting
outlines from the fonts is a licensing problem, not a technical one; the fonts
may be used on a licensed Windows machine and may not be redistributed.

Usage
-----
    python scripts/fetch_fluent_icons.py            # fetch the registry's set
    python scripts/fetch_fluent_icons.py --check    # report, change nothing
    python scripts/fetch_fluent_icons.py --refresh  # re-download existing

The files land in ``assets/icons-svg/`` beside this skill, and a workspace can
override any of them by dropping a same-named SVG in
``10 Templates/assets/icons-svg/``.
"""
from __future__ import annotations

import argparse
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pptx_builder import icons  # noqa: E402

PACKAGE = "@fluentui/svg-icons"
VERSION = "1.1.347"
CDN = f"https://cdn.jsdelivr.net/npm/{PACKAGE}@{VERSION}"
LICENCE_URL = f"{CDN}/LICENSE"
TARGET = Path(__file__).resolve().parents[1] / "assets" / "icons-svg"


def _download(url: str, timeout: int = 30) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "pptx-builder"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def fetch(check: bool = False, refresh: bool = False) -> int:
    wanted = [(i.concept, i.svg) for i in icons.ICONS if i.svg]
    missing = [name for concept, name in wanted
               if not (TARGET / f"{name}.svg").is_file()]
    print(f"{len(wanted)} concepts in the registry; {len(wanted) - len(missing)} present, "
          f"{len(missing)} to fetch")

    if check:
        for concept, name in wanted:
            state = "ok" if (TARGET / f"{name}.svg").is_file() else "MISSING"
            print(f"  {concept:<12} {name + '.svg':<34} {state}")
        return 0 if not missing else 1

    TARGET.mkdir(parents=True, exist_ok=True)
    failures: list[str] = []
    for concept, name in wanted:
        destination = TARGET / f"{name}.svg"
        if destination.is_file() and not refresh:
            continue
        url = f"{CDN}/icons/{name}_24_regular.svg"
        try:
            payload = _download(url)
        except urllib.error.HTTPError as exc:
            failures.append(f"{concept} ({name}): HTTP {exc.code}")
            continue
        except urllib.error.URLError as exc:
            failures.append(f"{concept} ({name}): {exc.reason}")
            continue
        destination.write_bytes(payload)
        print(f"  fetched {concept:<12} -> {destination.name} ({len(payload)} bytes)")

    licence = TARGET / "LICENSE"
    if not licence.is_file() or refresh:
        try:
            licence.write_bytes(_download(LICENCE_URL))
            print(f"  licence  -> {licence.name}")
        except (urllib.error.HTTPError, urllib.error.URLError) as exc:
            print(f"  licence  -- not fetched ({exc}); add the MIT text by hand")

    if failures:
        print("\nFailed:")
        for line in failures:
            print(f"  {line}")
        print("\nCheck the name in https://github.com/microsoft/fluentui-system-icons "
              "and update ICONS in scripts/pptx_builder/icons.py")
        return 1
    print(f"\nIcon set ready in {TARGET}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="report only")
    parser.add_argument("--refresh", action="store_true", help="re-download existing files")
    args = parser.parse_args()
    return fetch(check=args.check, refresh=args.refresh)


if __name__ == "__main__":
    raise SystemExit(main())
