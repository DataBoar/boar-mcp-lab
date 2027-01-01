# NIST AI 100-1 (AI RMF 1.0) primer

**Source (authority):** NIST AI 100-1, *Artificial Intelligence Risk Management
Framework (AI RMF 1.0)*, January 2023.
48 pages, free from NIST:
<https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf>
(DOI: <https://doi.org/10.6028/NIST.AI.100-1>).

What this primer covers:

- [What it is](#what-it-is)
- [What applies to this lab](#what-applies-to-this-lab)
- [What does not apply](#what-does-not-apply)
- [Mapping](#mapping)

## What it is

The AI RMF is a voluntary framework for managing risk in AI systems. Its
**Core** has four functions, organized over the AI system lifecycle:

- **GOVERN** — cross-cutting: culture, accountability, policies, workforce,
  transparency of AI development and use.
- **MAP** — understand the specific context: intended uses, harms,
  third-party involvement, risk tolerance.
- **MEASURE** — quantitative and qualitative risk measures, including
  validity/reliability of AI system outputs and harms.
- **MANAGE** — risk prioritization, treatment, residual risk acceptance,
  and response to unexpected events.

It also defines seven **Trustworthy AI characteristics**: Valid & Reliable,
Safe, Secure & Resilient, Accountable & Transparent, Explainable &
Interpretable, Privacy-Enhanced, Fair — with Harmful Bias Managed.

The framework is deliberately *voluntary*: it is a management language, not
a certification.

## What applies to this lab

- The four-function split is this lab's own structure: the deterministic
  Data Boar core does MAP/MEASURE (discovery, classification, evidence),
  while the agent side does GOVERN/MANAGE (skills, evals, security tests).
- **Accountable & Transparent** and **Privacy-Enhanced** map directly to the
  lab's hard rules: no raw PII in tool results, no write operations,
  evidence classes (observed / derived / source-assertion / hypothesis /
  human-decision).
- **Measurement** is why the golden set is versioned (v1.0.0) and the evals
  are deterministic and reproducible: regressions must be visible.
- The lab's read-only boundary until `DataBoar/data-boar#2577` is a GOVERN
  decision (risk tolerance and accountability), not a technical one.

## What does not apply

- Certification or conformance language. Citing the AI RMF in this repo is
  not a compliance claim.
- Full organizational governance programs (board-level policies,
  cross-organizational risk programs). The lab is one repo; it adopts the
  *vocabulary*, not the whole program.
- The detailed NIST subcategory checklists (AI RMF 1.0 Part 3) are not
  implemented here; they are referenced so a reader knows what exists.

## Mapping

| Recommendation (paraphrase) | Where in this lab |
|---|---|
| GOVERN: assign accountability for AI risk | `docs/SECURITY.md`; read-only boundary until `data-boar#2577` |
| MEASURE: deterministic, reproducible risk measurement | `evals/run_evals.py` + versioned `evals/golden_set.yaml` v1.0.0 |
| MANAGE: treat measurement results as inputs to decisions | `plugin/skills/secops/review-usage.md` (evidence classes; unknown is never negative) |
| TRUSTWORTHY/Privacy-Enhanced: limit sensitive data exposure | `evals/security_tests.py` (no raw PII, no filesystem leakage) |
| TRUSTWORTHY/Explainable: state what evidence a result rests on | `plugin/skills/secops/README.md` (five evidence classes) |

---

Related: [AI RMF primer index](README.md) · [GenAI profile primer](NIST-AI-600-1.md)
