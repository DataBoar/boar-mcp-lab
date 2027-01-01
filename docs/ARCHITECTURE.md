# Architecture

    Agent / copilot      reasoning, planning, synthesis, recommendations
          |
    MCP server           contracts, authorization, audit of calls
          |
    Data Boar            deterministic execution, evidence, verifiable results

The server holds no detection logic.

## First version: read only

| MCP primitive | Name | Data Boar route (seen on main) |
|---|---|---|
| Tool | `get_scan_status` | `GET /status` |
| Tool | `get_findings_summary` | `GET /findings/{session_id}` |
| Resource template | `boar://findings/{session_id}` | `GET /findings/{session_id}` |
| Prompt | `summarize_scan` | uses the resource above |

`lab/e2e_real_boar.py` checks these routes against a running Data Boar with its API key enabled.

Deferred until the authorization boundary exists: starting scans, exporting evidence, changing
configuration.

## SDK

Python MCP SDK, one major version pinned (2.x is current on PyPI). Do not mix v1 and v2 APIs.
