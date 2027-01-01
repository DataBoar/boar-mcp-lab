# Skill: Read Findings (DPO)

**Audience:** Non-technical DPO who wants to understand PII findings
from a Data Boar scan, without reading raw data.

**Read-only:** this skill queries findings via the MCP resource; it never
starts a scan, deletes a finding or exports raw evidence.

## What a finding is

A finding describes **where** a PII pattern was detected, **what type**
of data it is, and **how sensitive** it is. Findings never contain the
raw PII value — only the pattern name, location, and metadata.

## Reading findings

The agent reads the resource template:

```
boar://findings/{session_id}
```

For example: `boar://findings/scan_2026-01-01_a`

Each finding returned contains:

| Field | Meaning | Example |
|-------|---------|---------|
| `id` | Unique finding identifier | `"finding_1"` |
| `session_id` | The scan that produced it | `"scan_2026-01-01_a"` |
| `source_type` | Where the data lives | `"database"`, `"filesystem"` |
| `target_name` | The scanned object | `"test_db"`, `"local_files"` |
| `path` | File or connection path | `"/data/test"` |
| `file_name` | Specific file (if applicable) | `"test.csv"` |
| `data_type` | Category of data | `"PII"` |
| `schema_name` / `table_name` / `column_name` | DB location (if database) | `"users"`, `"customers"`, `"email"` |
| `sensitivity_level` | Risk tier | `"high"`, `"medium"`, `"low"` |
| `pattern_detected` | What pattern matched | `"email_address"`, `"ssn"` |
| `norm_tag` | Normalized tag for grouping | `"email"`, `"ssn"` |
| `ml_confidence` | Model confidence (0–1) | `0.95` |
| `source_mtime_ns` | Last modified (ns) | `1234567890123456789` |
| `source_size` | File size in bytes | `1024` |
| `content_fingerprint` | Hash of the matched content | `"abc123"` |
| `created_at` | When the finding was recorded | `"2026-12-30T16:46:00Z"` |
| `_origin` | Tenant and jurisdiction | `{"tenant": "test", "jurisdiction": "BR"}` |

## How the agent should present findings

1. **Group by sensitivity** — high first, then medium, then low.
2. **Summarize counts** — "3 high-sensitivity findings: 2 email_address, 1 ssn".
3. **Identify locations** — "Found in database `test_db`, table `users`, column `email`".
4. **State the jurisdiction** — "All findings are in jurisdiction BR (LGPD applies)".
5. **Do not show raw values** — never print the actual email or SSN number.
6. **Cite the source** — reference the `session_id` and `created_at` so the
   DPO can verify independently.

## Interpretation rules

- A **high** sensitivity finding requires remediation before the next audit.
- A **medium** finding should be reviewed in the next sprint.
- A **low** finding is informational; track for trend analysis.
- `ml_confidence` below 0.70 means the pattern match is uncertain; the DPO
  should verify manually before acting.
- Findings with `_origin.jurisdiction` of `"BR"` are governed by LGPD;
  `"EU"` by GDPR; `"US"` by CCPA (where applicable).

## What the agent must NOT do

- Do not attempt to read the raw file at `path` — only the finding metadata.
- Do not infer that absence of a finding means absence of PII — it means
  the scanner did not detect it in that session.
- Do not combine findings across sessions to reconstruct a raw record.
- Do not export findings to an external service without an explicit policy.
