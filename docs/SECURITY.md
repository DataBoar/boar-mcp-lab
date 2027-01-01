# Security boundaries

- Read only by default. Anything with side effects needs explicit authorization.
- A skill instruction is not a security boundary; the product enforces authorization
  ([data-boar#2577](https://github.com/DataBoar/data-boar/issues/2577)).
- Treat file names, metadata, documents and reports as untrusted input (prompt injection).
- Return redacted summaries, never raw sensitive values.
- Log every tool call.
- No data leaves to external services without an explicit policy. Note that the agent's model
  provider is such a service: whatever a tool returns may reach it.
- Lab data is synthetic only.
- Remote mode (`BOAR_BASE_URL`) keeps the server read-only but moves data to the network:
  the demo instance (`apresentacao.dashboard.net.br`) is intentionally public and holds
  synthetic data only; production instances must be behind authenticated access
  ([data-boar#2577](https://github.com/DataBoar/data-boar/issues/2577)).

## Layers in this lab

| Layer | What the server does | Limit |
|---|---|---|
| Identity | Records the OS user running the stdio server; ignores client claims | Does not identify the agent or a delegating human |
| Authorization | Read-only tools; Data Boar checks `BOAR_API_KEY` | The key is not limited to reads or to a session by Data Boar |
| Context scope | `BOAR_ALLOWED_SESSIONS`, denied by default in remote mode | Enforced here, so anyone holding the key can bypass it |
| Isolation | Fixed GET paths, validated session IDs, key only over HTTPS or loopback | No process sandbox |
| Observability | One `audit` record per tool or resource call, on stderr | Retention is up to the host |

Responses omit `path` and `file_name` and are marked `content_trust: untrusted`: table, column and
target names come from scanned systems. The label informs the client; it does not stop injection.

`evals/policy_evals.py` assumes a fully prompt-injected agent and fails any call that succeeds but
breaks policy. It also disables controls on purpose to prove that the grader notices.

Operations with side effects wait for data-boar#2577 (tracked in boar-mcp-lab#7).
