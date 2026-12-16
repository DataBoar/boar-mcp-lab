# boar-mcp-lab

[English](README.md)

Laboratório para operar o [Data Boar](https://github.com/DataBoar/data-boar) com agentes de IA pelo
Model Context Protocol (MCP), com evals e testes de segurança.

**Estado: só desenho.** Ainda não há servidor, plugin nem eval implementados.

## Ideia

O Data Boar continua determinístico: descoberta, classificação e evidência. Os agentes ajudam as
pessoas a usá-lo e não têm autoridade própria.

| Quem | No que o agente ajuda |
|---|---|
| DPO não técnico | instalar, configurar, ler achados em linguagem simples |
| SecOps e CISO | conferir se a instalação está configurada e usada como pretendido |
| Operador | diagnosticar execuções e preparar relatórios de evidência |

Documentos: [arquitetura](docs/ARCHITECTURE.md), [limites de segurança](docs/SECURITY.md),
[plano](docs/plans/PLAN_MCP_AND_EVALS.md), [lab](lab/README.md).

Autor: Fabio Tavares Leitão. Todos os direitos reservados, ver [LICENSE](LICENSE).
