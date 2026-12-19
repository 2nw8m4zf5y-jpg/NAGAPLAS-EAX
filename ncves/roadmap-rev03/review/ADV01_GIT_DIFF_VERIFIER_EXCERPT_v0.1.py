# Exact excerpt from ncves/engine/adversarial_controls.py (original lines 56-105).
def _git_source_diff_evidence(scenario, repo_root):
    source_diff = scenario.get("source_diff")
    if not isinstance(source_diff, dict) or repo_root is None:
        return None, ["SOURCE_DIFF_BYTES_OR_REVISIONS_MISSING"]
    base, head, source_path = source_diff.get("base_commit"), source_diff.get("head_commit"), source_diff.get("source_path")
    if not sha40(base) or not sha40(head):
        return None, ["SOURCE_DIFF_COMMIT_IDENTITIES_INVALID"]
    relative = Path(source_path)
    if relative.is_absolute() or ".." in relative.parts:
        return None, ["SOURCE_DIFF_PATH_UNSAFE"]
    def git_bytes(*args):
        return subprocess.check_output(["git", "-C", str(repo_root), *args], stderr=subprocess.STDOUT)
    if head != git_bytes("rev-parse", "HEAD").decode().strip():
        return None, ["SOURCE_DIFF_HEAD_COMMIT_IS_NOT_CHECKED_OUT_SUT_SHA"]
    if not is_ancestor(base, head):
        return None, ["SOURCE_DIFF_BASE_IS_NOT_ANCESTOR_OF_HEAD"]
    actual_base = git_bytes("rev-parse", f"{base}:{relative.as_posix()}").decode().strip()
    actual_head = git_bytes("rev-parse", f"{head}:{relative.as_posix()}").decode().strip()
    if source_diff.get("base_blob_sha") != actual_base or source_diff.get("head_blob_sha") != actual_head:
        return None, ["SOURCE_DIFF_BLOB_METADATA_MISMATCH"]
    diff_bytes = git_bytes("diff", "--binary", "--no-ext-diff", "--no-textconv", "--no-renames", "--no-color", base, head, "--", relative.as_posix())
    if not diff_bytes:
        return None, ["SOURCE_DIFF_EMPTY"]
    digest = hashlib.sha256(diff_bytes).hexdigest()
    if source_diff.get("diff_sha256") != digest:
        return None, ["SOURCE_DIFF_DIGEST_DOES_NOT_MATCH_ACTUAL_BYTES"]
    return {"base_commit":base,"head_commit":head,"source_path":str(relative),"base_blob_sha":actual_base,"head_blob_sha":actual_head,"diff_sha256":digest,"diff_byte_count":len(diff_bytes)}, []
