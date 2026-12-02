# Casos de Teste — Histórico de Alterações

Base: casos elaborados por Lavínia na branch `Responsavel_qualidade-Lavinia`, commit `86d61b2`. Em 01/12/2026, Lucas Betim consolidou os critérios e acrescentou os casos negativos/técnicos com apoio do Codex, a pedido de revisão. Em 02/12, Lucas Betim automatizou os casos e registrou a execução técnica em [resultados-historico.md](resultados-historico.md). A revisão final independente pela qualidade permanece pendente.

## 1. Objetivo

Validar o registro e a consulta do histórico de alterações dos registros de negócio do CondoFit.

## 2. Casos de teste

### CT-HIS-01 — Registrar criação de um registro

| Campo | Descrição |
|---|---|
| Objetivo | Verificar se a criação de um registro gera um evento de histórico. |
| Pré-condições | Usuário autenticado e autorizado a criar o registro. |
| Passos | 1. Criar um registro válido. 2. Consultar o histórico. 3. Localizar o evento correspondente. |
| Resultado esperado | Exatamente um evento conforme RF-10, com ação CRIACAO, autor da sessão, instante UTC do servidor, identificação do registro, estado anterior vazio e estado posterior permitido. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Aprovado na execução técnica local de 02/12; revisão final de qualidade pendente. |

### CT-HIS-02 — Registrar edição de um registro

| Campo | Descrição |
|---|---|
| Objetivo | Verificar se as alterações realizadas em um registro são rastreáveis. |
| Pré-condições | Administrador identificado e bloqueio ativo editável conforme RF-09. |
| Passos | 1. Alterar motivo ou reduzir término de um bloqueio ativo. 2. Consultar o histórico. 3. Verificar os dados da alteração. |
| Resultado esperado | O evento informa quais campos foram alterados, seus valores anteriores e posteriores, o autor e a data/hora da operação. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Aprovado na execução técnica local de 02/12; revisão final de qualidade pendente. |

### CT-HIS-03 — Registrar exclusão lógica

| Campo | Descrição |
|---|---|
| Objetivo | Verificar se a exclusão lógica de um registro é registrada no histórico. |
| Pré-condições | Morador identificado e reserva ativa do próprio apartamento, antes do início. |
| Passos | 1. Confirmar o cancelamento da reserva conforme RF-03; testar também encerramento de manutenção por administrador conforme RF-09. 2. Consultar o histórico de alterações. |
| Resultado esperado | O cancelamento conserva ativa → cancelada e o encerramento conserva ativo → encerrado, com autor e instante; nem o registro de negócio nem o evento são apagados fisicamente. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Aprovado na execução técnica local de 02/12; revisão final de qualidade pendente. |

### CT-HIS-04 — Identificar o responsável pela alteração

| Campo | Descrição |
|---|---|
| Objetivo | Garantir a identificação correta do usuário que realizou uma operação. |
| Pré-condições | Existem dois usuários autenticados diferentes. |
| Passos | 1. O usuário A realiza uma operação. 2. O usuário B realiza outra operação. 3. Consultar os eventos gerados. |
| Resultado esperado | Cada evento é atribuído ao usuário que efetivamente realizou a operação, sem troca ou atribuição incorreta de autoria. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Aprovado na execução técnica local de 02/12; revisão final de qualidade pendente. |

### CT-HIS-05 — Registrar data e hora da alteração

| Campo | Descrição |
|---|---|
| Objetivo | Verificar o registro temporal dos eventos de histórico. |
| Pré-condições | Sistema em funcionamento e usuário autenticado. |
| Passos | 1. Realizar uma operação de criação, edição ou exclusão. 2. Consultar o evento gerado. 3. Conferir a data e hora. |
| Resultado esperado | Instante UTC gerado pelo servidor entre o início e o fim da operação; autor/instante forjados enviados pelo cliente não substituem a sessão nem o relógio do servidor. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Aprovado na execução técnica local de 02/12; revisão final de qualidade pendente. |

### CT-HIS-06 — Consultar histórico de alterações

| Campo | Descrição |
|---|---|
| Objetivo | Verificar se o histórico pode ser consultado e se as informações são apresentadas corretamente. |
| Pré-condições | Existem eventos de histórico previamente registrados. |
| Passos | 1. Acessar a consulta de histórico. 2. Solicitar os eventos registrados. 3. Conferir as informações retornadas. |
| Resultado esperado | Retorna somente eventos autorizados e filtrados, com campos do RF-11, ordem crescente por instante/ID, página padrão de 20 e máximo de 100. Sem eventos retorna lista vazia; filtros inválidos retornam 422. A consulta não gera eventos. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Aprovado na execução técnica local de 02/12; revisão final de qualidade pendente. |

### CT-HIS-07 — Respeitar permissões e isolar apartamentos

| Campo | Descrição |
|---|---|
| Objetivo | Verificar o RF-11: morador consulta apenas eventos de reservas do próprio apartamento; administrador consulta o escopo administrativo. |
| Pré-condições | Eventos de reservas dos apartamentos A e B, eventos de cadastros/manutenção, dois moradores de apartamentos diferentes e um administrador. |
| Passos | 1. Consultar com cada morador, inclusive páginas seguintes. 2. Tentar filtrar o apartamento alheio e eventos administrativos. 3. Consultar como administrador. 4. Repetir sem sessão. |
| Resultado esperado | Cada morador recebe somente eventos das reservas do seu apartamento. Acesso a outro apartamento ou a eventos administrativos retorna 403; sem sessão retorna 401. Administrador consulta todos os registros de negócio. Nenhuma página expõe dados proibidos. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Aprovado na execução técnica local de 02/12; revisão final de qualidade pendente. |

### CT-HIS-08 — Registrar edição de bloqueio de manutenção

| Campo | Descrição |
|---|---|
| Objetivo | Verificar se alterações em bloqueios de manutenção geram eventos de histórico. |
| Pré-condições | Administrador identificado e bloqueio ativo editável conforme RF-09. |
| Passos | 1. Editar um bloqueio de manutenção. 2. Consultar o histórico. 3. Localizar o evento de edição. |
| Resultado esperado | A alteração gera um evento que identifica o responsável, a data/hora e os valores anteriores e posteriores modificados no bloqueio. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Aprovado na execução técnica local de 02/12; revisão final de qualidade pendente. |

### CT-HIS-09 — Reverter operação quando o histórico falha

| Campo | Descrição |
| --- | --- |
| Referências | RF-10.4 e RNF-05; TH-06 |
| Pré-condições | Banco de teste e operação válida parametrizada para cadastro, reserva, cancelamento, criação/edição/encerramento de manutenção. |
| Passos | Forçar erro no INSERT do evento dentro da transação; executar a operação; consultar negócio/eventos e chamadas de e-mail. |
| Resultado esperado | Nenhuma mutação ou evento fica confirmado; nenhum e-mail é solicitado. A resposta não informa sucesso. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Aprovado na execução técnica local de 02/12; revisão final de qualidade pendente. |

### CT-HIS-10 — Recusar operações sem gerar eventos

| Campo | Descrição |
| --- | --- |
| Referências | RF-10.5; TH-07 |
| Pré-condições | Reserva cancelada, reserva de outro apartamento, bloqueio encerrado e uma contagem inicial de eventos. |
| Passos | Repetir cancelamento, tentar operação não autorizada, motivo vazio/intervalo inválido e edição sem diferença efetiva. |
| Resultado esperado | Recusas não alteram o negócio nem geram eventos; edição sem diferença também não cria evento. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Aprovado na execução técnica local de 02/12; revisão final de qualidade pendente. |

### CT-HIS-11 — Garantir evento único sob concorrência

| Campo | Descrição |
| --- | --- |
| Referências | RF-02, RF-10, RNF-05 e RNF-ARQ-02; TH-09 |
| Pré-condições | Apartamento sem reserva na data e PostgreSQL de teste. |
| Passos | Enviar dez criações válidas simultâneas usando conexões independentes; contar reservas, eventos e resultados. |
| Resultado esperado | Uma reserva ativa, um evento de criação e nove conflitos; nenhuma auditoria de mutação para as nove recusas. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Aprovado na execução técnica local de 02/12; revisão final de qualidade pendente. |

### CT-HIS-12 — Preservar transação após falha só do e-mail

| Campo | Descrição |
| --- | --- |
| Referências | RF-04 e RF-10.4; TH-06 |
| Pré-condições | Envio de e-mail substituído por falha controlada. |
| Passos | Criar/cancelar reserva; permitir commit do negócio e evento; forçar falha posterior no Adapter. |
| Resultado esperado | Negócio e evento continuam persistidos; resposta informa falha de notificação, sem afirmar entrega e sem duplicar reserva/evento. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Aprovado na execução técnica local de 02/12; revisão final de qualidade pendente. |

### CT-HIS-13 — Liberar intervalos e preservar concorrência na edição

| Campo | Descrição |
| --- | --- |
| Referências | RF-09 e RF-10; TH-02/11 |
| Pré-condições | Administrador, manutenção ativa, outro bloqueio e moradores válidos. |
| Passos | Reduzir término/encerrar; consultar disponibilidade e tentar reservar dentro e fora do intervalo remanescente. Concorrer edição com reserva/manutenção. Tentar ampliar período e editar bloqueio encerrado. |
| Resultado esperado | Libera somente horários descobertos; preserva outros bloqueios e limite diário. Estados incompatíveis não são confirmados; cada mutação efetiva produz um evento. Operações inválidas são recusadas. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Aprovado na execução técnica local de 02/12; revisão final de qualidade pendente. |

### CT-HIS-14 — Auditar cadastros e bootstrap sem segredos

| Campo | Descrição |
| --- | --- |
| Referências | RF-10.3/6; TH-05/08/12 |
| Pré-condições | Administrador identificado; cenário separado para iniciar base vazia via criar_admin. |
| Passos | Cadastrar apartamento/morador e primeiro administrador no fluxo local; consultar eventos e suas representações. |
| Resultado esperado | Eventos de cadastro usam autor validado; bootstrap usa ID da conta criada e origem bootstrap_local. Não há senha/hash/token, nome/e-mail do morador ou conteúdo de e-mail nos estados. Morador não acessa esses eventos. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Aprovado na execução técnica local de 02/12; revisão final de qualidade pendente. |

### CT-HIS-15 — Migrar banco existente e proteger eventos

| Campo | Descrição |
| --- | --- |
| Referências | RF-10.7/8, RNF-02 e RNF-05; TH-12 |
| Pré-condições | Banco de teste com reservas ativas/canceladas e cadastros anteriores, sem a nova tabela. |
| Passos | Aplicar migração e comparar registros; realizar nova operação; tentar editar/apagar evento pela API. Repetir instalação em banco novo. |
| Resultado esperado | Preserva dados antigos, sem autoria/estados retroativos inventados. Operação nova é auditada; não existe endpoint para editar/apagar eventos. Banco novo também funciona. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Aprovado na execução técnica local de 02/12; revisão final de qualidade pendente. |

### CT-HIS-16 — Medir desempenho da consulta e regressão

| Campo | Descrição |
| --- | --- |
| Referências | RNF-01 e RNF-06; TH-10 |
| Pré-condições | 10.000 eventos sintéticos, PostgreSQL de teste, usuário autenticado e configuração registrada. |
| Passos | Executar 100 consultas sequenciais de 20 eventos com filtros por entidade e intervalo; medir p95 HTTP. Repetir medições de reserva/consulta da base com histórico. |
| Resultado esperado | p95 menor que 2.000 ms no cenário especificado; registrar ambiente, carga, parâmetros, método e valores reais, inclusive falhas. Não afirmar aprovação sem execução. |
| Tipo de teste | Desempenho |
| Automatizável | Sim |
| Status | Aprovado na execução técnica local de 02/12; revisão final de qualidade pendente. |


## Rastreabilidade dos casos originais

| Caso | Requisito | Cenário técnico |
| --- | --- | --- |
| CT-HIS-01 | RF-10.1/2 | TH-01 |
| CT-HIS-02 | RF-09, RF-10.2 | TH-02 |
| CT-HIS-03 | RF-03, RF-09, RF-10.2 | TH-03 |
| CT-HIS-04 | RF-10.3 | TH-05 |
| CT-HIS-05 | RF-10.1/3 | TH-05 |
| CT-HIS-06 | RF-11, RNF-06 | TH-04 |
| CT-HIS-07 | RF-11.1/2/4/5/6 | TH-08 |
| CT-HIS-08 | RF-09, RF-10 | TH-02/11 |

Especificação: [requisitos](../specs/requisitos.md). Decisão: [ADR-002](adr/ADR-002-historico-alteracoes.md). Impacto: [TH-01 a TH-12](mudanca-historico.md). A automação e a execução técnica foram realizadas em 02/12 e estão mapeadas em [resultados-historico.md](resultados-historico.md); manter os resultados reais também em [resultados-teste.md](resultados-teste.md).
