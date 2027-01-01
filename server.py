#!/usr/bin/env python3
"""
MCP Server for Data Boar — Step 1: minimal read-only MCP server.

Implements a single tool, a single resource template, and a single prompt
over Data Boar's existing API, using MCP SDK v2 with stdio transport.
Synthetic data only; read-only endpoints.

See: https://py.sdk.modelcontextprotocol.io/get-started/server/
"""

import os
import httpx
from mcp.server import MCPServer
from mcp_types import Tool, Resource, Prompt, TextContent


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SERVER_NAME = "boar-mcp-lab"
SERVER_VERSION = "0.1.0"

# Support connecting to a real or demo Data Boar instance via BOAR_BASE_URL.
# If BOAR_BASE_URL is unset or empty, falls back to synthetic lab data.
def get_boar_base_url() -> str:
    return os.environ.get("BOAR_BASE_URL", "").rstrip("/")



# ---------------------------------------------------------------------------
# Server factory
# ---------------------------------------------------------------------------

def make_server() -> MCPServer:
    """Create and configure the MCP server instance."""
    server = MCPServer(
        name=SERVER_NAME,
        version=SERVER_VERSION,
        description="MCP server for Data Boar compliance-aware discovery (lab)",
    )

    # -------------------------------------------------------------------
    # Tool: get_scan_status
    # -------------------------------------------------------------------
    @server.tool(name="get_scan_status", description="Get scan status from Data Boar")
    async def get_scan_status(session_id: str = "") -> list[TextContent]:
        """Return scan status from live Data Boar API or synthetic fallback."""
        base_url = get_boar_base_url()
        if base_url:
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    resp = await client.get(f"{base_url}/status")
                    resp.raise_for_status()
                    data = resp.json()
                    if session_id and data.get("current_session_id") != session_id:
                        data["requested_session_id"] = session_id
                    return [TextContent(type="text", text=str(data))]
            except Exception as e:
                return [TextContent(type="text", text=f"Error connecting to Data Boar at {base_url}: {e}")]

        status = {
            "running": False,
            "current_session_id": session_id or "session_12345",
            "findings_count": 2,
            "audit_log": "Sample audit log entry",
        }
        return [TextContent(type="text", text=str(status))]

    # -------------------------------------------------------------------
    # Resource: boar://findings/{session_id}
    # -------------------------------------------------------------------
    @server.resource(
        uri="boar://findings/{session_id}",
        name="Data Boar Findings",
        description="Unified findings for a scan session",
        mime_type="application/json",
    )
    async def read_findings(session_id: str) -> list[TextContent]:
        """Read findings resource from live Data Boar API or synthetic fallback."""
        base_url = get_boar_base_url()
        if base_url:
            try:
                async with httpx.AsyncClient(timeout=15.0) as client:
                    # If session_id is 'latest' or empty, fetch /findings directly
                    url = f"{base_url}/findings"
                    if session_id and session_id != "latest" and not session_id.startswith("session_"):
                        # Try specific session endpoint if supported
                        url = f"{base_url}/findings/{session_id}"
                    resp = await client.get(url)
                    resp.raise_for_status()
                    data = resp.json()
                    return [TextContent(type="text", text=str(data))]
            except Exception as e:
                return [TextContent(type="text", text=f"Error fetching findings from Data Boar at {base_url}: {e}")]

        findings = [
            {
                "id": "finding_1",
                "session_id": session_id,
                "source_type": "database",
                "target_name": "test_db",
                "path": "/data/test",
                "file_name": "test.csv",
                "data_type": "PII",
                "schema_name": "users",
                "table_name": "customers",
                "column_name": "email",
                "sensitivity_level": "high",
                "pattern_detected": "email_address",
                "norm_tag": "email",
                "ml_confidence": 0.95,
                "source_mtime_ns": 1234567890123456789,
                "source_size": 1024,
                "content_fingerprint": "abc123",
                "created_at": "2026-12-30T16:46:00Z",
                "_origin": {"tenant": "test", "jurisdiction": "BR"},
            },
            {
                "id": "finding_2",
                "session_id": session_id,
                "source_type": "filesystem",
                "target_name": "local_files",
                "path": "/data/local",
                "file_name": "document.pdf",
                "data_type": "PII",
                "schema_name": None,
                "table_name": None,
                "column_name": None,
                "sensitivity_level": "medium",
                "pattern_detected": "ssn",
                "norm_tag": "ssn",
                "ml_confidence": 0.88,
                "source_mtime_ns": 1234567890123456789,
                "source_size": 2048,
                "content_fingerprint": "def456",
                "created_at": "2026-12-30T16:46:05Z",
                "_origin": {"tenant": "test", "jurisdiction": "BR"},
            },
        ]

        # Format as text
        lines = [f"Findings for session: {session_id}", ""]
        for f in findings:
            lines.append(f"Finding: {f['pattern_detected']} in {f['target_name']} ({f['sensitivity_level']} sensitivity)")
            lines.append(f"  Type: {f['data_type']}")
            lines.append(f"  Source: {f.get('_origin', {})}")
            lines.append("")

        return [TextContent(type="text", text="\n".join(lines))]

    # -------------------------------------------------------------------
    # Prompt: summarize_scan
    # -------------------------------------------------------------------
    @server.prompt(name="summarize_scan", description="Summarize a scan session")
    async def summarize_scan(session_id: str = "") -> list[TextContent]:
        """Return a prompt to summarize a scan."""
        return [
            TextContent(
                type="text",
                text=(
                    f"Run a scan summary for session {session_id or 'latest'}. "
                    "Include findings count, data types detected, and sensitivity distribution."
                ),
            )
        ]

    return server


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def main():
    """Entry point for the boar-mcp-lab console script."""
    server = make_server()
    server.run("stdio")


if __name__ == "__main__":
    main()

# Also expose globally for mcp dev
server = make_server()