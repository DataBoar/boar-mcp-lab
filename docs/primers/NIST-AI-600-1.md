# NIST AI 600-1 (GenAI profile) primer

**Source (authority):** NIST AI 600-1, *Artificial Intelligence Risk
Management Framework (AI RMF 1.0) Generative Artificial Intelligence (GAI)
Profile*, July 2024.
64 pages, free from NIST:
<https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf>
(DOI: <https://doi.org/10.6028/NIST.AI.600-1>).

What this primer covers:

- [What it is](#what-it-is)
- [What applies to this lab](#what-applies-to-this-lab)
- [What does not apply](#what-does-not-apply)
- [Mapping](#mapping)

## What it is

A cross-sectoral profile of the AI RMF for Generative AI (GAI). It defines
risks that are **unique to or exacerbated by GAI**, each mapped to the
AI RMF trustworthy-AI characteristics, and suggests concrete actions to
manage those risks. Representative risks named in the document:
misalignment of goals, confabulation / hallucination, malicious misuse
(including data poisoning and extraction), information integrity harms,
data privacy, cybersecurity, and human-AI interaction risks such as
overreliance and loss of skills.

The profile is explicit that GAI outputs "may be perceived and acted upon
by humans in ways that vary greatly" — the document treats the human who
consumes AI output as part of the risk system, not as an afterthought.

## What applies to this lab

This lab is exactly the pattern the profile describes: **a deterministic
core (Data Boar) whose results an agent summarizes for humans**. The
profile's central warning — that an agent can claim more than the evidence
shows — is the reason the plugin skills carry the five evidence classes
(observed / derived / source-assertion / hypothesis / human-decision) and
the hard rule that an unknown check is never reported as a negative
finding.

Specifically:

- **Confabulation risk:** agents paraphrasing deterministic results into
  plain language (the DPO skills) can invent detail. The behaviour evals
  grade the skill corpus, not a live model, precisely because the model
  layer is the confabulation surface.
- **Human overreliance:** the operator reading an agent's "the deployment
  looks fine" is the overreliance moment. Skills must say what they could
  and could not check; `review-usage.md` is written to that.
- **Prompt injection via tool output:** data under scan can contain text
  that an agent later ingests; the security tests cover the injection
  cases the lab can exercise deterministically.

## What does not apply

- Model-provider safety obligations (training data, model card
  practices). This lab runs on third-party models; those obligations are
  the provider's and the organization's, not this repo's.
- Content-generation harms (deepfakes, mass disinformation). The lab
  generates no content for third parties; its "generative" surface is the
  agent's summarization of findings, handled by the evidence-class rules.
- Ecosystem-scale risks ("algorithmic monocultures"). Out of scope for
  one lab repo; noted so a reader knows the boundary.

## Mapping

| Risk (paraphrase) | Where in this lab |
|---|---|
| Confabulation / claims beyond evidence | `plugin/skills/` evidence-class rules; `evals/behaviour_evals.py` (Step 5, PR #8) |
| Overreliance on agent output | `plugin/skills/secops/review-usage.md` "what this skill did not check" sections |
| Prompt injection via ingested data | `evals/security_tests.py` injection cases (Step 4, PR #8) |
| Data privacy | `docs/SECURITY.md` + security tests: no raw PII leaves the tool boundary |
| Misalignment of agent goals | Read-only boundary until `data-boar#2577`; skills forbid write instructions |

Until PR #8 (Steps 4–5) merges, the mapping targets for the test files
are forward references; the skill corpus and security tests land in that
PR.

---

Related: [AI RMF primer index](README.md) · [NSA MCP security CSI primer](NSA-MCP-CSI.md)
