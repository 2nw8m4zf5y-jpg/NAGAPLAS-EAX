"""PRR command-line validation."""
from __future__ import annotations
import argparse
from .core import main_validate

def main(argv=None):
    parser=argparse.ArgumentParser(prog="ncves-prr")
    sub=parser.add_subparsers(dest="command",required=True)
    validate=sub.add_parser("validate")
    validate.add_argument("registry_dir")
    args=parser.parse_args(argv)
    if args.command=="validate":
        return main_validate(args.registry_dir)
    return 2

if __name__=="__main__":
    raise SystemExit(main())
