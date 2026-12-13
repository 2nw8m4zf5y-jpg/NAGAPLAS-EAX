"""Finite-state reachability model for NCGS AC-018 / AC-022 bootstrap options."""
from collections import deque
from dataclasses import dataclass

@dataclass(frozen=True)
class Policy:
    revision: str
    exception_revision: str
    candidate_baseline_defined: bool
    ac022_baseline_kind: str  # "final" or "provisional"
    final_requires_approval_event: bool = True

@dataclass(frozen=True)
class State:
    candidate: bool = False
    pilots_pass: bool = False
    approved: bool = False
    final_manifest: bool = False
    active: bool = False

def successors(policy: Policy, s: State):
    out = []
    if policy.candidate_baseline_defined and not s.candidate and not s.approved:
        out.append(("generate_candidate", State(True, s.pilots_pass, s.approved, s.final_manifest, s.active)))
    if not s.pilots_pass:
        ready = ((policy.ac022_baseline_kind == "provisional" and s.candidate)
                 or (policy.ac022_baseline_kind == "final" and s.final_manifest))
        if ready:
            out.append(("validate_two_pilots", State(s.candidate, True, s.approved, s.final_manifest, s.active)))
    exception_applies = policy.revision == policy.exception_revision
    if not s.approved and s.pilots_pass and (exception_applies or s.final_manifest):
        out.append(("owner_approve_exact_revision", State(s.candidate, s.pilots_pass, True, s.final_manifest, s.active)))
    if s.approved and not s.final_manifest and policy.final_requires_approval_event:
        out.append(("generate_final_manifest", State(s.candidate, s.pilots_pass, s.approved, True, s.active)))
    if s.approved and s.final_manifest and not s.active:
        out.append(("activate", State(s.candidate, s.pilots_pass, s.approved, s.final_manifest, True)))
    return out

def reachable(policy: Policy):
    start=State()
    queue=deque([(start,())])
    seen={start}
    while queue:
        state,trace=queue.popleft()
        if state.active:
            return trace,seen
        for action,nxt in successors(policy,state):
            if nxt not in seen:
                seen.add(nxt)
                queue.append((nxt,trace+(action,)))
    return None,seen

def policy_options():
    return {
        "A":Policy("0.3.2","0.2.0",False,"final"),
        "B":Policy("0.3.2","0.3.2",False,"final"),
        "C":Policy("0.3.2","0.2.0",True,"provisional"),
        "B+C":Policy("0.3.2","0.3.2",True,"provisional"),
    }

if __name__=="__main__":
    for name,p in policy_options().items():
        trace,seen=reachable(p)
        print(f"{name}: reachable={trace is not None}; states={len(seen)}; trace={trace}")
