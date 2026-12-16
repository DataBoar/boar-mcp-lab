# boar-mcp-lab

[Português](README.pt-BR.md)

A lab for operating [Data Boar](https://github.com/DataBoar/data-boar) with AI agents through the
Model Context Protocol (MCP), with evals and security tests.

**Status: design only.** No server, plugin or eval is implemented yet.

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

## Documents

- [Architecture](docs/ARCHITECTURE.md)
- [Security boundaries](docs/SECURITY.md)
- [Plan](docs/plans/PLAN_MCP_AND_EVALS.md)
- [Lab](lab/README.md)

Author: Fabio Tavares Leitão. All rights reserved, see [LICENSE](LICENSE).
