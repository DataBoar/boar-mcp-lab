# boar-mcp-lab

[Português](README.pt-BR.md)

A lab for operating [Data Boar](https://github.com/DataBoar/data-boar) with AI agents through the
Model Context Protocol (MCP), with evals and security tests.

**Status:** minimal read-only MCP server implemented (Steps 1-5). Supports synthetic lab data and remote Data Boar instances.

## Idea

Data Boar stays deterministic: discovery, classification and evidence. Agents help people use it,
and have no authority of their own.

| Who | What the agent helps with |
|---|---|
| Non-technical DPO | install, configure, read findings in plain language |
| SecOps and CISO | check whether the deployment is set up and used as intended |
| Operator | diagnose runs and prepare evidence reports |

## Planes

1. Deterministic core (Data Boar, unchanged).
2. MCP server: tools, resources and prompts over Data Boar's existing API.
3. Agent plugin: skills that guide install, configuration and review.
4. Evals: check that agents use the capabilities correctly and do not claim more than the evidence shows.

## Remote mode (BOAR_BASE_URL)

Set `BOAR_BASE_URL` to point the MCP server at a real Data Boar instance (local or demo).

```bash
# Local (default port 8088)
BOAR_ALLOWED_SESSIONS=<session_id> BOAR_BASE_URL=http://127.0.0.1:8088 python server.py

# Demo instance (public, synthetic data only, intentionally unauthenticated)
BOAR_ALLOWED_SESSIONS='*' BOAR_BASE_URL=https://apresentacao.dashboard.net.br python server.py
```

When `BOAR_BASE_URL` is set, the server calls the live API for:
- `GET /status` → scan status (`get_scan_status`)
- `GET /findings` or `GET /findings/{session_id}` → findings (`get_findings_summary`, `boar://findings/{session_id}`)

If the instance requires an API key, set `BOAR_API_KEY` (sent as `X-API-Key`, over HTTPS or loopback only).
Findings come back as counts plus up to 50 items, without `path` or `file_name`. API failures surface as errors.

`BOAR_ALLOWED_SESSIONS` lists the sessions the server may read, separated by commas. Unset means
every remote read is denied; `*` allows all. Run `./scripts/check-all.sh` for the local gate.

Without `BOAR_BASE_URL`, synthetic lab data is returned (default, safe for CI).

> **Security posture:** The demo instance at `apresentacao.dashboard.net.br` is intentionally public
> for client demonstrations. It contains **synthetic data only**. A production Data Boar deployment
> **must** be behind authenticated access (WebAuthn passkeys, RBAC, or API key) per
> [data-boar#2577](https://github.com/DataBoar/data-boar/issues/2577). The MCP server is read-only
> by design; any write capability requires explicit product authorization boundaries.

## Documents

- [Architecture](docs/ARCHITECTURE.md)
- [Security boundaries](docs/SECURITY.md)
- [Plan](docs/plans/PLAN_MCP_AND_EVALS.md)
- [Lab](lab/README.md)

## Onboarding reading (primers)

New readers: work through [docs/primers/](docs/primers/README.md) in the
order given there:

1. [NIST AI 100-1 primer](docs/primers/AI-RMF-100-1.md)
2. [NIST AI 600-1 primer](docs/primers/NIST-AI-600-1.md)
3. [NSA MCP security CSI primer](docs/primers/NSA-MCP-CSI.md)

The NSA primer is written from the press release and secondary summaries
until the operator reads the original PDF; treat it as unverified.

Author: Fabio Tavares Leitão. All rights reserved, see [LICENSE](LICENSE).
