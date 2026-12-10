#!/usr/bin/env python3
"""Reject modifications and deletions of already-published EXCHANGE records."""
from __future__ import annotations

import argparse
import subprocess
import sys


def exchange_violations(name_status: bytes) -> list[str]:
    fields = name_status.split(b"\0")
    if fields and fields[-1] == b"":
        fields.pop()
    errors: list[str] = []
    index = 0
    while index < len(fields):
        status = fields[index].decode("ascii", errors="replace")
        index += 1
        if index >= len(fields):
            return ["Malformed git diff --name-status output"]
        path = fields[index].decode("utf-8", errors="surrogateescape")
        index += 1
        if path.startswith("EXCHANGE/") and status != "A":
            errors.append(f"{status} {path}: published exchange records are append-only")
    return sorted(errors)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True, help="Base ref or commit to compare against")
    args = parser.parse_args()
    result = subprocess.run(
        ["git", "diff", "--name-status", "-z", "--no-renames", f"{args.base}...HEAD"],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if result.returncode:
        print(result.stderr.decode("utf-8", errors="replace"), file=sys.stderr)
        return 2
    errors = exchange_violations(result.stdout)
    if errors:
        print("EAX append-only check: FAILED")
        for error in errors:
            print(f"- {error}")
        return 1
    print("EAX append-only check: PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
