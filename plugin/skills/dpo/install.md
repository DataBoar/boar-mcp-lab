# Skill: Install & Connect (DPO)

**Audience:** Non-technical DPO who wants to connect an AI assistant to
Data Boar compliance data.

## Pre-conditions

- Python ≥ 3.13 installed
- `uv` (or `pip`) available
- Data Boar MCP lab package available (`boar-mcp-lab`)

## Steps

1. **Install dependencies:**
   ```bash
   git clone https://github.com/DataBoar/boar-mcp-lab && cd boar-mcp-lab
   python -m venv .venv && .venv/bin/pip install .
   ```

2. **Verify the server starts (stdio mode):**
   ```bash
   .venv/bin/boar-mcp-lab
   # Expected: silent (no output). The server is waiting on stdin.
   # Ctrl-C to stop.
   ```

3. **Connect from an MCP-capable client (e.g., Claude Desktop):**
   Add to `claude_desktop_config.json`:
   ```json
   {
     "mcpServers": {
       "boar-mcp-lab": {
         "command": "/path/to/boar-mcp-lab/.venv/bin/boar-mcp-lab",
         "args": []
       }
     }
   }
   ```

4. **Verify the connection:**
   In the client, list available tools. You should see:
   - `get_scan_status` — query scan status for a session

   - `get_findings_summary` — count findings by sensitivity and pattern

   List available resource templates:
   - `boar://findings/{session_id}` — unified PII findings

   List available prompts:
   - `summarize_scan` — generate a scan summary

## What you can do (read-only)

- Call `get_scan_status` with an optional `session_id` to check scan state.
- Read `boar://findings/{session_id}` to view PII findings for a session.
- Use the `summarize_scan` prompt to get a narrative summary.

## What you cannot do

- Start, stop, or reconfigure scans.
- Delete findings or modify Data Boar configuration.
- Export raw evidence files.

These operations are deferred until the authorization boundary is defined
([data-boar#2577](https://github.com/DataBoar/data-boar/issues/2577)).

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| Server exits immediately | Missing dependency | `.venv/bin/pip install --force-reinstall .` |
| "Tool not found" in client | Server not running in client config | Verify the `command` path resolves (`which boar-mcp-lab`) |
| No findings returned | No scan session exists yet | Run a scan in Data Boar first, then query with that `session_id` |
