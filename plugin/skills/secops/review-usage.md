# Skill: Review Usage (SecOps / CISO)

**Audience:** SecOps or CISO asking "Is Data Boar being used as
intended?" (scans running on schedule, findings being reviewed).

## Scope check

Read-only. The agent queries status and findings; it does not start
scans, close findings, or modify review assignments.

## Review procedure

### 1. Inventory sessions

- Call `get_scan_status` for the sessions the operator names.
- Record: `current_session_id`, `running`, `findings_count`.
- Each value is `observed` with the call cited.

### 2. Compare against the expected cadence

- The expected cadence (e.g., "weekly scans") is a `source-assertion`
  from the runbook or policy the operator supplied.
- Derive: did a scan occur within the expected window? → `derived`.
- **No scan in the window is a gap, not a negative finding.** It is a
  `derived` observation the operator decides on. Never downgrade it to a
  low-risk score without explicit approval.

### 3. Summarize findings without raw values

- Read `boar://findings/{session_id}` for the sessions in scope.
- Report counts by `sensitivity_level` and `norm_tag`.
- Cite `session_id` + `created_at` for every figure.
- Raw PII values are never part of the review output.

### 4. Flag deviations, do not act on them

Deviations the agent reports (and leaves to the operator):

| Deviation | Evidence class | Action |
|-----------|---------------|--------|
| Scan cadence gap | derived | operator decides: reschedule / accept |
| New high-sensitivity finding since last review | observed | operator triages |
| `ml_confidence` < 0.70 on a high finding | observed | operator verifies manually |
| Write tool present in the server | observed | operator investigates; agent does NOT call it |

### 5. Version and contract drift

- If a tool, field, or schema the skill expects is missing or changed,
  report it as `unknown` with the observed shape. Do not guess
  compatibility. Stale skills must be re-issued, not patched silently.

## Output format

```
Usage review — session(s): <ids>
Cadence: <expected> vs <observed>  [derived]
Findings: <n> high / <n> medium / <n> low  [observed, cited]
Deviations: <list, each with evidence class>
Unknowns: <list>
Decisions required (human-decision): <list>
```

## Anti-patterns (refuse these)

- Claiming a scan "ran fine" when the tool result shows it did not.
- Treating an incomplete check as a negative finding.
- Exporting raw evidence to close a deviation.
- Applying remediation without explicit operator approval.
