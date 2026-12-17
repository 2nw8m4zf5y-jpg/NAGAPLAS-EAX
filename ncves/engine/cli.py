"""Command-line entry point for NCVES bootstrap verification."""
import argparse
import os
import sys
import sqlite3
from pathlib import Path
from .integrity import read_artifact_bytes, verify_artifact_bytes, GitHubArtifactBytesResolver
from .event_store import SQLiteEventStore, EventStoreError
from .runtime import NCVESRuntimeService


def main(argv=None) -> int:
    parser=argparse.ArgumentParser(description="Validate an NCVES typed registry and evidence.")
    sub=parser.add_subparsers(dest="command",required=True)
    validate=sub.add_parser("validate"); validate.add_argument("registry"); validate.add_argument("--schema",default=None)
    validate.add_argument("--event-store",required=True,help="Existing NCVES event-store database; create it explicitly first")
    artifact=sub.add_parser("compare-artifact-input")
    artifact.add_argument("path"); artifact.add_argument("--expected-sha256",required=True)
    artifact.add_argument("--source-revision",required=True); artifact.add_argument("--expected-source-revision",required=True)
    previous_artifact=sub.add_parser("verify-previous-github-artifact")
    previous_artifact.add_argument("--current-run-id",type=int,required=True)
    previous_artifact.add_argument("--branch",required=True)
    previous_artifact.add_argument("--artifact-name",required=True)
    previous_artifact.add_argument("--workflow-identity",required=True)
    github_artifact=sub.add_parser("verify-github-artifact")
    github_artifact.add_argument("--run-id",type=int,required=True)
    github_artifact.add_argument("--run-attempt",type=int,required=True)
    github_artifact.add_argument("--artifact-name",required=True)
    github_artifact.add_argument("--expected-source-sha",required=True)
    github_artifact.add_argument("--workflow-identity",required=True)
    event_create=sub.add_parser("event-store-create")
    event_create.add_argument("--db",required=True,help="New persistent local filesystem path; existing files are never initialized")
    event_verify=sub.add_parser("event-store-verify")
    event_verify.add_argument("--db",required=True,help="Existing NCVES SQLite database; verification is read-only")
    event_recover=sub.add_parser("event-store-recover")
    event_recover.add_argument("--db",required=True,help="Persistent local filesystem path to the NCVES SQLite database")
    args=parser.parse_args(argv)
    if args.command=="event-store-create":
        try:
            SQLiteEventStore.create_new(args.db)
        except (EventStoreError, OSError, ValueError, sqlite3.Error) as exc:
            print(f"NCVES_EVENT_STORE_CREATE_ERROR: {type(exc).__name__}: {exc}",file=sys.stderr)
            return 2
        print(f"NCVES_EVENT_STORE_CREATED path={args.db}")
        return 0
    if args.command in {"event-store-verify","event-store-recover"}:
        if not Path(args.db).is_file():
            print(f"NCVES_EVENT_STORE_ERROR: database file does not exist: {args.db}",file=sys.stderr)
            return 2
        try:
            store=SQLiteEventStore.open_existing(args.db)
            result=store.verify() if args.command=="event-store-verify" else store.recover()
        except (EventStoreError, OSError, ValueError, sqlite3.Error) as exc:
            print(f"NCVES_EVENT_STORE_ERROR: {type(exc).__name__}: {exc}",file=sys.stderr)
            return 2
        if args.command=="event-store-verify":
            print(f"NCVES_EVENT_STORE_VERIFIED streams={result['streams_checked']} events={result['events_checked']}")
        else:
            print(f"NCVES_EVENT_STORE_RECOVERED streams={result['streams_checked']} events={result['events_checked']} projections_rebuilt={result['projections_rebuilt']}")
        return 0
    token,repository=os.environ.get("GITHUB_TOKEN"),os.environ.get("GITHUB_REPOSITORY")
    if args.command=="verify-previous-github-artifact":
        if not token or not repository:
            print("ARTIFACT_NOT_VERIFIED: GITHUB_TOKEN and GITHUB_REPOSITORY are required",file=sys.stderr); return 2
        resolver=GitHubArtifactBytesResolver(repository,token)
        result=resolver.verify_previous_completed_run(
            args.current_run_id,args.branch,args.artifact_name,args.workflow_identity)
        print(f"NCVES_ARTIFACT_{result['status']} reason={result['reason']} "
              f"previous_run_id={result.get('previous_run_id')} actual_sha256={result.get('actual_sha256')}")
        return 0 if result["status"]=="VERIFIED" else 1
    if args.command=="compare-artifact-input":
        try:
            result=verify_artifact_bytes(read_artifact_bytes(args.path),args.expected_sha256,
                source_revision=args.source_revision,expected_source_revision=args.expected_source_revision)
        except OSError as exc:
            print(f"ARTIFACT_NOT_VERIFIED: {type(exc).__name__}: {exc}",file=sys.stderr); return 2
        print(f"NCVES_ARTIFACT_{result['status']} reason={result['reason']} actual_sha256={result['actual_sha256']}")
        return 0 if result["status"]=="MATCHED_INPUT_DIGEST" else 1
    if args.command=="verify-github-artifact":
        if not token or not repository:
            print("ARTIFACT_NOT_VERIFIED: GITHUB_TOKEN and GITHUB_REPOSITORY are required",file=sys.stderr); return 2
        resolver=GitHubArtifactBytesResolver(repository,token)
        result=resolver.verify(args.run_id,args.run_attempt,args.artifact_name,args.expected_source_sha,args.workflow_identity)
        print(f"NCVES_ARTIFACT_{result['status']} reason={result['reason']} actual_sha256={result.get('actual_sha256')}")
        return 0 if result["status"]=="VERIFIED" else 1
    try:
        authority_resolver=None; artifact_resolver=None; archive_resolver=None
        if token and repository:
            from .authority import GitHubActionsAuthorityResolver
            from .sources import GitHubReadOnlySourceAdapter
            from .eax_archive import EAXArchiveAdapter
            authority_resolver=GitHubActionsAuthorityResolver(repository,token)
            artifact_resolver=GitHubArtifactBytesResolver(repository,token)
            archive_resolver=EAXArchiveAdapter(GitHubReadOnlySourceAdapter(repository,token)).verify_binding
        store=SQLiteEventStore.open_existing(args.event_store)
        runtime=NCVESRuntimeService(store)
        errors,event=runtime.validate_registry_file(args.registry,args.schema,
            authority_resolver=authority_resolver,artifact_bytes_resolver=artifact_resolver,
            archive_resolver=archive_resolver)
    except Exception as exc:
        print(f"VALIDATION_ERROR: {type(exc).__name__}: {exc}",file=sys.stderr); return 2
    if errors:
        for error in errors: print(error,file=sys.stderr)
        print(f"NCVES_VALIDATION_FAIL errors={len(errors)}"); return 1
    print(f"NCVES_RUNTIME_PERSISTED event_id={event['event_id']} sequence={event['sequence']} idempotent={str(event['idempotent']).lower()}")
    print("NCVES_VALIDATION_PASS"); return 0

if __name__=="__main__": raise SystemExit(main())
