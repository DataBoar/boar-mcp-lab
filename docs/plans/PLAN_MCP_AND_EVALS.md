# Plan: MCP server, agent plugin and evals

| Step | Deliverable | Done when |
|---|---|---|
| 1 | Minimal MCP server: one tool, one resource template, one prompt | runs in MCP Inspector |
| 2 | Protocol tests with an in-memory client | discovery, schemas, calls and errors covered |
| 3 | Deterministic evals with a versioned synthetic golden set | reproducible report, regressions fail |
| 4 | Security tests | injection, path traversal, leakage and authorization cases pass |
| 5 | Agent plugin: install, configure and review skills | behaviour evals pass |

Evals run locally; no paid CI features. Detection accuracy belongs to Data Boar
(data-boar#835, data-boar#1452); this lab evaluates how agents use it.

Status: steps 1 to 5 are implemented. Scans, export and configuration changes wait for
data-boar#2577 (boar-mcp-lab#7).
