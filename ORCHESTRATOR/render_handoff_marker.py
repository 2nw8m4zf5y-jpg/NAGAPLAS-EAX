#!/usr/bin/env python3
"""Render a verified pending EAX terminal handoff marker."""
from __future__ import annotations

import argparse
from pathlib import Path

from protocol_validation import render_handoff_marker
from validate_eax import validate_repository


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("handoff_id")
    parser.add_argument("repository_root", nargs="?", default=".", type=Path)
    args = parser.parse_args()
    errors = validate_repository(args.repository_root)
    if errors:
        print("EAX handoff marker: BLOCKED")
        for error in errors:
            print(f"- {error}")
        return 1
    try:
        print(render_handoff_marker(args.repository_root, args.handoff_id))
    except (OSError, ValueError, KeyError) as exc:
        print(f"EAX handoff marker: BLOCKED: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
