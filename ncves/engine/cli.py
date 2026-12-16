"""Command-line entry point for NCVES bootstrap verification."""
import argparse
import os
import sys
from .registry import validate_file
from .integrity import read_artifact_bytes, verify_artifact_bytes


def main(argv=None) -> int:
    parser=argparse.ArgumentParser(description="Validate an NCVES typed registry and evidence.")
    sub=parser.add_subparsers(dest="command",required=True)
    validate=sub.add_parser("validate")
    validate.add_argument("registry")
    validate.add_argument("--schema",default=None)
    artifact=sub.add_parser("verify-artifact")
    artifact.add_argument("path")
    artifact.add_argument("--expected-sha256",required=True)
    artifact.add_argument("--source-revision",required=True)
    artifact.add_argument("--expected-source-revision",required=True)
    args=parser.parse_args(argv)
    if args.command=="verify-artifact":
        try:
            result=verify_artifact_bytes(read_artifact_bytes(args.path),args.expected_sha256,
                source_revision=args.source_revision,expected_source_revision=args.expected_source_revision)
        except OSError as exc:
            print(f"ARTIFACT_NOT_VERIFIED: {type(exc).__name__}: {exc}",file=sys.stderr)
            return 2
        print(f"NCVES_ARTIFACT_{result['status']} reason={result['reason']} actual_sha256={result['actual_sha256']}")
        return 0 if result["status"]=="VERIFIED" else 1
    try:
        authority_resolver=None
        token,repository=os.environ.get("GITHUB_TOKEN"),os.environ.get("GITHUB_REPOSITORY")
        if token and repository:
            from .authority import GitHubActionsAuthorityResolver
            authority_resolver=GitHubActionsAuthorityResolver(repository,token)
        errors=validate_file(args.registry,args.schema,authority_resolver=authority_resolver)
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
