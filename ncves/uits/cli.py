"""NCVES UITS validation and read-only pilot CLI."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from .core import run_read_only_pilot, validate_registry_directory, validate_schema_meta

def main(argv=None):
    parser=argparse.ArgumentParser(prog="ncves-uits")
    sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("check-schemas")
    v=sub.add_parser("validate"); v.add_argument("registry_dir",type=Path)
    p=sub.add_parser("pilot"); p.add_argument("registry_dir",type=Path); p.add_argument("--output",required=True,type=Path)
    args=parser.parse_args(argv)
    if args.command=="check-schemas":
        errors=validate_schema_meta()
        print(json.dumps({"status":"PASS" if not errors else "FAIL","errors":errors},indent=2))
        return 0 if not errors else 1
    if args.command=="validate":
        _,errors=validate_registry_directory(args.registry_dir)
        print(json.dumps({"status":"PASS" if not errors else "FAIL","errors":errors},indent=2))
        return 0 if not errors else 1
    report=run_read_only_pilot(args.registry_dir,args.output)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0 if report["status"]=="PASS" else 1

if __name__=="__main__": raise SystemExit(main())
