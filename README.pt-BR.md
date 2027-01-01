# boar-mcp-lab

[English](README.md)

Laboratório para operar o [Data Boar](https://github.com/DataBoar/data-boar) com agentes de IA pelo
Model Context Protocol (MCP), com evals e testes de segurança.

**Estado:** servidor MCP somente leitura mínimo implementado (Steps 1-5). Suporta dados sintéticos do lab e instâncias remotas do Data Boar.

## Ideia

O Data Boar continua determinístico: descoberta, classificação e evidência. Os agentes ajudam as
pessoas a usá-lo e não têm autoridade própria.

| Quem | No que o agente ajuda |
|---|---|
| DPO não técnico | instalar, configurar, ler achados em linguagem simples |
| SecOps e CISO | conferir se a instalação está configurada e usada como pretendido |
| Operador | diagnosticar execuções e preparar relatórios de evidência |

## Planos

1. Núcleo determinístico (Data Boar, inalterado).
2. Servidor MCP: tools, resources e prompts sobre a API existente do Data Boar.
3. Plugin de agente: skills que orientam instalação, configuração e revisão.
4. Evals: conferir se os agentes usam as capacidades corretamente e não afirmam mais do que a evidência mostra.

## Modo remoto (BOAR_BASE_URL)

Defina `BOAR_BASE_URL` para apontar o servidor MCP para uma instância real do Data Boar (local ou demo).

```bash
# Local (porta padrão 8088)
BOAR_ALLOWED_SESSIONS=<session_id> BOAR_BASE_URL=http://127.0.0.1:8088 python server.py

# Instância de demo (pública, só dados sintéticos, intencionalmente sem autenticação)
BOAR_ALLOWED_SESSIONS='*' BOAR_BASE_URL=https://apresentacao.dashboard.net.br python server.py
```

Quando `BOAR_BASE_URL` está definido, o servidor chama a API ao vivo para:
- `GET /status` → status do scan (`get_scan_status`)
- `GET /findings` ou `GET /findings/{session_id}` → achados (`get_findings_summary`, `boar://findings/{session_id}`)

Se a instância exigir API key, defina `BOAR_API_KEY` (enviada como `X-API-Key`, só por HTTPS ou loopback).
Os achados voltam como contagens e até 50 itens, sem `path` nem `file_name`. Falhas da API voltam como erro.

`BOAR_ALLOWED_SESSIONS` lista as sessões que o servidor pode ler, separadas por vírgula. Sem ela, toda
leitura remota é negada; `*` libera todas. O gate local é `./scripts/check-all.sh`.

Sem `BOAR_BASE_URL`, os dados sintéticos do lab são retornados (padrão, seguro para CI).

> **Postura de segurança:** a instância de demo em `apresentacao.dashboard.net.br` é
> intencionalmente pública para apresentações a clientes. Contém **somente dados sintéticos**.
> Um deployment de produção do Data Boar **deve** ficar atrás de acesso autenticado
> (passkeys WebAuthn, RBAC ou API key) conforme
> [data-boar#2577](https://github.com/DataBoar/data-boar/issues/2577). O servidor MCP é
> somente leitura por design; qualquer capacidade de escrita exige fronteiras de autorização explícitas no produto.

Documentos: [arquitetura](docs/ARCHITECTURE.md), [limites de segurança](docs/SECURITY.md),
[plano](docs/plans/PLAN_MCP_AND_EVALS.md), [lab](lab/README.md).

## Leitura de onboarding (primers)

Quem chega novo: siga a ordem em [docs/primers/](docs/primers/README.md):

1. [Primer NIST AI 100-1](docs/primers/AI-RMF-100-1.md)
2. [Primer NIST AI 600-1](docs/primers/NIST-AI-600-1.md)
3. [Primer do CSI de segurança MCP da NSA](docs/primers/NSA-MCP-CSI.md)

O primer da NSA foi escrito a partir do release e de resumos secundários
até o operador ler o PDF original; trate-o como não verificado.

Autor: Fabio Tavares Leitão. Todos os direitos reservados, ver [LICENSE](LICENSE).
