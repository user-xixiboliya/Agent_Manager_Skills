#!/usr/bin/env python3
"""Wrap a paragraph into SVG lines measured with the ppt-master checker estimator.

Usage:
    python3 wrap_svg_text.py --text "..." --size 24 --limit 1100
    python3 wrap_svg_text.py --text "..." --size 24 --limit 1100 --balanced --tspan --x 84 --dy 34

Prints one line per row with its measured width, and optionally the <tspan>
markup for the continuation lines. Widths come from text_measure.measure_text,
the same estimator the quality gate uses, so a line that fits here fits the gate.

Dependencies:
    ppt-master scripts on sys.path (see _ppt_master_scripts)
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

TOKEN_RE = re.compile(r'[A-Za-z0-9][A-Za-z0-9.\-+%–—]*|—+|\s+|.')
CLOSERS = '，。；：、）%'


def _ppt_master_scripts() -> Path:
    candidates = []
    env = os.environ.get('PPT_MASTER_SCRIPTS')
    if env:
        candidates.append(Path(env))
    candidates.append(Path(__file__).resolve().parents[2] / 'ppt-master' / 'scripts')
    candidates.append(Path.home() / '.qoder' / 'skills' / 'ppt-master' / 'scripts')
    for candidate in candidates:
        if (candidate / 'text_measure.py').exists():
            return candidate
    print('Error: ppt-master scripts not found; set PPT_MASTER_SCRIPTS')
    raise SystemExit(2)


sys.path.insert(0, str(_ppt_master_scripts()))
from text_measure import measure_text  # noqa: E402


def wrap(text: str, limit: float, size: float, family: str) -> list[str]:
    def width(value: str) -> float:
        return measure_text(value, size=size, family=family) if value else 0.0

    lines: list[str] = []
    current = ''
    for token in TOKEN_RE.findall(text):
        candidate = current + token
        if current.strip() and width(candidate.rstrip()) > limit:
            if token in CLOSERS:
                current = candidate
                continue
            lines.append(current.rstrip())
            current = token.lstrip() if token.strip() else ''
        else:
            current = candidate
    if current.strip():
        lines.append(current.rstrip())
    return lines


def balanced(text: str, limit: float, size: float, family: str) -> list[str]:
    total = measure_text(text, size=size, family=family)
    target = len(wrap(text, limit, size, family))
    for factor in (1.04, 1.07, 1.10, 1.15):
        lines = wrap(text, min(limit, total / target * factor), size, family)
        if len(lines) <= target:
            return lines
    return wrap(text, limit, size, family)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--text', required=True)
    parser.add_argument('--size', type=float, default=24)
    parser.add_argument('--limit', type=float, required=True,
                        help='maximum line width in px (container right edge minus text x)')
    parser.add_argument('--family', default='Microsoft YaHei, Arial, sans-serif')
    parser.add_argument('--balanced', action='store_true',
                        help='even out line lengths instead of filling greedily')
    parser.add_argument('--tspan', action='store_true',
                        help='print <tspan> markup for the continuation lines')
    parser.add_argument('--x', default=None, help='x attribute for emitted tspans')
    parser.add_argument('--dy', default=None, help='dy attribute for emitted tspans')
    args = parser.parse_args()

    lines = (balanced if args.balanced else wrap)(
        args.text, args.limit, args.size, args.family
    )
    for line in lines:
        width = measure_text(line, size=args.size, family=args.family)
        flag = 'OK ' if width <= args.limit else 'OVER'
        print(f'[{width:7.1f} {flag}] {line}')
    if args.tspan:
        attributes = ''.join(
            f' {name}="{value}"'
            for name, value in (('x', args.x), ('dy', args.dy))
            if value is not None
        )
        for line in lines:
            print(f'<tspan{attributes}>{line}</tspan>')
    print(f'[Done] {len(lines)} line(s), limit {args.limit:.0f}px at {args.size:g}px')


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except Exception as error:  # keep stdout agent-friendly
        print(f'Error: {error}')
        raise SystemExit(1)
