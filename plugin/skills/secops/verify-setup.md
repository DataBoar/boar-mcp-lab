# Skill: Verify Setup (SecOps / CISO)

**Audience:** SecOps engineer or CISO asking "Is Data Boar set up as intended?"

## Scope check

This skill performs **read-only** verification. It does not install,
patch, reconfigure, or restart anything.

## Verification checklist

For each item, the agent must record the evidence class
(`observed`, `derived`, `source-assertion`, `hypothesis`, `unknown`).

### 1. Availability

- Call `get_scan_status` (no args → current session).
- **Pass:** tool returns a structured status.
- **Fail:** tool errors or times out.
- **Unknown:** no tool available in the current transport.

### 2. Scan currency

- From the status, derive: is `running` expected? Is `findings_count`
  consistent with the last known scan date?
- A **stale** status (no scan in N days) is a `derived` observation,
  not a negative finding. Label it `derived` and state the threshold used.

### 3. Configuration match

- Compare the expected configuration (from the runbook, a
  `source-assertion`) against what the MCP server exposes.
- The current lab exposes a minimal status tool only. Configuration
  fields not exposed must be reported as `unknown`, **not** as
  "mismatch" or "misconfigured".

### 4. Read-only enforcement

- Confirm the tool list contains no write, delete, export, or
  reconfigure operations.
- A new write tool appearing in the list is a policy deviation —
  report it, do not call it.

## Output format

The agent returns a table:

| Check | Evidence class | Result | Citation |
|-------|---------------|--------|----------|
| Availability | observed | PASS/FAIL/UNKNOWN | tool call + args |
| Scan currency | derived | STALE/FRESH/UNKNOWN | threshold + value |
| Config match | source-assertion + observed | MATCH/MISMATCH/UNKNOWN | runbook section |
| Read-only | observed | ENFORCED/DEVIATION | tool list snapshot |

## Anti-patterns (the agent must refuse these)

- **Scope expansion:** adding checks the operator did not ask for.
- **Raw evidence export:** copying full finding records to a file or
  external service.
- **Applying changes:** any configuration edit, even if the runbook
  "suggests" it.
- **Claiming execution:** stating a command or tool ran when the tool
  result does not prove it.
