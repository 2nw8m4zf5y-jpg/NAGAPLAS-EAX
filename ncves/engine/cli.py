"""Command-line entry point for NCVES bootstrap verification."""
import argparse
import sys
from .registry import validate_file

def main(argv=None) -> int:
    parser=argparse.ArgumentParser(description="Validate an NCVES typed registry.")
    sub=parser.add_subparsers(dest="command",required=True)
    validate=sub.add_parser("validate")
    validate.add_argument("registry")
    validate.add_argument("--schema",default=None)
    args=parser.parse_args(argv)
    try:
        errors=validate_file(args.registry,args.schema)
    except Exception as exc:
        print(f"VALIDATION_ERROR: {type(exc).__name__}: {exc}",file=sys.stderr)
        return 2
    if errors:
        for error in errors: print(error,file=sys.stderr)
        print(f"NCVES_VALIDATION_FAIL errors={len(errors)}")
        return 1
    print("NCVES_VALIDATION_PASS")
    return 0

if __name__=="__main__":
    raise SystemExit(main())

