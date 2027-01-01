# Primers

Onboarding reading for people working in this lab. One primer per public
reference the lab builds on. Primers summarize; the linked source is the
authority. No compliance or conformance claim is made by citing these.

| Primer | Source | Read order |
|---|---|---|
| [AI RMF 1.0 primer](AI-RMF-100-1.md) | NIST AI 100-1 | 1 |
| [GenAI profile primer](NIST-AI-600-1.md) | NIST AI 600-1 | 2 |
| [NSA MCP security CSI primer](NSA-MCP-CSI.md) | NSA AISC CSI U/OO/6030316-26 | 3 |

Source verification status:

- NIST AI 100-1 and NIST AI 600-1: read from the official PDFs.
- NSA CSI: written from the press release and secondary summaries; the
  official URLs return 403 to automated download. The operator must open
  the PDF in a browser and re-check the primer before treating it as read.

Reading order: read the two NIST documents first (risk management language
this lab speaks), then the NSA CSI (the MCP-specific security baseline it
builds on).

Each primer states: what the source is, what applies to this lab, what does
not, and where each applicable recommendation maps to a test, an issue, or
out-of-scope in this repo.

## Related

- [Architecture](../ARCHITECTURE.md)
- [Security boundaries](../SECURITY.md)
- [Plan](../plans/PLAN_MCP_AND_EVALS.md)
