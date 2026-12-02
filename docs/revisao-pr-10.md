# Parecer técnico - PR #10

Data: 30/11/2026. Revisão solicitada por Lucas Betim e realizada com apoio do Codex. PR de Lucas Claro: [atualização de spec/backlog](https://github.com/Lucas-Betim/CondoFit/pull/10), head `1b986c389fbd571a4d84aba5aec610bfd6e316e5`, base `b07e3e7`. O PR já está integrado; este parecer não inventa uma aprovação anterior.

Comparei os documentos do PR com a entrega consolidada `13cfacb`, a análise/ADR do histórico em `f91a2bd` e a implementação básica `c2f794b`. O PR altera documentação, sem código ou testes executáveis. Não há verificação da feature pelo CI nesse diff.

## Achados que impedem aprovação

1. **Alta - histórico de alterações ausente da spec e da estimativa.** `specs/requisitos.md` termina em RF-09 (edição de manutenção); `specs/backlog.md` lista dez itens das funcionalidades existentes. Nenhum define o registro por autor/instante/antes-depois, a consulta de eventos ou seus critérios e esforço. Listar reservas antigas e manter canceladas não atende à mudança surpresa. Acrescentar os requisitos e itens próprios, com critérios de criação, edição, exclusão e consulta, RNF mensurável e decisão de capacidade da sprint. As somas 25/7 SP estão corretas, mas não estimam o histórico.
2. **Média - retorno dos catálogos duplicados.** `ENTREGAPARCIAL01.md` volta a apontar `specs/Histórias.md`, `specs/historias.md`, `specs/historias-arquiteto.md` e `specs/historiasScrumMaster.md`. O backlog usa os IDs antigos HU-PO/HU-ARQ, contrariando a consolidação solicitada pelo professor. Preservar somente `specs/historias.md`, com HU-01 a HU-08 e a autoria já registrada; alinhar os IDs do backlog e dos testes.
3. **Média - regressão na justificativa da stack e na responsabilidade.** `docs/adr/ADR-001-arquitetura.md` não preserva as alternativas Python/Node.js/Java e consequências da versão `13cfacb`. `AGENTS.md` volta a atribuir responsabilidade a quem aprova e integra, enquanto o README diz autor humano do PR. Preservar as alternativas e a regra única do autor responsável/revisor responsável pela revisão. A main também não contém o registro honesto de revisão humana existente na entrega parcial; recuperá-lo sem inventar aprovação do novo PR.

## Pontos atendidos

O RF-09 define uma edição concreta, sem edição direta de reserva; explicita administração para manutenção e a liberação após redução do bloqueio. O RF-02 mantém simultaneidade entre apartamentos e o limite diário. Há matriz de permissões e estimativas somáveis para o backlog básico. Esses avanços devem ser preservados ao corrigir as regressões.

## Limites e conclusão

Não executei testes de uma feature que esse PR não implementa. Os 44 testes do backend c2f794b são evidência separada, sem cobertura do histórico ou do RF-09. O comportamento de administração consultar disponibilidade descrito na matriz também precisa ser alinhado à API atual, que exige apartamento para esse caso.

Conclusão: **correções necessárias; não aprovar este conteúdo como concluído**. Não registrei aprovação no GitHub. A integração já realizada não elimina os achados. As correções pertencem a um novo PR de documentação, preservando o trabalho publicado do grupo e a versão consolidada da entrega anterior.


## Correções consolidadas em 01/12/2026

Na branch existente `feat/backend-base`, incorporei a base dos POs da main e preservei as correções da entrega parcial: catálogo único HU-01 a HU-10, backlog com IDs alinhados, alternativas Python/Node.js/Java e consequências no ADR-001, responsabilidade do autor humano e registro retrospectivo de revisão. A convenção não contém a pontuação solta. RF-10/RF-11 e RNF-05/06 formalizam o histórico; os casos da Lavínia foram incorporados e complementados, sem afirmar execução. A consulta administrativa de disponibilidade deixou de ser prometida sem implementação: RF-07 se aplica ao morador vinculado; administrador usa a agenda RF-05 e consulta de bloqueios RF-06.

Os achados anteriores são o registro da revisão do conteúdo original, não uma descrição de lacunas ainda presentes nesta consolidação. A decisão de incluir 16 SP na sprint e o plano de responsáveis/prazos foram confirmados por Lucas Betim em 01/12 e registrados no backlog. Permanecem pendentes implementação, testes e revisão da feature. Não houve aprovação retroativa do PR #10 nem registro de revisão humana dos novos arquivos em nome de colegas.
