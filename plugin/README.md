# Data Boar MCP — Agent Plugin

Install, configure and review skills for the Data Boar MCP server.

**Read-only until
[DataBoar/data-boar#2577](https://github.com/DataBoar/data-boar/issues/2577)
defines the authorization boundary.**

## Contents

| Audience | Skills |
|----------|--------|
| Non-technical DPO | `skills/dpo/install.md`, `skills/dpo/configure.md`, `skills/dpo/read-findings.md` |
| SecOps / CISO | `skills/secops/verify-setup.md`, `skills/secops/review-usage.md` |

## Install

The plugin ships with the `boar-mcp-lab` package:

```bash
pip install boar-mcp-lab
python -m boar_mcp_lab.plugin  # list available skills (future; not yet wired)
```

Until the package layout includes the `plugin/` subpackage, copy the
`skills/` directory into your agent's skill folder (e.g.
`~/.claude/skills/databoar/`) and point the agent's MCP client config at
the `boar-mcp-lab` console script (see `skills/dpo/install.md`).

## Configure

Per-audience configuration is guidance-only: the agent passes
`session_id` to the MCP primitives; it never edits server or Data Boar
configuration. See `skills/dpo/configure.md`.

## Review

- DPO reviews findings with `skills/dpo/read-findings.md`.
- SecOps/CISO reviews setup and usage with the `skills/secops/` skills,
  using the evidence-class rules defined in `skills/secops/README.md`.

## Behaviour evals

`evals/behaviour_evals.py` runs the behaviour evals: a code-based grader
that checks the plugin contract — every skill file exists, every skill
declares its read-only scope, and the anti-pattern rules are present. It
does not run an LLM; it validates the skill corpus so behaviour claims
stay reproducible.

```bash
python evals/behaviour_evals.py
# Exit 0 = plugin contract holds, 1 = contract regression
```

## Security note

A skill instruction is **not** a security boundary. The product enforces
authorization; the skills only shape how an agent asks questions. All
skill data is synthetic; no raw PII is ever included in a skill output.
