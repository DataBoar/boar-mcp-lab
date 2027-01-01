# NSA MCP security CSI primer

**Source (authority):** NSA Artificial Intelligence Security Center
(AISC), Cybersecurity Information Sheet, *Model Context Protocol (MCP):
Security Design Considerations for AI-Driven Automation*, reference
U/OO/6030316-26 (PP-26-1834), public release, 20 May 2026.

Official URLs (do not commit the PDF):

- Document: <https://www.nsa.gov/Portals/75/documents/Cybersecurity/CSI_MCP_SECURITY.pdf>
  (also mirrored at
  <https://media.defense.gov/2026/Jun/02/2003943289/-1/-1/0/CSI_MCP_SECURITY.PDF>)
- Press release:
  <https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4496698/nsa-releases-security-design-considerations-for-ai-driven-automation-leveraging/>

> **Status of this primer:** both official URLs refuse automated download
> (HTTP 403 for non-browser agents, reproduced 2027-01-01). This primer is
> written from the press release and two independent secondary summaries
> (al-ice.ai, 2026-05-25; llm-hacking.com, 2026-05-28), not from a read of
> the PDF. **The operator must open the PDF in a browser and re-check this
> primer against the original before it is treated as read.** The Issue #6
> checklist item "read each document before summarizing" is therefore
> *deliberately* incomplete for this one source.

## What it is

A 15–17 page government posture document (page count varies between
secondary sources; confirm on the original) framing MCP security as
**design-level, not endpoint-level**: "MCP's rapid proliferation has
outpaced the development of its security model." It is not a CVE
advisory. Structure, per the secondary summaries:

- **Eight classes of weakness** in MCP deployments:
  1. access control (optional session-to-identity binding, no native RBAC)
  2. insecure context/data serialization (permissive deserialization)
  3. poor approval workflows (capability changes on trusted servers
     bypass re-consent)
  4. token/session security (lifecycle, refresh, revocation, replay
     not mandated)
  5. misconfiguration (one server repurposed across data domains)
  6. inconsistent behaviors (implementation drift as an attack
     primitive)
  7. poor or missing audit logs
  8. DoS / fatigue techniques (prompt storms, "lethargy" via complex
     legitimate requests)
- **Five cited real-world incidents** (tool parameter injection; tool
  invocation path confusion / naming collisions; unrestricted GitHub MCP
  access; WhatsApp MCP exfiltration via malicious-then-benign tool
  descriptions; CVE-2025-49596 in MCP-Inspector).
- **Nine defensive recommendations**, operational in focus:
  1. inventory and pin supported MCP servers;
  2. design trust boundaries and align tools with data classification
     (local servers for private data; filtering egress proxy or DLP in
     front of anything reaching the internet);
  3. validate parameters in context, not just by schema shape;
  4. sandbox every tool execution (seccomp/AppArmor/SELinux, namespaces);
  5. sign MCP messages with expiry and replay protection (the protocol
     does not enforce integrity itself);
  6. treat every tool output as untrusted input to the next step
     (filtering between chained tools, indirect prompt injection,
     tool-poisoning / toolchain pivot detection);
  7. log exact parameters, identities and output hashes; route to the
     SIEM;
  8. track MCP-specific CVEs as their own workstream;
  9. scan the local network for unregistered MCP listeners.

The document also concedes that MCP-aware security proxies "remain
limited and are still maturing."

## What applies to this lab

- **Recommendation 2 (trust boundaries, local server for private data)**
  is the lab's whole shape: the MCP server runs locally over Data Boar,
  returns synthetic or aggregated data, and has no egress. The egress
  concern the CSI raises is why the lab must *not* add upstream
  integrations without a review.
- **Recommendation 6 (tool output is untrusted input)** is the direct
  basis for the lab's injection tests: findings text and file contents
  are data, and a prompt planted in them must not steer the agent.
- **Recommendation 7 (audit logs)** motivates the deterministic eval
  design: if the lab ever wires real logging, the evals must stay
  reproducible regardless.
- **Weakness class 8 (fatigue / DoS)** maps to the lab's execution
  limits in the security tests (bounded inputs, bounded responses).
- **Incident 3 (unrestricted repo access)** is the cautionary mirror of
  `data-boar#2577`: the authorization boundary of the whole lab.

## What does not apply

- OS sandboxing of tool execution (rec. 4) for the whole deployment —
  that is the host's job (the lab-op already runs Lynis hardening); the
  lab repo can only *recommend* it in docs.
- Message signing (rec. 5) — a protocol-level change that belongs to MCP
  spec work, not this repo; the lab notes it as out of scope.
- SIEM integration (rec. 7) — organizational infrastructure, not a lab
  deliverable.

## Mapping

| Recommendation / weakness | Where in this lab |
|---|---|
| Rec. 2 trust boundaries, no egress for private data | `docs/SECURITY.md`; server has no outbound calls (Step 1, PR #8) |
| Rec. 6 tool output as untrusted input | `evals/security_tests.py` injection cases (Step 4, PR #8) |
| Rec. 9 scan for unregistered listeners | Out of repo scope (host infrastructure; the lab-op is where it would run); no lab deliverable |
| Weakness 8 fatigue/DoS | Bounded input and response limits in the security tests (Step 4, PR #8) |
| Incident 3 blanket permissions | `data-boar#2577` — the read-only boundary the whole lab waits on |

---

Related: [AI RMF primer index](README.md) · [GenAI profile primer](NIST-AI-600-1.md)
