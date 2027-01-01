# Data Boar MCP — DPO Skills

Skills for non-technical Data Protection Officers (DPOs) to install, configure,
and read findings from Data Boar via the MCP server.

**Read-only boundary:** All skills here are strictly read-only. No write,
delete, or configuration-mutation operations are authorized. This boundary
holds until [DataBoar/data-boar#2577](https://github.com/DataBoar/data-boar/issues/2577)
defines the authorization model.

## Skills

| Skill | File | Use case |
|-------|------|----------|
| Install & connect | `dpo/install.md` | First-time setup of the MCP server connection |
| Configure | `dpo/configure.md` | Point the server at a specific Data Boar instance |
| Read findings | `dpo/read-findings.md` | Query and interpret PII findings for a session |

## Conventions

- All data returned is **synthetic** in the lab environment.
- Tool calls are model-controlled; resources are app-controlled; prompts are user-controlled.
- No raw PII values are exposed — only redacted summaries and counts.
- The agent must not infer write permissions from the absence of a write tool.
