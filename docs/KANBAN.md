# Kanban operacional e gestão de defeitos

Fluxo sugerido: **Backlog → Ready → In Progress → QA Review → Ready for Release → Done**. Defeitos bloqueantes retornam para `In Progress`, com vínculo ao requisito e prova no card Jira.

## Políticas explícitas de WIP

- `In Progress`: máximo 3 itens por squad.
- `QA Review`: máximo 2 itens por QA.
- Expedite: permitido apenas para incidente crítico, explicitamente sinalizado; não contorna critérios de aceite.
- Cada card deve conter prioridade, risco, responsável, dependências, critérios de saída e link para evidência.

## Cerimônias e dados úteis

- **Replenishment:** ordenar backlog por risco de negócio e bloqueios, não apenas urgência percebida.
- **Daily:** inspecionar cards bloqueados, causas e necessidade de ambientes.
- **Service delivery review:** throughput, cycle time, lead time, aging, defeitos escapados e taxa de flaky tests por janela.
- **Retrospectiva:** automatizar gargalos repetitivos sem mascarar falhas. Não misturar metricamente bug achado pré-release com bug escapado em produção.

## Estados de defeito

`New → Triaged → In Progress → Ready for Retest → Verified → Closed` ou `Reopened`. Bug fechado somente com evidência de reteste e, se aplicável, regressão automatizada.

## Exemplo de card

`BUG-001 | P0 | Duplicação de fatura em retry` → Evidência: SQL de cardinalidade e payload → Identificar causa → Corrigir → Retestar API/SQL → Acrescentar caso de regressão → Aprovação do QA.

**Sem conexão Jira real:** a pasta `.github/ISSUE_TEMPLATE` e o JSON `docs/defects/` são artefatos de treinamento.
