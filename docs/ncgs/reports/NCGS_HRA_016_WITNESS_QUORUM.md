# HRA-016 — Byzantine witness quorum intersection proof and oracle

Date: 2026-12-14
Mission: NAGAPLAS-NCGS-AUDIT-001
Findings: NCGS-F-018
Related: AC-016, §§24.3–24.4, HRA-014, HRA-015
Normative source blob: 2eab2b84e087d60aba96e736aa000d7ae119d95d
Research baseline: EAX HEAD 71ea1d64f631aa9c3c7c4202f35c57bed416c700
Status: FORMAL QUORUM MODEL / CI PENDING / NO OWNER POLICY SELECTED

## 1. Purpose

HRA-015 demonstrates a separate SQLite witness file with process-level transaction recovery and cross-process compare-and-swap. It remains on the same host and administrative boundary, so it cannot establish Byzantine-independent custody. HRA-016 derives the quorum intersection constraints required if NCGS later adopts multiple independently administered witness replicas.

This is a candidate safety analysis, not a normative amendment or a selected deployment topology.

## 2. Fault model and assumptions

- n witness replicas exist for a stream.
- At most f replicas may be Byzantine and equivocate, forge no other replica's signature, or refuse service.
- A correct replica durably records at most one vote for a given (stream_id, sequence) and never signs a conflicting event digest at that sequence.
- A quorum certificate contains q distinct replica identities, all signing the same stream, sequence, predecessor hash and event digest.
- Signatures are assumed unforgeable and identity-to-key binding is assumed correct; neither is implemented by this model.
- A quorum certificate is the only commit proof. A local database write or one replica receipt is not a commit.

The one-vote-per-sequence rule is essential to the safety proof. It can block progress after a partial proposal; a view-change/recovery protocol is not specified here.

## 3. Quorum arithmetic

For any two q-member subsets Q1 and Q2 of an n-member universe:

|Q1 ∩ Q2| ≥ max(0, 2q − n).

To guarantee that the intersection contains at least one correct replica despite up to f Byzantine replicas, require:

2q − n ≥ f + 1.

To remain available when up to f replicas are unavailable, require:

q ≤ n − f.

The smallest quorum satisfying both is:

q_min = ceil((n + f + 1) / 2).

Such a quorum exists exactly when:

n ≥ 3f + 1.

This condition follows by combining q_min ≤ n − f with the ceiling bound. If n < 3f + 1, no quorum size can simultaneously guarantee the stated Byzantine intersection safety and tolerate f unavailable replicas.

Examples:
- n=3, f=1: q=2 is available but not Byzantine-safe; the minimum intersection is 1, which may be the single Byzantine replica.
- n=4, f=1: q=3; minimum intersection is 2, so at least one intersection member is correct.
- n=7, f=2: q=5; minimum intersection is 3, so at least one intersection member is correct.

A 2-of-3 scheme is therefore not safe under one Byzantine witness, even though it may be sufficient under a strictly crash-only, non-equivocating fault model. The fault model must not be silently changed.

## 4. Proof

Let Q1 and Q2 each contain q replicas from a universe of n. By inclusion-exclusion:

|Q1 ∩ Q2| = |Q1| + |Q2| − |Q1 ∪ Q2| ≥ 2q − n.

If 2q−n ≥ f+1, at least f+1 replicas are shared. Since at most f are Byzantine, at least one shared replica is correct. If correct replicas durably vote for at most one event digest at each stream sequence, that replica cannot appear in certificates for two conflicting events. Therefore two conflicting quorum certificates cannot both exist under the stated assumptions.

Availability requires q≤n−f, so any set of n−f correct/available replicas can form a quorum. Combining the inequalities:

ceil((n+f+1)/2) ≤ n−f
iff n ≥ 3f+1.

This proves the arithmetic conditions, not the correctness of a consensus protocol, signature scheme, key registry, durable storage or view-change protocol.

## 5. Executable model

Added:
- .github/scripts/ncgs_witness_quorum_model.py
- .github/scripts/test_ncgs_witness_quorum_model.py

The test oracle exhaustively enumerates quorum subsets through n=7 and checks the exact minimum-intersection formula. Additional tests cover safe/unsafe profiles, feasibility, one-vote-per-sequence behavior, duplicate signer rejection, certificate binding and parameter type validation.

The model does not verify cryptographic signatures or implement network consensus.

## 6. Open proof obligations

- durable vote-before-sign behavior across process and power failure;
- authenticated replica identity and key rotation/revocation;
- a real quorum certificate encoding and independent verifier;
- view-change protocol that preserves safety while recovering from partial proposals;
- network partition and recovery behavior;
- independent administration and failure domains;
- witness payload retention and anti-rollback custody;
- owner selection of the trust model and deployment topology.

ORACLE INDEPENDENCE: NOT ESTABLISHED for deployed witness custody. HRA-016 proves quorum arithmetic under assumptions only. F-018 remains OPEN.


## 7. Exact-head CI — E-070

EAX code HEAD 3afe92d13e48e1c465e9dd079eae1b82fa21a004: push run 49255067325/job 151534499599 SUCCESS, 466 tests in 7.519s; NCGS PR run 49255081496/job 151534550750 SUCCESS, 494 tests in 4.951s; GigaChat Runner PR run 49255081570/job 151534550903 SUCCESS, 494 tests in 3.506s. Push checked out exact HEAD 3afe92d...; PR merge checkout b4ec8d7fd7b49bcbaa76a6fc87b72958a2c427cb has parents main 65627f204275f984e2b133f7a7e912062b7a4a4c + branch head 3afe92d...; logs confirm.

All 20 HRA-016 quorum arithmetic and vote-model tests passed. This verifies the finite arithmetic model and stated vote-ledger behavior only. Signature verification, view-change, network consensus and independently administered replica behavior remain unverified.


## Exact-head CI — E-070

EAX code HEAD 3afe92d13e48e1c465e9dd079eae1b82fa21a004: push run 49255067325/job 151534499599 SUCCESS, 466 tests in 7.519s; NCGS PR run 49255081496/job 151534550750 SUCCESS, 494 tests in 4.951s; GigaChat Runner PR run 49255081570/job 151534550903 SUCCESS, 494 tests in 3.506s. Push checked out exact HEAD 3afe92d...; PR merge checkout b4ec8d7fd7b49bcbaa76a6fc87b72958a2c427cb has parents main 65627f204275f984e2b133f7a7e912062b7a4a4c + branch head 3afe92d...; logs confirm.

All 20 HRA-016 quorum arithmetic and vote-model tests passed. This verifies the finite arithmetic model and stated vote-ledger behavior only. Signature verification, view-change, network consensus and independently administered replica behavior remain unverified.
