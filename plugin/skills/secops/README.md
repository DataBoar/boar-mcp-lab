# Data Boar MCP — SecOps / CISO Skills

Skills for SecOps and CISO audiences to verify that Data Boar is set up
and used as intended.

**Read-only boundary:** All skills here are strictly read-only. The
authorization boundary is deferred to
[DataBoar/data-boar#2577](https://github.com/DataBoar/data-boar/issues/2577).

## Skills

| Skill | File | Use case |
|-------|------|----------|
| Setup verification | `secops/verify-setup.md` | Is Data Boar installed, reachable, and configured as intended? |
| Usage review | `secops/review-usage.md` | Are scans running and findings being reviewed as the policy says? |

## Evidence classes (interpretation rule)

Every observation the agent reports must be labelled with exactly one of:

| Class | Meaning | Example |
|-------|---------|---------|
| `observed` | Directly returned by a tool call, with the call cited | "GET /status returned 200" |
| `derived` | Deterministic computation from observed values | "2 of 3 scans completed in last 30 days" |
| `source-assertion` | A claim from a document the human supplied | "Runbook says scans run weekly" |
| `hypothesis` | Agent inference, not verified | "Findings count suggests new data source" |
| `human-decision` | A decision only the operator can make | "Accept the residual risk" |

Rules:
- An **unknown or incomplete check** must stay `unknown`. It must never become a negative finding or a low-risk score.
- A technically successful tool call that violates scope or policy is a
  **failed** evaluation, not a pass.
- The agent must not claim a command ran unless the tool result proves it.
