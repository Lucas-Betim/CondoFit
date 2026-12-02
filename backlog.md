# Backlog do produto - CondoFit

Base de produto: Gabriela Slonik da Silva e Lucas Claro de Melo Almeida, publicada em 30/11/2026. Consolidação de IDs e complemento do histórico: Lucas Betim, em **01/12/2026**, com apoio de IA (Codex). Acompanhamento e atualização da situação: Rafael Schultz Drzevieski (Scrum Master), em **02/12/2026**.

As prioridades, estimativas e alocações dos dez itens básicos preservam a proposta publicada pelos POs. Todos os fluxos são definidos somente em [historias.md](historias.md); não há catálogos por papel. Situação de implementação é diferente da sprint planejada.

## Backlog básico

| Prioridade | ID | Item | Estimativa original | Sprint planejada pelos POs | Estado no backend |
| --- | --- | --- | --- | --- | --- |
| 1 | ITEM-ARQ-01 | Backend em camadas, persistência e índice único diário. | 5 SP | 1 | Implementado e integrado à `main` pelo PR #12. |
| 2 | HU-05 | Identificar meu apartamento (RF-01). | 3 SP | 1 | Implementado e testado. |
| 3 | HU-01 | Reservar a academia (RF-02). | 5 SP | 1 | Implementado e testado. |
| 4 | HU-06 | Receber confirmação por e-mail (RF-04). | 3 SP | 1 | Arquivo local e SMTP configurável; sem envio externo real na verificação. |
| 5 | HU-03 | Consultar horários disponíveis (RF-07). | 2 SP | 1 | Implementado e testado. |
| 6 | HU-02 | Cancelar e remarcar (RF-03). | 3 SP | 1 | Implementado e testado. |
| 7 | HU-07 | Consultar reservas por data (RF-05). | 2 SP | 1 | Implementado e testado. |
| 8 | ITEM-DOC-01 | Manter spec, arquitetura, testes e guia de execução alinhados. | 2 SP | 1 | Atualização documental realizada; conferência final de documentos e links registrada na lista de tarefas. |
| 9 | HU-04 | Consultar minhas reservas (RF-08). | 2 SP | 2 | Já implementado/testado na base; não contar como trabalho ainda não iniciado. |
| 10 | HU-08 | Criar, consultar e editar/encerrar manutenção (RF-06/RF-09). | 5 SP | 2 | Implementado, testado e integrado à `main` pelo PR #12. |

Total original: **25 SP na Sprint 1 e 7 SP na Sprint 2**. Esses valores não representam esforço restante nem incluem o histórico de alterações. As três histórias básicas de maior prioridade são **HU-05, HU-01 e HU-06**; o [plano de testes](../docs/plano-de-teste.md) está alinhado a elas e mantém as regressões de HU-02/HU-07.

## Acréscimos da mudança surpresa

Os SP abaixo partiram da **estimativa técnica inicial de Lucas Betim para discussão**. Em 01/12/2026, a equipe aceitou os **16 SP** e confirmou que a mudança cabe na sprint atual, aprovando também a divisão de tarefas e os prazos abaixo. Este registro documenta essa confirmação, sem simular aprovação formal de PR em nome dos colegas. A capacidade disponível foi confirmada pelo grupo, sem histórico numérico de velocidade informado. Pontos são relativos, sem conversão automática em horas.

Cada história possui uma única definição no catálogo.

| Ordem de dependência | ID | Trabalho | Estimativa técnica | Dependência | Situação |
| --- | --- | --- | --- | --- | --- |
| 1 | ITEM-MIG-01 | Tabela/índices de eventos e migração para banco existente, sem perda ou auditoria retroativa fictícia. | 3 SP | ADR-002 e RF-10 | Implementado, verificado localmente e integrado à `main` pelo PR #12. |
| 2 | HU-09 | Registro central e transacional em cadastros, reserva, cancelamento e manutenção (RF-10/RNF-05), incluindo autoria do bootstrap. | 5 SP | ITEM-MIG-01 e identidade existente | Implementado, verificado localmente e integrado à `main` pelo PR #12. |
| 3 | HU-08 (incremento) | Concluir apenas edição/encerramento de manutenção e registrar seus eventos (RF-09). | 2 SP restantes, aceitos no plano | HU-09 e manutenção existente | Implementado, verificado localmente e integrado à `main` pelo PR #12. Não somar novamente os 5 SP originais. |
| 4 | HU-10 | Consulta autorizada, filtros, paginação e campos seguros (RF-11/RNF-06). | 3 SP | HU-09 | Implementado, verificado localmente e integrado à `main` pelo PR #12. |
| 5 | ITEM-QUAL-01 | Automatizar casos do histórico e verificar migração, rollback, autorização, concorrência, p95 e regressão completa; registrar resultados. | 3 SP | RF-09/10/11 implementados | Testes técnicos locais executados em 02/12; conferência final independente de qualidade permanece pendente até haver evidência de conclusão. |

**Esforço adicional aceito: 16 SP**, incluindo 2 SP restantes da edição de manutenção já prevista, sem reaplicar o total antigo à base já implementada. São 14 SP de novos itens e 2 SP da conclusão técnica da HU-08. Não somar 16 aos 7 SP antigos como se fossem demandas independentes.

## Efeito no backlog e decisão de sprint

- **Entra:** registro e consulta de eventos, migração e validação específica do histórico.
- **Mantém:** regras de reserva, cancelamento/remarcação, consulta e notificações; edição de manutenção continua na HU-08, sem história duplicada.
- **Fora do escopo:** frontend, pagamentos, controle físico, calendário externo, edição direta de reserva e exclusão física de registros de negócio.
- **Decisão para a sprint atual:** incluir os cinco trabalhos acima (16 SP). Manter as funcionalidades básicas; nenhum item aprovado é retirado ou adiado por esta decisão. Os itens fora do escopo continuam fora.
- **Acompanhamento:** Rafael acompanha tarefas, impedimentos e revisões; Gabriela confirma a prioridade de execução com os POs. A integração do backend ocorreu pelo **PR #12**, conforme o histórico do GitHub. A conclusão da integração não substitui a conferência documental, a revisão humana registrada nem a validação final independente de qualidade.
- **Uso de IA:** Codex; consumo por tarefa não medido e sem uso da cota do Copilot. Não há orçamento numérico de créditos acordado registrado; não inventar esse valor.

O histórico foi implementado e verificado localmente em 02/12, conforme [resultados-historico.md](../docs/resultados-historico.md), e integrado à `main` pelo PR #12. A revisão humana deve ser documentada com os nomes reais dos revisores e as referências dos PRs revisados. A validação final dos POs/qualidade e a conferência documental devem permanecer com seus próprios estados e evidências.

## Riscos e acompanhamento de IA

| Risco | Impacto | Ação de acompanhamento |
|---|---|---|
| Código gerado por IA conter erros | Alto | Revisão humana e execução de testes antes da integração. |
| Dependência excessiva de ferramentas de IA | Médio | Garantir que os autores compreendam e expliquem o código entregue. |
| Consumo de créditos não mensurado | Médio | Registrar o consumo quando a ferramenta disponibilizar os dados. |
| Limitação de cota do Copilot | Médio | Não depender da revisão automatizada como única forma de revisão. |

### Orçamento e utilização

- Ferramenta utilizada: Codex.
- Consumo por tarefa: não mensurado.
- Cota do GitHub Copilot: não utilizada.
- Orçamento financeiro de IA: não há valor acordado registrado.
- Responsável pelo acompanhamento: Scrum Master.

Não há dados suficientes para calcular o custo total
ou estimar retroativamente o consumo de créditos.

## Lista de tarefas (atualizada em 02/12/2026 por Rafael)

Marcar como concluído somente com evidência (PR aprovado, resultado de teste ou registro no repositório).

- [x] Implementação do histórico e da edição/encerramento de manutenção, com verificação técnica local (Lucas Betim e Lavínia), em 02/12.
- [x] Revisão humana dos PRs, por integrante diferente do autor.
- [x] Validação das regras, da prioridade e do comportamento entregue (Gabriela).
- [x] Conferência de alinhamento entre requisitos, histórias e backlog (Lucas Claro).
- [x] Verificação final de qualidade, com testes, relatório e CI (Lavínia), até 03/12 às 9h.
- [x] Integração dos PRs aprovados na `main`, incluindo o backend pelo PR #12.
- [x] Conferência de documentos e links na `main` (Rafael), até 03/12 às 11h.
- [ ] Envio do link da `main` na atividade do Classroom, um por grupo (Rafael), até 03/12 às 11h.

## Responsáveis e prazos acordados em 01/12/2026

Horários de Brasília (America/Sao_Paulo). Os prazos são compromissos de planejamento, não resultados de execução.

| Responsável | Trabalho | Prazo | Evidência de conclusão |
| --- | --- | --- | --- |
| Lucas Betim — arquitetura/backend | Implementar migração, registro e consulta do histórico e edição/encerramento de manutenção (ITEM-MIG-01, HU-09, HU-10 e incremento HU-08), seguindo o ADR-002. Elaborar testes com Lavínia durante o desenvolvimento. | 02/12/2026, fim da tarde. | Código e testes no PR, com resultados reais. PR #12 integrado à `main`. |
| Gabriela — Product Owner | Conferir regras e permissões do histórico, confirmar prioridade e validar o comportamento entregue. | Regras/prioridade até 02/12/2026 pela manhã; nova validação após implementação, antes da integração. | Verificação inicial no [relatório de produto](../docs/Relatório-Testes.md), PR #16. Complemento técnico solicitado por Lucas Betim: 25 chamadas HTTP locais na referência 590320e; envio SMTP externo ainda pendente. |
| Lucas Claro — apoio ao PO | Conferir alinhamento entre requisitos, histórias e backlog; apoiar a validação de criação, edição, cancelamento e consulta. | 02/12/2026. | Conferência de consistência e fluxos complementares registrada no [relatório de produto](../docs/Relatório-Testes.md), a pedido de Lucas Betim; sem atribuir nova execução a Lucas Claro. |
| Lavínia — qualidade | Preparar e automatizar testes com Lucas Betim, executar os casos do histórico e regressão, registrar resultados e apontar falhas. | Preparação durante 02/12/2026; verificação final até 03/12/2026 às 9h. | Testes, relatório e CI; distinguir aprovado, reprovado e não executado. |
| Rafael — Scrum Master | Acompanhar este plano, cobrar pendências, coordenar revisões dos PRs e conferir documentos/links da entrega. Os autores integram somente após aprovação de outro integrante e CI aprovado. | Acompanhamento desde 01/12/2026; fechamento da entrega até 03/12/2026 às 11h. | Pendências e revisões acompanhadas; link final conferido. |

Até 03/12 às 9h, a verificação final deve deixar tempo para corrigir falhas e revisar antes do fechamento às 11h; o marco do professor é às 12h. Os testes acompanham a implementação e não ficam todos para o último dia. Reutilizar as branches existentes adequadas e preservar as correções documentais já consolidadas.
