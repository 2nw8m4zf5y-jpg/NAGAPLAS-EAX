# ADR-006 Stage 1 — independent source-map and mathematical cross-check

**Date:** 2026-12-12  
**Mode:** READ-ONLY / DESIGN REVIEW  
**Disposition:** Independent working note; non-normative; not owner-approved; no implementation authorization.

## 1. Executive result

Both GigaChat Stage 1 runs #284 and #48990362530 are **REJECTED / NOT ACCEPTED**. Run #284 exposed systematic source-map errors for C02-B09…C02-B17. The subsequent run #48990362530 failed at C02-B01 because the model again supplied a synthetic, non-verbatim quote and an overlong source range. The strict gate correctly rejected both reports.

The failure is not merely formatting. The report has a systematic source-map error for C02-B09 through C02-B17: it points to PART-003 ranges where the underlying R-09/R-10/R-16/R-18/R-24/R-28 material is in PART-002, and R-26/R-27/R-29 are in PART-001/PART-004.

Independent mathematical checks confirm:
- C02-B01's universal positive-miter-parameter claim is false for arbitrary positive asymmetric half-thicknesses, with an exact rational counterexample.
- C02-B02's proposed V_out formula does not equal the described intersection of perpendiculars, with an exact rational substitution counterexample.
- C02-B03's CONVEX/STRAIGHT/REFLEX predicates overlap when eps_straight > 0.
- C02-B04 is a missing global proof, not a demonstrated contradiction.
- C02-B05's bitwise determinism is not established by angular sorting alone, but is not disproven by the cited argument.
- C02-B06 is a test-coverage recommendation; C02-B07 is an oracle/physical-model verification gap; C02-B08 is an owner-threshold decision. These should not all be represented as proven contract contradictions.

No source PART, working-copy file, product code, test register, or CI workflow was modified.

## 2. Source provenance and review boundary

The Library artifact `ADR-006_Rev2.1_working_copy.md`, version 7, was read directly. Its EAX repository mirror at `docs/gigachat/adr006/source/SOURCE-ADR-006_Rev2.1_working_copy.md` matches the Library text exactly apart from the terminal newline.

The current working file's header declares `RECOVERY WORKING COPY / NON-NORMATIVE / NOT APPROVED`. It remains the sole working baseline selected for this workstream. This note does not search for, substitute, or reconstruct another document. The declared status is a governance limitation: a review of this working baseline does not establish acceptance of a normative Rev 2.1 contract.

The source itself identifies Appendices B, D, E and F as missing and states that their content is not reconstructed. Findings that depend on those appendices must remain `UNKNOWN` or `UNDERSPECIFIED` until the relevant content is present in the working baseline or the owner resolves the dependency.

## 3. GigaChat run #284 evidence

- Workflow run: `48989803674`
- Model: `GigaChat-2`
- Result: `REJECTED_NOT_ACCEPTED`
- Input: PART-001.md through PART-004.md
- Input tokens: 14,416
- Diagnostic artifact: `16623391113`
- Artifact SHA-256: `f0869b0488a75362aae953155c8fba737b04359857f72845cb9292f51c29aed1`
- Source-coverage normalization: `true`
- Clause-register normalization: `true`
- Finding evidence batches C02-B06, C02-B07 and C02-B08: passed
- First failed batch: C02-B09

For C02-B09, the model returned:
- paraphrase: “Коллинеарность требует проверки поперечного расстояния”;
- source range: `PART-003.md:36-47`;
- an additional blockquote about `V_out` and the perpendicular lines.

The quoted PART-003 passage concerns C02-B02, not R-09 collinearity. The paraphrase is not a verbatim source quote. The model repeated the same response on retry. This is a source-selection/semantic-evidence failure; it must not be repaired by weakening the exact-source gate.

## 3.1. Subsequent Stage 1 run #48990362530

A separate Stage 1 run was triggered after the Runner update merged:

- Workflow run: `48990362530`
- Result: `REJECTED_NOT_ACCEPTED`
- Model: `GigaChat-2`
- Diagnostic artifact: `16624005833`
- Artifact SHA-256: `a35d064e14155dc0c62942f247f698e01e39146263d1f4c339314b1ac2a94af0`
- Failure: `Finding evidence retry structure is invalid: Finding C02-B01 contains an invalid local source range`.

The model cited `PART-003.md:7-28` (22 lines) and emitted a synthesized sentence combining the parameter list at lines 13-16 with the conclusion at line 22. That sentence is not a verbatim contiguous source quote. The exact conclusion is at `PART-003.md:22`: “То есть точка пересечения находится позади первого луча.” The model repeated the same addendum on retry and duplicated the entire addendum block.

This is an evidence-fidelity failure, not a reason to increase the accepted quote range or accept paraphrases. The correct response is to cite the exact supporting line(s) and preserve exact source wording.

### Finding-ID instability across runs

Finding IDs are not stable between these two model runs:
- C02-B04: global-contour proof gap in run #284; angular-sort determinism in run #48990362530.
- C02-B05: determinism in run #284; test-coverage recommendation in run #48990362530.
- C02-B06: test-coverage recommendation in run #284; minimum-angle/reflex complement in run #48990362530.
- C02-B09: collinearity in run #284; degenerate-case policy in run #48990362530.
- C02-B10: bevel endpoints in run #284; clearance in run #48990362530.

Therefore, Finding IDs generated by these reports cannot be treated as a stable registry. Any future review must bind each finding to a stable source clause/requirement identifier and preserve the ID-to-claim mapping across runs.

The second report also cites C02-B06 minimum-angle/reflex material as `PART-003.md:45-51`; the relevant R-16 source is `PART-002.md:43-51`. Its C02-B10 clearance reference `PART-003.md:28,100` should be checked against the R-28 material at `PART-002.md:68-72`. M01 bevel endpoints and M02 minimum-angle references to PART-002 are correctly located.

The source map in Section 4 applies specifically to run #284. It must not be mechanically reused for the different, unstable Finding-ID assignments in run #48990362530.

## 4. Corrected source map for C02-B01…C02-B17

The following mapping is based on the actual local numbered source lines, not the model's paraphrase.

| Finding | GigaChat source reference | Correct source range | Independent disposition |
|---|---|---|---|
| C02-B01 | PART-003:7-28 | PART-003:7-28 | Correct source. Mathematical counterexample confirmed. |
| C02-B02 | PART-003:30-47 | PART-003:30-47 | Correct source. Formula/description inconsistency confirmed. |
| C02-B03 | PART-003:49-63 | PART-003:49-63 | Correct source. Classification overlap confirmed. |
| C02-B04 | PART-003:65-76 | PART-003:65-76 | Correct source. Missing global proof; not a disproven theorem. |
| C02-B05 | PART-003:78-87 | PART-003:78-87 | Correct source. Determinism conditions are incomplete; not a complete counterexample. |
| C02-B06 | PART-003:91-100 | PART-003:89-100 | Correct location, but test coverage is an action/recommendation, not by itself a contract contradiction. |
| C02-B07 | PART-003:65-76 | PART-003:69-76 | Relevant to the need for a physical-domain definition and independent oracle; classify as verification gap. |
| C02-B08 | PART-003:89-100 | PART-003:100 | Relevant to unassigned numeric thresholds; classify as owner decision / underspecified. |
| C02-B09 | PART-003:30-47 | PART-002:13-25; candidate correction PART-002:78 | Wrong part. PART-003:30-47 is C02-B02. |
| C02-B10 | PART-003:27-41 | PART-002:27-41; candidate correction PART-002:80 | Wrong part. |
| C02-B11 | PART-003:45-51 | PART-002:43-51; candidate corrections PART-002:84-85 | Wrong part. |
| C02-B12 | PART-003:54-58 | PART-002:53-57; candidate correction PART-002:86 | Wrong part. |
| C02-B13 | PART-003:60-67 | PART-002:59-66; candidate correction PART-002:88 | Wrong part. |
| C02-B14 | PART-003:68-73 | PART-002:68-72; candidate correction PART-002:90 | Wrong part. |
| C02-B15 | PART-003:69-73 | PART-001:89 | Wrong part. |
| C02-B16 | PART-003:74-79 | PART-001:90; detail PART-004:21 | Wrong part. |
| C02-B17 | PART-003:80-85 | PART-001:92; detail PART-004:34 | Wrong part. |

### 4.1 Why the mapping matters

PART-002 contains the R-09, R-10, R-16, R-18, R-24 and R-28 sections:
- R-09 collinearity: lines 13-25;
- R-10 bevel endpoints: lines 27-41;
- R-16 minimum angle/reflex complement: lines 43-51;
- R-18 graph degree: lines 53-57;
- R-24 IEEE-754 canonicalization: lines 59-66;
- R-28 opening clearance: lines 68-72.

PART-001 contains the R-26, R-27 and R-29 register entries at lines 89-92. PART-004 gives additional domain/requirement context for R-27 at line 21 and R-29 at line 34.

The GigaChat output systematically reused similarly numbered ranges from PART-003 for findings whose actual material is in another PART. This is not an acceptable evidence mapping.

## 5. Independent mathematical checks

### 5.1 C02-B01 — exact rational convex-sector counterexample

Let:
[
N=(0,0),quad u_i=(1,0),quad n_i=(0,1),
]
[
u_j=(-3/5,4/5),quad n_j=(-4/5,-3/5),
]
with (h_i^L=1) and (h_j^R=1/10). The angle from (u_i) to (u_j) is strictly between 90° and 180°, so the sector is convex.

The left offset point on ray i is:
[
C_i^L=N+h_i^L n_i=(0,1).
]
The right offset point on ray j is:
[
C_j^R=N-h_j^R n_j=(2/25,3/50).
]

Solve the intersection of the offset supporting lines:
[
C_i^L+lambda u_i=C_j^R+mu u_j.
]
The y-coordinate gives:
[
1=3/50+(4/5)mu Rightarrow mu=47/40.
]
The x-coordinate gives:
[
lambda=2/25-(3/5)(47/40)=-5/8.
]

Thus the intersection is ((-5/8,1)), and the parameter along the first ray is negative. The universal claim that every convex sector with arbitrary positive asymmetric half-thicknesses yields positive miter parameters is therefore false.

This exact rational fixture independently confirms the source's approximate 170° / 1.0 / 0.01 counterexample in `PART-003.md:13-28`. It does not by itself select the normative fallback; that remains a contract decision.

### 5.2 C02-B02 — exact rational V_out inconsistency

Using the same basis and thicknesses:
[
C_i^L=(0,1),qquad C_j^R=(2/25,3/50).
]
The line perpendicular to the first offset supporting line and passing through (C_i^L) has direction (n_i); it passes through N because (C_i^L=N+h_i^L n_i). The corresponding line through (C_j^R) has direction (n_j); it also passes through N because (C_j^R=N-h_j^R n_j).

For nonparallel normals, the two described perpendicular lines therefore intersect at N.

The proposed formula instead gives:
[
V_{out}=N+h_i^L n_i+h_j^R n_j=(-2/25,47/50).
]
Its x-coordinate is not zero, so it is not on the first perpendicular line (x=0). Direct substitution also shows it is not on the second line. Thus the formula does not represent the described intersection as written.

The required correction is to define the two geometric lines unambiguously and derive their intersection from those equations. This is a mathematical inconsistency in the stated description/formula, not a claim about uninspected production code.

### 5.3 C02-B03 — overlapping angle classes

For any (arepsilon=	ext{eps_straight}>0):
- choose (	heta=pi-arepsilon/2): both (	heta<pi) (CONVEX) and (|	heta-pi|learepsilon) (STRAIGHT) hold;
- choose (	heta=pi+arepsilon/2): both (	heta>pi) (REFLEX) and (|	heta-pi|learepsilon) (STRAIGHT) hold.

The predicates are not mutually exclusive. The contract must define a disjoint partition or an explicit precedence/canonicalization rule. No numeric epsilon is selected here.

### 5.4 C02-B04 — global contour

The source correctly identifies missing premises: physical footprint definition, overlap ownership, boundary-intersection rules, union-boundary assembly, and an independent coverage oracle. A simple polygon and positive signed area do not establish that the polygon equals the intended physical union.

**Status:** `NOT PROVEN / UNDERSPECIFIED`, not `DISPROVEN`.

### 5.5 C02-B05 — bitwise determinism

Sorting by ((\alpha_i, canonicalRayId)) is insufficient by itself unless the contract also fixes stable unique IDs, duplicate/coincident-ray handling, canonical start, traversal direction, numeric profile, angle comparison and serialization. This establishes missing premises, not a demonstrated counterexample to every possible deterministic implementation.

**Status:** `NOT ESTABLISHED`, not `DISPROVEN`.

## 6. Finding classification corrections

- C02-B01, C02-B02 and C02-B03: mathematical contradictions in the stated universal claims/formula/classification.
- C02-B04: missing global proof and missing physical-domain/union specification.
- C02-B05: determinism contract incomplete; bitwise claim not established.
- C02-B06: test coverage recommendation; convert to a finite test action, not a standalone contract contradiction.
- C02-B07: independent-oracle and physical-model verification gap.
- C02-B08: owner decision required for numeric thresholds; do not present unspecified values as already approved.
- C02-B09…C02-B17: candidate findings may be valid, but the GigaChat citations are misattributed. Re-evaluate each claim against the corrected source map before accepting its severity or conclusion.

## 7. Required next actions

1. Keep run #284 rejected. Do not mark Stage 1 accepted.
2. Use the corrected PART mapping above for any subsequent review.
3. Independently check whether each candidate finding is a true contract contradiction, a missing definition, an owner decision, a verification gap, or only a test recommendation.
4. Keep exact source excerpts and ranges in the review record; do not accept model paraphrases as quotations.
5. Do not launch Stage 2 or implementation from this partial Stage 1 result.
6. Do not modify the working source or its declared status without the owner's explicit direction.

## 8. Status

- Working source/repo mirror provenance: **VERIFIED** (exact text match except terminal newline).
- C02-B01 exact rational counterexample: **PROVEN**.
- C02-B02 exact rational formula inconsistency: **PROVEN**.
- C02-B03 overlapping classifications for positive epsilon: **PROVEN**.
- C02-B04 global simple-contour guarantee: **NOT PROVEN / UNDERSPECIFIED**.
- C02-B05 bitwise determinism: **NOT ESTABLISHED**.
- C02-B06…B08 severity/classification: **NEEDS RECLASSIFICATION**.
- C02-B09…B17 source mapping: **CORRECTED IN THIS NOTE; CLAIMS STILL REQUIRE INDIVIDUAL REVIEW**.
- GigaChat Stage 1 runs #284 and #48990362530: **REJECTED / NOT ACCEPTED**.
- Finding-ID continuity across runs: **UNSTABLE / NOT ACCEPTED**.
- ADR-006 working baseline: **INCOMPLETE / NOT ACCEPTED**.
- C-02/R-08: **OPEN / BLOCKED**.
- Implementation Gate: **NOT AUTHORIZED**.

No normative source, PART file, product code, test register or CI workflow was modified.
