# Skill: Configure (DPO)

**Audience:** Non-technical DPO who has connected the MCP server and
needs to point it at a specific Data Boar instance or session.

## Scope

This skill is **read-only configuration guidance**. It does not modify
Data Boar's runtime configuration. It tells the agent which parameters to
pass to the MCP tools and resources.

## Configuration Parameters

| Parameter | Where used | Example | Notes |
|-----------|-----------|---------|-------|
| `session_id` | `get_scan_status` tool | `"scan_2026-01-01_a"` | Omit for the most recent session |
| `session_id` | `boar://findings/{session_id}` resource | `boar://findings/scan_2026-01-01_a` | Must match an existing scan |
| `session_id` | `summarize_scan` prompt | `{"session_id": "scan_2026-01-01_a"}` | Omit for "latest" |

## How to find the session_id

1. Ask the agent: "What scan sessions are available?"
2. The agent calls `get_scan_status` without arguments to get the current
   session.
3. For historical sessions, the DPO provides the `session_id` from their
   scan records.

## Connecting to an instance

The operator sets these in the server environment. Never ask for the key in the conversation.

| Variable | Meaning |
|---|---|
| `BOAR_BASE_URL` | Data Boar address; unset returns synthetic lab data |
| `BOAR_API_KEY` | Key, if the instance requires one |
| `BOAR_ALLOWED_SESSIONS` | Sessions the server may read; unset denies all, `*` allows all |

## Verification

After configuring, confirm by calling:

```
Tool: get_scan_status
Args: {"session_id": "<your_session>"}
```

Expected response fields:
- `running`: boolean
- `current_session_id`: string
- `findings_count`: integer

## Constraints

- Do not pass another tenant's `session_id`.
- Do not attempt to enumerate session IDs by probing sequential values.
- Without `BOAR_BASE_URL` all responses are synthetic, not evidence.
