#!/usr/bin/env python3
"""Re-stamp data-pptx-fallback-sha256 after editing a native chart or table marker.

Usage:
    python3 rehash_native_fallback.py <svg> [<svg> ...]

Editing the visible SVG fallback of a <g data-pptx-replace-with="..."> marker
makes its recorded baseline stale, which fails the quality gate and blocks
--native-charts-and-tables. Update the fallback text and the matching
<metadata type="application/json"> payload first, then run this script.

Dependencies:
    ppt-master scripts on sys.path (see _ppt_master_scripts)
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from xml.etree import ElementTree as ET


def _ppt_master_scripts() -> Path:
    candidates = []
    env = os.environ.get('PPT_MASTER_SCRIPTS')
    if env:
        candidates.append(Path(env))
    candidates.append(Path(__file__).resolve().parents[2] / 'ppt-master' / 'scripts')
    candidates.append(Path.home() / '.qoder' / 'skills' / 'ppt-master' / 'scripts')
    for candidate in candidates:
        if (candidate / 'pptx_shapes').is_dir():
            return candidate
    print('Error: ppt-master scripts not found; set PPT_MASTER_SCRIPTS')
    raise SystemExit(2)


sys.path.insert(0, str(_ppt_master_scripts()))
from pptx_shapes import (  # noqa: E402
    NATIVE_FALLBACK_SHA256_ATTR,
    svg_native_fallback_fingerprint,
)


def restamp(path: Path) -> int:
    raw = path.read_text(encoding='utf-8')
    root = ET.fromstring(raw)
    changed = 0
    for marker in root.iter():
        if marker.get('data-pptx-replace-with') is None:
            continue
        old = marker.get(NATIVE_FALLBACK_SHA256_ATTR)
        new = svg_native_fallback_fingerprint(marker, document_root=root)
        if old == new:
            print(f'  {path.name}: {marker.get("data-pptx-replace-with")} baseline already fresh')
            continue
        if old is None:
            print(f'Error: {path.name} marker has no {NATIVE_FALLBACK_SHA256_ATTR}')
            raise SystemExit(1)
        raw = raw.replace(old, new)
        changed += 1
        print(f'  {path.name}: {old[:12]}… -> {new[:12]}…')
    if changed:
        path.write_text(raw, encoding='utf-8')
    return changed


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        raise SystemExit(2)
    total = 0
    for argument in sys.argv[1:]:
        path = Path(argument)
        if not path.is_file():
            print(f'Error: not a file: {path}')
            raise SystemExit(1)
        total += restamp(path)
    print(f'[Done] re-stamped {total} marker(s)')


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except Exception as error:  # keep stdout agent-friendly
        print(f'Error: {error}')
        raise SystemExit(1)
