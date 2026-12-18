from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from ncves.engine.ncgs_conformance import validate_ncgs_package


def _pairs(values: list[str], option: str) -> dict[str, bytes]:
    result: dict[str, bytes] = {}
    for value in values:
        if "=" not in value:
            raise ValueError(f"{option} expects KEY=PATH")
        key, path = value.split("=", 1)
        if not key or not path:
            raise ValueError(f"{option} expects KEY=PATH")
        result[key] = Path(path).read_bytes()
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fail-closed validator for a derived NCGS Rev0.3.2 package."
    )
    parser.add_argument("package", help="Path to package JSON")
    parser.add_argument(
        "--schema",
        default=str(Path(__file__).resolve().parents[1] / "schemas" / "ncgs-contract-governance.schema.json"),
    )
    parser.add_argument(
        "--spec", action="append", default=[], metavar="CONTRACT_ID[@REVISION]=PATH",
        help="Exact UTF-8 contract source bytes for a contract record",
    )
    parser.add_argument(
        "--artifact", action="append", default=[], metavar="ARTIFACT_REF=PATH",
        help="Exact bytes for an evidence artifact",
    )
    args = parser.parse_args(argv)
    package = json.loads(Path(args.package).read_text(encoding="utf-8"))
    schema = json.loads(Path(args.schema).read_text(encoding="utf-8"))
    spec_bytes = _pairs(args.spec, "--spec")
    artifact_bytes = _pairs(args.artifact, "--artifact")
    result = validate_ncgs_package(
        package, schema, spec_bytes_by_contract=spec_bytes,
        artifact_bytes_by_ref=artifact_bytes,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    if result["status"] == "PASS":
        return 0
    if result["status"] == "BLOCKED":
        return 2
    return 1


if __name__ == "__main__":
    sys.exit(main())
