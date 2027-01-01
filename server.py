#!/usr/bin/env python3
"""
Read-only MCP server for Data Boar (stdio transport).

Synthetic data by default. BOAR_BASE_URL selects a Data Boar instance, and
BOAR_ALLOWED_SESSIONS lists the scan sessions this server may read.
"""

import getpass
import json
import logging
import os
import re
from collections import Counter
from contextlib import contextmanager
from urllib.parse import urlsplit

import httpx
from mcp.server import MCPServer
from mcp_types import TextContent


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SERVER_NAME = "boar-mcp-lab"
SERVER_VERSION = "0.1.0"

logger = logging.getLogger(SERVER_NAME)

SESSION_ID_RE = re.compile(r"[A-Za-z0-9_-]{1,128}")
STATUS_FIELDS = ("running", "current_session_id", "findings_count")
# path and file_name are left out on purpose: they can carry personal data.
FINDING_FIELDS = (
    "id", "source_type", "target_name", "schema_name", "table_name", "column_name",
    "data_type", "sensitivity_level", "pattern_detected", "norm_tag", "ml_confidence",
)
MAX_FINDINGS = 50


def get_boar_base_url() -> str:
    """Return the Data Boar URL, or an empty string for synthetic mode."""
    return os.environ.get("BOAR_BASE_URL", "").rstrip("/")


def authorize(session_id: str) -> None:
    """Deny by default: only sessions the operator configured may be read."""
    allowed = {s.strip() for s in os.environ.get("BOAR_ALLOWED_SESSIONS", "").split(",")} - {""}
    if "*" not in allowed and session_id not in allowed:
        raise PermissionError("session is outside BOAR_ALLOWED_SESSIONS")


@contextmanager
def audited(operation: str, session_id: str):
    """Log one audit record per call. The caller is the OS user, not a client claim."""
    record = {"caller": getpass.getuser(), "operation": operation,
              "session_id": session_id[:128], "scope": os.environ.get("BOAR_ALLOWED_SESSIONS", ""),
              "mode": "remote" if get_boar_base_url() else "synthetic", "outcome": "error"}
    try:
        yield
        record["outcome"] = "ok"
    except PermissionError:
        record["outcome"] = "denied"
        raise
    finally:
        logger.info("audit %s", json.dumps(record))


async def boar_get(path: str) -> dict:
    """GET a Data Boar endpoint. Failures raise, so the client sees an error."""
    base_url = get_boar_base_url()
    headers = {}
    api_key = os.environ.get("BOAR_API_KEY", "")
    if api_key:
        url = urlsplit(base_url)
        if url.scheme != "https" and url.hostname not in ("127.0.0.1", "localhost", "::1"):
            raise ValueError("BOAR_API_KEY requires https, except on loopback")
        headers["X-API-Key"] = api_key
    async with httpx.AsyncClient(timeout=15.0, headers=headers) as client:
        resp = await client.get(f"{base_url}{path}")
    logger.info("GET %s -> %s", path, resp.status_code)
    if resp.status_code != 200:
        raise RuntimeError(f"Data Boar returned HTTP {resp.status_code} for {path}")
    return resp.json()


async def fetch_findings(session_id: str) -> dict:
    """Read one authorized session. "latest" is checked once Data Boar resolves it."""
    if not SESSION_ID_RE.fullmatch(session_id):
        raise ValueError("invalid session_id")
    if session_id == "latest":
        data = await boar_get("/findings")
    else:
        authorize(session_id)
        data = await boar_get(f"/findings/{session_id}")
        if data["session_id"] != session_id:
            raise RuntimeError("Data Boar returned a different session")
    authorize(data["session_id"])
    return data


def count_findings(data: dict) -> dict:
    """Counts only. Names come from scanned systems, so they are untrusted."""
    findings = data["findings"]
    return {
        "content_trust": "untrusted",
        "session_id": data["session_id"],
        "count": len(findings),
        "by_sensitivity": Counter(f.get("sensitivity_level") for f in findings),
        "by_pattern": Counter(f.get("pattern_detected") for f in findings),
    }


def describe_findings(data: dict) -> dict:
    """Counts plus a capped list without file locations."""
    findings = data["findings"]
    return count_findings(data) | {
        "truncated": len(findings) > MAX_FINDINGS,
        "findings": [{k: f.get(k) for k in FINDING_FIELDS} for f in findings[:MAX_FINDINGS]],
    }


def synthetic_findings(session_id: str) -> list[dict]:
    """Lab data used when BOAR_BASE_URL is unset."""
    return [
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
        with audited("get_scan_status", session_id):
            if get_boar_base_url():
                data = await boar_get("/status")
                status = {k: data.get(k) for k in STATUS_FIELDS}
                authorize(status["current_session_id"])
                if session_id and session_id != status["current_session_id"]:
                    raise ValueError("Data Boar only reports status for the current session")
                return [TextContent(type="text", text=json.dumps(status))]

        status = {
            "running": False,
            "current_session_id": session_id or "session_12345",
            "findings_count": 2,
            "audit_log": "Sample audit log entry",
        }
        return [TextContent(type="text", text=str(status))]

    # -------------------------------------------------------------------
    # Tool: get_findings_summary
    # -------------------------------------------------------------------
    @server.tool(
        name="get_findings_summary",
        description="Count findings of a scan session by sensitivity and pattern",
    )
    async def get_findings_summary(session_id: str = "latest") -> list[TextContent]:
        """Return counts only, without individual findings."""
        with audited("get_findings_summary", session_id):
            if get_boar_base_url():
                data = await fetch_findings(session_id)
            else:
                data = {"session_id": session_id, "findings": synthetic_findings(session_id)}
            return [TextContent(type="text", text=json.dumps(count_findings(data)))]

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
        with audited("read_findings", session_id):
            if get_boar_base_url():
                summary = describe_findings(await fetch_findings(session_id))
                return [TextContent(type="text", text=json.dumps(summary))]
            findings = synthetic_findings(session_id)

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