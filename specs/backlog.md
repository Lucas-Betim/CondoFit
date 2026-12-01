# Backlog do produto - CondoFit

Base de produto: Gabriela Slonik da Silva e Lucas Claro de Melo Almeida, publicada em 30/11/2026. Consolidação de IDs e complemento do histórico: Lucas Betim, em **01/12/2026**, com apoio de IA (Codex).

As prioridades, estimativas e alocações dos dez itens básicos preservam a proposta publicada pelos POs. Todos os fluxos são definidos somente em [historias.md](historias.md); não há catálogos por papel. Situação de implementação é diferente da sprint planejada.

## Backlog básico

| Prioridade | ID | Item | Estimativa original | Sprint planejada pelos POs | Estado no backend |
| --- | --- | --- | --- | --- | --- |
| 1 | ITEM-ARQ-01 | Backend em camadas, persistência e índice único diário. | 5 SP | 1 | Implementado em branch; integração na main pendente. |
| 2 | HU-05 | Identificar meu apartamento (RF-01). | 3 SP | 1 | Implementado e testado. |
| 3 | HU-01 | Reservar a academia (RF-02). | 5 SP | 1 | Implementado e testado. |
| 4 | HU-06 | Receber confirmação por e-mail (RF-04). | 3 SP | 1 | Arquivo local e SMTP configurável; sem envio externo real na verificação. |
| 5 | HU-03 | Consultar horários disponíveis (RF-07). | 2 SP | 1 | Implementado e testado. |
| 6 | HU-02 | Cancelar e remarcar (RF-03). | 3 SP | 1 | Implementado e testado. |
| 7 | HU-07 | Consultar reservas por data (RF-05). | 2 SP | 1 | Implementado e testado. |
| 8 | ITEM-DOC-01 | Manter spec, arquitetura, testes e guia de execução alinhados. | 2 SP | 1 | Atualização documental realizada; revisão da consolidação pendente. |
| 9 | HU-04 | Consultar minhas reservas (RF-08). | 2 SP | 2 | Já implementado/testado na base; não contar como trabalho ainda não iniciado. |
| 10 | HU-08 | Criar, consultar e editar/encerrar manutenção (RF-06/RF-09). | 5 SP | 2 | Criação/consulta implementadas; edição/encerramento pendentes. |

Total original: **25 SP na Sprint 1 e 7 SP na Sprint 2**. Esses valores não representam esforço restante nem incluem o histórico de alterações. As três histórias básicas de maior prioridade são **HU-05, HU-01 e HU-06**; o [plano de testes](../docs/plano-de-teste.md) está alinhado a elas e mantém as regressões de HU-02/HU-07.

## Acréscimos da mudança surpresa

Os SP abaixo são **estimativa técnica inicial de Lucas Betim para discussão**, elaborada nesta consolidação; não são capacidade medida nem decisão de sprint atribuída aos POs. Pontos são relativos, sem conversão automática em horas. Cada história possui uma única definição no catálogo.

| Ordem de dependência | ID | Trabalho | Estimativa técnica | Dependência | Situação |
| --- | --- | --- | --- | --- | --- |
| 1 | ITEM-MIG-01 | Tabela/índices de eventos e migração para banco existente, sem perda ou auditoria retroativa fictícia. | 3 SP | ADR-002 e RF-10 | Pendente. |
| 2 | HU-09 | Registro central e transacional em cadastros, reserva, cancelamento e manutenção (RF-10/RNF-05), incluindo autoria do bootstrap. | 5 SP | ITEM-MIG-01 e identidade existente | Pendente. |
| 3 | HU-08 (incremento) | Concluir apenas edição/encerramento de manutenção e registrar seus eventos (RF-09). | 2 SP restantes, hipótese técnica | HU-09 e manutenção existente | Pendente; não somar novamente os 5 SP originais. |
| 4 | HU-10 | Consulta autorizada, filtros, paginação e campos seguros (RF-11/RNF-06). | 3 SP | HU-09 | Pendente. |
| 5 | ITEM-QUAL-01 | Automatizar casos do histórico e verificar migração, rollback, autorização, concorrência, p95 e regressão completa; registrar resultados. | 3 SP | RF-09/10/11 implementados | Pendente; executar junto às histórias, não só no fim. |

**Esforço adicional proposto: 16 SP**, incluindo 2 SP restantes da edição de manutenção já prevista, sem reaplicar o total antigo à base já implementada. São 14 SP de novos itens e 2 SP da conclusão técnica da HU-08. Não somar 16 aos 7 SP antigos como se fossem demandas independentes.

## Efeito no backlog e decisão de sprint

- **Entra:** registro e consulta de eventos, migração e validação específica do histórico.
- **Mantém:** regras de reserva, cancelamento/remarcação, consulta e notificações; edição de manutenção continua na HU-08, sem história duplicada.
- **Fora do escopo:** frontend, pagamentos, controle físico, calendário externo, edição direta de reserva e exclusão física de registros de negócio.
- **Situação de adiamento:** nenhuma funcionalidade foi retirada ou adiada nesta consolidação em nome dos POs. A proposta técnica ainda precisa de decisão registrada para a sprint.
- **Fechamento por Rafa e POs:** confrontar os 16 SP propostos com disponibilidade real e prazo; registrar estimativa acordada, responsáveis, datas, o que entra/sai/é adiado e confirmação de prioridade por Gabriela. Se não couber na sprint, justificar, considerando o marco de integração na main em **03/12/2026 às 12h**.
- **Uso de IA:** Codex; consumo por tarefa não medido e sem uso da cota do Copilot. Não há orçamento numérico de créditos acordado registrado; não inventar esse valor.

O histórico ainda não está implementado. A presença de requisitos, estimativas e casos de teste não representa conclusão da feature.
