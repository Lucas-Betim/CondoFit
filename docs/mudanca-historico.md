# Mudança surpresa - Histórico de alterações

Autor desta análise técnica: Lucas Betim Nobre de Oliveira - Arquiteto técnico.

Data da análise: **28/11/2026**. Elaborei a análise e a proposta arquitetural com apoio de IA (Codex).

Este documento reúne minha contribuição para a atividade B02E05. A atualização formal da spec e a decisão de prioridade, estimativa e capacidade da sprint são contribuições dos Product Owners com a equipe. O estado de cada item está discriminado ao final; esta análise não declara a funcionalidade implementada.

## A1. Solicitação de mudança

**Solicitação recebida:** histórico de alterações; toda criação, edição ou exclusão registra quem, quando e o que mudou, e o histórico pode ser consultado.

Data de apresentação da mudança: **27/11/2026**, conforme o enunciado B02E05.

Tipo: **aperfeiçoamento do sistema**. A solicitação acrescenta rastreabilidade às operações de negócio; não corrige um defeito identificado nem adapta a aplicação a uma plataforma diferente.

## A2. Base examinada e evidências

Usei como base de planejamento a entrega parcial consolidada no commit [13cfacb](https://github.com/Lucas-Betim/CondoFit/tree/13cfacb8e3a0688d3a0371ba9e912d22536ad54a). Também examinei a [main no commit b07e3e7](https://github.com/Lucas-Betim/CondoFit/tree/b07e3e7a45256e0df2ad1dab9203f56ee873a0a1) e as demais branches publicadas em 28/11/2026.

Na base examinada existem requisitos, histórias, backlog, ADR e planejamento de testes. Não existem arquivos Python do backend, migrações ou testes executáveis. A `main` ainda não contém todo o planejamento da entrega parcial. A consolidação desse planejamento na `main` é uma dependência de integração do projeto.

Distingo nesta análise:

- **Documento existente:** arquivo real e consultável no repositório.
- **Cenário planejado:** descrição de um teste a desenvolver; não é um teste existente nem uma execução aprovada.
- **Componente planejado:** caminho previsto na arquitetura; não é código implementado.

### Requisitos afetados

Cada linha parte de um requisito existente. A coluna de arquivos aponta documentos reais; a ausência de teste e código é explícita para não apresentar rastreabilidade inexistente.

| Requisito | O que muda | Testes afetados | Arquivos reais da base | Componente de implementação | Novo? |
| --- | --- | --- | --- | --- | --- |
| RF-01 - Identificação e vínculo | A identidade validada passa a fornecer o autor do evento; a consulta do histórico precisa usar o vínculo do morador para impedir acesso a outro apartamento. | Sem teste executável existente. Cenários TH-05 e TH-08. | [requisitos.md](../specs/requisitos.md), [historias.md](../specs/historias.md), [arquitetura.md](arquitetura.md). | Identificação, autorização e serviço de histórico, ainda não implementados. | Não |
| RF-02 - Reserva | A criação confirmada precisa persistir um evento com autor, instante e estado inicial, junto da reserva. | Sem teste executável existente. TH-01, TH-06 e TH-09. | [requisitos.md](../specs/requisitos.md), [historias.md](../specs/historias.md), [plano-de-teste.md](plano-de-teste.md). | Serviço e dados de reserva, ainda não implementados. | Não |
| RF-03 - Cancelamento | A exclusão lógica da reserva precisa preservar o estado anterior, o novo estado cancelado, o autor e o instante. O limite diário continua sendo liberado somente após a transação. | Sem teste executável existente. TH-03, TH-06 e TH-07. | [requisitos.md](../specs/requisitos.md), [historias.md](../specs/historias.md), [plano-de-teste.md](plano-de-teste.md). | Cancelamento e transação de dados, ainda não implementados. | Não |
| RF-04 - E-mail | O conteúdo e o destinatário não mudam. A confirmação passa a ocorrer depois da transação que inclui reserva e histórico; se o histórico falhar e houver rollback, não pode haver e-mail de sucesso. | Sem teste executável existente. TH-06. | [requisitos.md](../specs/requisitos.md), [ADR-001](adr/ADR-001-arquitetura.md), [historias.md](../specs/historias.md). | Coordenação do serviço e Adapter, ainda não implementados. | Não |
| RF-06 - Manutenção | Registrar a criação de bloqueios. Se a spec acrescentar edição ou exclusão de bloqueios para atender à mudança, essas operações também precisam do registro e de seus testes; não estão cobertas por uma implementação atual. | Sem teste executável existente. TH-01, TH-02 e TH-03, adaptados à entidade bloqueio. | [requisitos.md](../specs/requisitos.md), [historias.md](../specs/historias.md), [backlog.md](../specs/backlog.md). | Serviço e persistência de bloqueios, ainda não implementados. | Não; edição/exclusão de bloqueio ainda não são operações formalizadas nesse RF. |
| RNF-01 - Latência | A escrita adicional de histórico aumenta o trabalho da transação. O p95 inferior a 2.000 ms das operações já especificadas continua exigido; a meta da nova consulta deve constar da spec atualizada. | Sem teste executável existente. TH-10. | [requisitos.md](../specs/requisitos.md), [mini-spec.md](../specs/mini-spec.md), [plano-de-teste.md](plano-de-teste.md). | Consultas, gravações e índices de histórico, ainda não implementados. | Não |
| RNF-02 - Integridade histórica | O registro de alterações complementa o histórico de reservas canceladas. Eventos não podem desaparecer com o item nem ser alterados pela API; manter o item cancelado não substitui registrar a alteração. | Sem teste executável existente. TH-03, TH-04 e TH-06. | [requisitos.md](../specs/requisitos.md), [ADR-001](adr/ADR-001-arquitetura.md). | Armazenamento de eventos e restrições de acesso, ainda não implementados. | Não |
| RNF-ARQ-01 - Testabilidade | Os testes de serviços precisam poder substituir a persistência do histórico. A atomicidade real precisa de integração com PostgreSQL, não apenas de funções substitutas. | Sem teste executável existente. TH-06, com verificação unitária e integração separadas. | [requisitos-arquitetura.md](../specs/requisitos-arquitetura.md), [plano-de-teste.md](plano-de-teste.md), [ADR-001](adr/ADR-001-arquitetura.md). | Operação central de histórico e camada de dados, ainda não implementadas. | Não |
| RNF-ARQ-02 - Concorrência | A unicidade diária continua no banco. Dez tentativas concorrentes devem produzir uma reserva e um evento de criação, sem eventos de mutação das tentativas rejeitadas. | Sem teste executável existente. TH-09. | [requisitos-arquitetura.md](../specs/requisitos-arquitetura.md), [plano-de-teste.md](plano-de-teste.md). | Transação de reserva, índice diário e persistência de eventos, ainda não implementados. | Não |

### O que não muda e por quê

| Requisito ou decisão | O que permanece | Motivo |
| --- | --- | --- |
| RF-05 - Consulta por data | Consulta somente as reservas da data, sem alterar dados. | Consultar o histórico é um caso de uso separado; a consulta de agenda não passa a gerar eventos de mutação. |
| RF-07 - Disponibilidade | Continua considerando funcionamento, manutenção e limite diário do apartamento, sem lotação por horário. | A auditoria não muda a regra de disponibilidade. |
| RF-08 - Reservas do apartamento | Continua retornando apenas reservas do apartamento identificado. | A consulta do histórico de alterações terá seu próprio contrato e autorização; não substitui essa listagem. |
| RN-ARQ-01 a RN-ARQ-04 | Uma reserva ativa de uma hora por apartamento e dia; cancelamento permite remarcar; apartamentos diferentes podem usar o mesmo horário. | A mudança acrescenta rastreabilidade, não redefine o uso da academia. |
| ADR-001 | Monólito Python/FastAPI/PostgreSQL em camadas e Adapter de e-mail. | O componente proposto de histórico pertence à camada de dados e mantém as fronteiras existentes. |

### Métrica de rastreabilidade da base

O universo desta contagem é composto pelos oito RF de [requisitos.md](../specs/requisitos.md), dois RNF desse arquivo e dois RNF de [requisitos-arquitetura.md](../specs/requisitos-arquitetura.md): **12 requisitos existentes**. Não conto histórias, regras RN-ARQ ou novos requisitos ainda não formalizados como se fossem novos requisitos existentes.

| Medida | Resultado na base examinada |
| --- | --- |
| Requisitos existentes analisados | 12 |
| Requisitos existentes afetados direta ou indiretamente | 9 |
| Requisitos existentes sem mudança funcional nesta análise | 3 |
| Requisitos afetados sem rastreabilidade até teste executável | 9 de 9 |
| Requisitos afetados sem rastreabilidade até código implementado | 9 de 9 |
| Requisitos afetados sem cadeia completa requisito → teste → código | 9 de 9, ou 100% |
| Requisitos existentes, afetados ou não, sem código e teste executável | 12 de 12 |

Esses números descrevem uma lacuna real, não resultados de testes. A análise documental está feita, mas a parte de A2 que exige rastrear até implementação real só poderá ser completada quando a base funcional estiver disponível. Os caminhos previstos abaixo não reduzem essa contagem.

### Componentes previstos e efeito técnico

| Caminho planejado, inexistente na base | Alteração prevista |
| --- | --- |
| `app/rotas.py` | Obter a identidade validada e expor a consulta de histórico, com autorização. |
| `app/schemas.py` | Validar filtros e definir a representação dos eventos, sem aceitar autor ou instante de auditoria arbitrários enviados pelo cliente. |
| `app/servicos.py` | Coordenar autorização, operação de negócio e consulta do histórico; e-mail somente após a confirmação da transação. |
| `app/dados.py` | Controlar a transação e obter os estados anterior e posterior; chamar o registro central antes do commit. |
| `app/historico.py` | Componente da camada de dados para inserir e consultar eventos, usando a conexão/transação recebida. Não criar uma conexão ou um commit separado para o evento. |
| `migrations/001_historico.sql` | Proposta de migração para a tabela e seus índices; a numeração deve seguir a base real quando houver migrações. |
| `tests/test_historico.py` | Cenários unitários do contrato, sem banco ou e-mail reais. |
| `tests/test_historico_integracao.py` | Persistência, consulta, autorização e rollback usando PostgreSQL de teste. |
| `tests/test_reservas_integracao.py` | Regressão do limite diário e concorrência com os eventos de histórico. |

Os cinco primeiros módulos da aplicação reaproveitam a organização planejada no [documento de arquitetura](arquitetura.md); `app/historico.py`, a migração e os nomes específicos dos testes são propostas desta análise. Todos continuam inexistentes na base, e seus nomes poderão ser adequados à implementação efetiva.

### Cenários técnicos propostos para a qualidade

Não são testes existentes, resultados executados ou substitutos da spec. A equipe de qualidade transforma os cenários em casos rastreáveis aos RF/RNF que os POs formalizarem.

| ID | Cenário verificável |
| --- | --- |
| TH-01 | Criar uma reserva válida e encontrar exatamente um evento de criação com identificador do item, autor validado, instante do servidor e estado inicial; o estado anterior é vazio. |
| TH-02 | Para uma operação de edição autorizada definida na spec, alterar um campo e verificar antes/depois. Exemplo de contrato proposto: editar o motivo de um bloqueio de `preventiva` para `corretiva` e registrar exatamente essa diferença. Essa edição ainda não existe no RF-06 atual e precisa entrar no escopo formal. |
| TH-03 | Cancelar uma reserva como exclusão lógica e registrar estado ativa → cancelada, autor e instante, mantendo evento e item consultáveis. Não confundir esse cenário com uma exclusão física proibida pelo RNF-02. |
| TH-04 | Consultar eventos de um item autorizado e obter somente seus eventos, em ordem estável por instante e identificador; consulta sem eventos retorna lista vazia e não altera dados. |
| TH-05 | Tentar informar autor ou instante falsos no cliente; o evento deve usar identidade validada e relógio do servidor. Requisição sem identidade válida não efetiva mutação. |
| TH-06 | Forçar falha na inserção do histórico e verificar rollback da alteração de negócio e do evento. Nenhum e-mail de sucesso é solicitado. Se apenas o e-mail falhar depois do commit, reserva e histórico continuam persistidos. |
| TH-07 | Tentar uma operação rejeitada ou repetir cancelamento já realizado e verificar que não há novo evento de alteração de negócio. Logs de falha são um assunto diferente. |
| TH-08 | Um morador não consegue consultar histórico de outro apartamento; o administrador acessa somente o escopo que a spec autorizar. Dados sensíveis não aparecem no conteúdo do evento. |
| TH-09 | Disparar dez criações válidas concorrentes para o mesmo apartamento e dia: persistir exatamente uma reserva ativa e um evento de criação; as demais operações são recusadas sem evento de mutação. |
| TH-10 | Medir a latência de reserva e consulta com a escrita adicional e comparar com RNF-01. A carga e a meta específicas da consulta de histórico precisam ser estabelecidas no novo requisito, sem alegar cumprimento antecipado. |

## A3. Insumos técnicos para a spec

Os POs precisam formalizar os RF que cubram criação, edição, exclusão e consulta, com identificadores próprios e critérios verificáveis. A consulta de reservas anteriores (RF-08) e o estado cancelado (RNF-02) não cobrem, sozinhos, o histórico de alterações.

O [ADR-002](adr/ADR-002-historico-alteracoes.md) propõe os dados do evento, a centralização e a atomicidade. Os cenários TH-01 a TH-10 fornecem insumos para os critérios, mas a spec oficial ainda não foi alterada nesta contribuição. Também é necessário definir quais operações de edição o sistema oferecerá, pois os requisitos atuais não descrevem uma edição genérica de reservas ou bloqueios.

## A4. Decisão arquitetural proposta

O [ADR-002 - Registro central de alterações](adr/ADR-002-historico-alteracoes.md) contém título, contexto, decisão, status e consequências. Compara centralização e implementação espalhada, relaciona a decisão aos RNF existentes e explicita o custo da escrita adicional e da dependência transacional.

Status: **Proposto**. Não substitui a aprovação do grupo nem registra uma implementação já realizada.

## A5. Insumos para estimativa e Sprint 2

O trabalho técnico identificado inclui: preparar a base funcional; formalizar operações de edição e consulta de histórico; integrar a identidade; criar armazenamento e migração; registrar eventos nas mutações; acrescentar consulta autorizada; executar testes de atomicidade, acesso, regressão, concorrência e latência; atualizar documentação.

O [backlog atual](../specs/backlog.md) já reserva a Sprint 2 para manutenção. Não acrescentei a mudança silenciosamente à sprint nem retirei itens em nome do PO. Gabriela e Lucas Claro precisam registrar a estimativa construída com a equipe, a capacidade disponível, o que entra/sai/é adiado e quem tomou a decisão de prioridade. Rafael consolida a programação com o prazo de integração.

O enunciado exige a implementação na `main` até **03/12/2026, às 12h**. O fato de a atividade permitir justificar o adiamento de uma sprint não elimina esse marco do projeto.

Esta contribuição usou Codex para apoiar a análise documental. Não foi utilizada cota do Copilot nem executado agente implementador do backend. O orçamento de uso de IA para a implementação não foi informado; não atribuí um número de créditos fictício. Esse orçamento e a estimativa de trabalho precisam ser registrados pelos responsáveis pelo planejamento.

## Situação desta contribuição

| Item | Situação |
| --- | --- |
| A1 | Solicitação, data e classificação documentadas. |
| A2 - levantamento documental | Requisitos existentes analisados, documentos reais identificados e lacunas contadas. |
| A2 - cadeia com implementação real | Não disponível na base examinada; depende de código e testes reais. |
| A3 | Insumos técnicos fornecidos; atualização formal da spec é a próxima contribuição dos POs. |
| A4 | ADR completo como proposta técnica, sem aprovação de grupo presumida. |
| A5 | Inventário técnico fornecido; estimativa, orçamento de IA e encaixe no backlog ainda não são decisões tomadas nesta análise. |

Esta branch não deve ser apresentada como a feature concluída. O próximo fechamento deve atualizar a tabela com os caminhos e testes que efetivamente existirem e reunir as decisões dos demais integrantes.
