# Mudança surpresa - Histórico de alterações

Autor: Lucas Betim Nobre de Oliveira - Arquiteto técnico. Análise inicial: 28/11/2026. Atualização: **30/11/2026**. Elaborei e conferi esta contribuição com apoio de IA (Codex).

## A1. Solicitação de mudança

Solicitação do B02E05, apresentada em 27/11/2026: toda criação, edição ou exclusão registra quem, quando e o que mudou, e o histórico pode ser consultado.

Classificação: **aperfeiçoamento**. Acrescenta rastreabilidade às operações de negócio; não é correção de defeito nem adaptação de plataforma.

## A2. Análise de impacto com arquivos reais

A base documental é a entrega consolidada [13cfacb](https://github.com/Lucas-Betim/CondoFit/tree/13cfacb8e3a0688d3a0371ba9e912d22536ad54a). A implementação examinada é o backend [c2f794b](https://github.com/Lucas-Betim/CondoFit/tree/c2f794b6e284bd25ab7787cb32ae006dd0e5b27e), presente nesta branch. A atualização de produto está no [PR #10](https://github.com/Lucas-Betim/CondoFit/pull/10), head `1b986c3`, integrado à main. Esse PR não contém o backend nem o registro de alterações. Consulte o [parecer](revisao-pr-10.md) sobre suas inconsistências documentais.

Os links abaixo apontam arquivos existentes. Os testes citados verificam o comportamento atual que deve ser preservado e ampliado; **não demonstram que a auditoria já funciona**. Os cenários TH são novos testes planejados.

| Requisito da base | Impacto | Teste executável atual a ampliar | Código real afetado | Novo? |
| --- | --- | --- | --- | --- |
| RF-01 - Identidade | Usar identidade validada como autor e filtrar eventos pelo apartamento autorizado. | [test_integracao.py](../tests/test_integracao.py): `test_login_logout_expiracao_e_cadastro_admin`, `test_morador_nao_consulta_nem_cancela_reserva_de_outro_apartamento`; TH-05/08. | [rotas.py](../app/rotas.py), [servicos.py](../app/servicos.py): `autenticar_token`, `exigir_admin`, `exigir_apartamento`; [dados.py](../app/dados.py). | Não |
| RF-02 - Criar reserva | Inserir evento inicial junto da reserva antes do commit. | [test_integracao.py](../tests/test_integracao.py): `test_reserva_uma_hora_e_envia_confirmacao_local`; TH-01/06/09. | [dados.py](../app/dados.py): `criar_reserva`; [servicos.py](../app/servicos.py): `criar_reserva`; [tabelas.sql](../tabelas.sql). | Não |
| RF-03 - Cancelar/remarcar | Capturar antes/depois da exclusão lógica; propagar o autor à operação de dados, que hoje recebe reserva e apartamento. | [test_integracao.py](../tests/test_integracao.py): `test_cancelamento_preserva_historico_e_permite_remarcar`, `test_cancelamento_exige_confirmacao_e_nao_repete`; TH-03/06/07. | [dados.py](../app/dados.py): `cancelar_reserva`; [servicos.py](../app/servicos.py): `cancelar_reserva`. | Não |
| RF-04 - E-mail | Notificar apenas após commit conjunto; falha do evento reverte a reserva e impede notificação. | [test_servicos.py](../tests/test_servicos.py): `test_reserva_valida_notifica_depois_da_gravacao`, `test_falha_no_banco_nao_notifica`; [test_integracao.py](../tests/test_integracao.py): `test_falha_email_nao_desfaz_reserva_ou_cancelamento`; TH-06. | [servicos.py](../app/servicos.py), [dados.py](../app/dados.py), [email_adapter.py](../app/email_adapter.py). | Não |
| RF-06 - Manutenção | Auditar criação; adicionar edição definida pelo RF-09 mantendo controle de concorrência. | [test_integracao.py](../tests/test_integracao.py): `test_bloqueio_com_reserva_avisa_e_nao_cancela_nada`, `test_bloqueio_repetido_e_periodo_invalido`; TH-01/02/03/11. | [dados.py](../app/dados.py): `criar_bloqueio`, `bloquear_dia`, `listar_bloqueios`; [servicos.py](../app/servicos.py), [schemas.py](../app/schemas.py), [rotas.py](../app/rotas.py), [tabelas.sql](../tabelas.sql). | Não; edição é acréscimo do RF-09. |
| RNF-01 - p95 menor que 2 s | Medir novamente as operações com a escrita extra; consulta de eventos precisa de meta e carga próprias. | [test_integracao.py](../tests/test_integracao.py): `test_latencia_consulta_p95_local`; TH-10. | [dados.py](../app/dados.py), [tabelas.sql](../tabelas.sql): índices; [servicos.py](../app/servicos.py). | Não |
| RNF-02 - Integridade | Eventos persistentes e imutáveis pela API, mesmo após cancelamento; mesma transação de negócio. | [test_integracao.py](../tests/test_integracao.py): `test_cancelamento_preserva_historico_e_permite_remarcar`; TH-03/04/06. | [dados.py](../app/dados.py): contextos de `conectar`; [tabelas.sql](../tabelas.sql). | Não |
| RNF-ARQ-01 - Testabilidade | Substituir persistência nos testes unitários; provar rollback com PostgreSQL real. RNF-03 do PR #10 é um alinhamento deste requisito, não outro comportamento. | [test_servicos.py](../tests/test_servicos.py): fixture `sem_conexao_real`, `test_cancelamento_isolado_do_banco_e_email`; [conftest.py](../tests/conftest.py): `banco_teste`; TH-06. | [servicos.py](../app/servicos.py), [dados.py](../app/dados.py), [email_adapter.py](../app/email_adapter.py). | Não |
| RNF-ARQ-02 - Concorrência | Dez tentativas devem produzir uma reserva e um evento, mantendo índice único e trava por data. RNF-04 do PR #10 alinha-se a este requisito. | [test_integracao.py](../tests/test_integracao.py): `test_dez_tentativas_concorrentes_resultam_em_uma_reserva`, `test_postgresql_impede_segunda_reserva_mesmo_sem_passar_pelo_servico`, `test_reserva_concorrente_com_bloqueio_nao_cria_conflito`; TH-09/11. | [dados.py](../app/dados.py): `bloquear_dia`, `criar_reserva`, `criar_bloqueio`; [tabelas.sql](../tabelas.sql): `uma_reserva_ativa_por_dia`. | Não |

### Acréscimos e inventário de mutações

O **RF-09**, definido no [arquivo oficial dos POs](https://github.com/Lucas-Betim/CondoFit/blob/1b986c389fbd571a4d84aba5aec610bfd6e316e5/specs/requisitos.md), acrescenta edição de motivo e término de bloqueio. Não há função de edição, rota PATCH ou teste desse caso no backend atual. Os mesmos módulos de manutenção acima serão ampliados; TH-02/11 cobrem a lacuna. Reservas continuam sendo remarcadas por cancelar e criar, com dois eventos, sem edição direta.

As mutações reais de negócio em `app/dados.py` são `criar_apartamento`, `criar_usuario`, `criar_reserva`, `cancelar_reserva` e `criar_bloqueio`. A implementação do histórico deve cobrir também os cadastros, sem senha/hash/token nos eventos. `app/criar_admin.py` chama `criar_usuario` para o primeiro administrador: a spec deve explicitar como identificar essa operação local de bootstrap, sem inventar um usuário autenticado que ainda não existe. TH-12 deve verificar esses caminhos. Inserção/limpeza de sessões é infraestrutura de autenticação; eventos de negócio não devem copiar tokens nem auditar recursivamente a própria tabela de histórico.

### O que não muda

| Requisito/decisão | Justificativa |
| --- | --- |
| RF-05 - Agenda administrativa | Continua consulta de reservas por data, somente leitura. Não é a nova consulta de eventos. |
| RF-07 - Disponibilidade | Preserva funcionamento, manutenção e limite diário, sem lotação por horário. |
| RF-08 - Minhas reservas | Preserva isolamento por apartamento e retorno de reservas anteriores/futuras. Não substitui consultar alterações. |
| RN-ARQ-01 a RN-ARQ-06 e ADR-001 | Mantidos limite diário, uma hora, remarcação, uso compartilhado e camadas com Adapter. |

### Métrica de rastreabilidade

Para comparação com a análise de 28/11, o denominador permanece nos **12 requisitos originais**: RF-01 a RF-08, RNF-01/02 e RNF-ARQ-01/02. Nove são afetados e três mantêm comportamento. RF-09 é um acréscimo separado; RNF-03/04 dos POs alinham requisitos de arquitetura já contados.

| Medida | Em 28/11, sem backend | Em 30/11, backend c2f794b |
| --- | --- | --- |
| Requisitos originais analisados / afetados | 12 / 9 | 12 / 9 |
| Afetados sem ponto de alteração em código real | 9 de 9 | 0 de 9 |
| Afetados sem teste executável de regressão identificado | 9 de 9 | 0 de 9 |
| Afetados sem cadeia identificada requisito → teste atual → código | 9 de 9 (100%) | 0 de 9 (0%) |
| Afetados ainda sem teste específico que comprove o histórico implementado | 9 de 9 | 9 de 9 |
| Acréscimo RF-09 sem edição e teste executável | Não formalizado | 1 de 1 |

A melhora mede a localização real do impacto. Não significa cobertura completa da mudança nem aprovação de TH-01 a TH-12. O [registro de testes da base](resultados-teste.md) documenta 44 testes aprovados na execução de 28/11; a [execução do CI](https://github.com/Lucas-Betim/CondoFit/actions/runs/46158024948) corresponde ao backend c2f794b. Esta atualização só altera documentação.

### Componentes a acrescentar

| Caminho novo, ainda inexistente | Trabalho |
| --- | --- |
| `app/historico.py` | Inserir/consultar eventos pela conexão recebida da camada de dados, sem commit próprio. |
| `migrations/001_historico.sql` | Criar tabela e índices para uma base já instalada; manter também a instalação nova em `tabelas.sql`. Não executar migração de negócio em importação. |
| `tests/test_historico.py` | Contrato, campos permitidos e isolamento de serviços. |
| `tests/test_historico_integracao.py` | Atomicidade, autorização, edição, consulta e conteúdo dos eventos com PostgreSQL de teste. Reaproveitar `tests/conftest.py`. |

Os testes reais de regressão continuam em `tests/test_integracao.py`; não existe `tests/test_reservas_integracao.py`. A validação da futura migração deve cobrir banco novo e banco com reservas preexistentes, sem inventar autor ou estado anterior dos dados legados.

### Cenários técnicos para qualidade

São critérios técnicos de verificação a transformar em testes; não resultados executados.

| ID | Verificação |
| --- | --- |
| TH-01 | Criar reserva ou bloqueio: exatamente um evento, item, autor validado, instante UTC, anterior vazio e estado inicial. |
| TH-02 | Administrador altera motivo/término de bloqueio conforme RF-09: evento com antes/depois; morador e bloqueio encerrado são recusados. |
| TH-03 | Cancelar reserva: evento de exclusão lógica ativa → cancelada, item preservado, limite liberado e remarcação com outro evento de criação. |
| TH-04 | Consultar eventos autorizados: filtros corretos, ordem por instante/id, limite de resultados, lista vazia e nenhuma mutação. |
| TH-05 | Autor/instante forjados pelo cliente não são aceitos como identidade/relógio do evento; solicitação não autenticada não efetiva mutação. |
| TH-06 | Forçar falha ao inserir evento: rollback de negócio e evento, sem e-mail. Falha só do e-mail após commit preserva ambos. |
| TH-07 | Operação rejeitada ou cancelamento repetido não insere evento de mutação; logs operacionais são separados. |
| TH-08 | Impedir consulta entre apartamentos e exposição de senha/hash/token; administrador respeita escopo formalizado na spec. |
| TH-09 | Dez tentativas concorrentes: uma reserva ativa e um evento; nove conflitos sem evento. |
| TH-10 | Repetir medição p95 da base com histórico; medir consulta de eventos na carga e meta que a spec definir. |
| TH-11 | Reduzir término de manutenção libera apenas intervalos descobertos. Edição concorrente com reserva/criação de outro bloqueio não confirma conflito; preservar o lock por data. |
| TH-12 | Cadastro de apartamento/morador e bootstrap administrativo possuem eventos com autoria definida, sem segredos. Aplicar migração a base preexistente sem perda de dados ou auditoria retroativa inventada. |

## A3. Situação da spec de produto

O PR #10 formalizou o RF-09 e a ausência de edição direta de reservas. **Ainda não definiu os RF próprios de registrar e consultar eventos de alterações**, seus critérios de criação/edição/exclusão/consulta, política de acesso, tratamento de bootstrap e meta mensurável da consulta. Preservar reservas canceladas e listar reservas anteriores não cobre esse contrato.

Forneci os campos e garantias no ADR-002 e os cenários TH-01 a TH-12. Não registrei como concluídos requisitos ou decisões de produto que não constam dos arquivos publicados. A aprovação da equipe informada nesta sessão refere-se à decisão arquitetural; não cria documentos ausentes.

## A4. Decisão arquitetural

[ADR-002](adr/ADR-002-historico-alteracoes.md): **aceito em 30/11/2026**, com a aprovação da equipe informada por mim nesta data. Contém título, contexto, decisão, status e consequências, comparação central × espalhado e custo assumido: escrita adicional e indisponibilidade da mutação quando o evento não pode ser persistido. Não é uma aprovação formal retroativa de PR.

## A5. Estimativa e efeito na sprint

O [backlog publicado pelos POs](https://github.com/Lucas-Betim/CondoFit/blob/1b986c389fbd571a4d84aba5aec610bfd6e316e5/specs/backlog.md) soma **25 SP na Sprint 1 e 7 SP na Sprint 2**, para as funcionalidades existentes e a edição de manutenção. Os totais conferem, mas não há item para implementar/consultar o histórico de alterações. Portanto esses 7 SP não podem ser apresentados como estimativa da mudança surpresa.

Entreguei o inventário técnico para estimar: esquema e migração; propagação de autoria aos cadastros/cancelamento; registro transacional das mutações; edição de manutenção; consulta autorizada; TH-01 a TH-12 e regressão; documentação. O PO e a equipe devem incluir esses itens, estimativa e capacidade disponível, registrando o que entra, sai ou é adiado. Não atribuí horas, velocidade ou orçamento de IA fictícios à equipe.

Marco do enunciado: implementação na `main` até **03/12/2026 às 12h**. Em 30/11, backend e histórico ainda não estão integrados à main. O encaixe na sprint deve considerar esse estado real; o ADR não promete cumprir o prazo por si só.

## Fechamento da contribuição técnica

| Entrega | Situação |
| --- | --- |
| Solicitação e classificação (A1) | Concluídas. |
| Impacto e rastreabilidade (A2) | Atualizados com funções, esquema e testes reais; lacunas específicas do histórico explicitadas. |
| Arquitetura e ADR (A4) | Decisão aceita, contrato transacional, custos e edição de manutenção detalhados. |
| Insumos para A3/A5 | Entregues; lacunas de spec e estimativa apontadas aos POs no parecer do PR #10. |
| Implementação da feature | Pendente: esta contribuição não implementa o histórico nem declara TH aprovado. |

O registro do apoio de IA está em [registro-ia.md](registro-ia.md). A branch reúne o backend já existente e esta atualização técnica, preservando as correções do professor na entrega anterior.
