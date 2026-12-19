# GigaChat retry record — NCGS-OBL-0002

Issue: #177
Case: NCVES-RM-NCGS-OBL-0002
Packet: ncves/roadmap-rev03/sources/PART-003.md
Packet blob SHA: 1ce7d1d720d6d25c9d1d50588f9e85c150ad4858

## Prior attempt

Fallback Run #77 / 50450816765 at commit 8f73547620af89ab4fc05322acda68c3a411876c:
- bridge syntax/regression tests: SUCCESS;
- source packet and owner-authored issue preflight: SUCCESS;
- GigaChat request was accepted by the bridge;
- GigaChat transport then failed with `network/TLS TimeoutError`;
- no semantic report was generated or accepted.

## Retry

Retry the same read-only bounded case on the new exact branch HEAD. Do not change NCVES runtime, canonical NCGS, frozen register, or source-candidate atomization. No acceptance effect is granted by a transport retry.
