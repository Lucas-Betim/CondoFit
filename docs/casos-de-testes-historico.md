# Casos de Teste — Histórico de Alterações

## 1. Objetivo

Validar o registro e a consulta do histórico de alterações dos registros de negócio do CondoFit.

## 2. Casos de teste

### CT-HIS-01 — Registrar criação de um registro

| Campo | Descrição |
|---|---|
| Objetivo | Verificar se a criação de um registro gera um evento de histórico. |
| Pré-condições | Usuário autenticado e autorizado a criar o registro. |
| Passos | 1. Criar um registro válido. 2. Consultar o histórico. 3. Localizar o evento correspondente. |
| Resultado esperado | O evento registra a operação de criação, o usuário responsável, a data/hora e a identificação do registro criado. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Não executado |

### CT-HIS-02 — Registrar edição de um registro

| Campo | Descrição |
|---|---|
| Objetivo | Verificar se as alterações realizadas em um registro são rastreáveis. |
| Pré-condições | Existe um registro que pode ser editado. |
| Passos | 1. Editar um ou mais campos do registro. 2. Consultar o histórico. 3. Verificar os dados da alteração. |
| Resultado esperado | O evento informa quais campos foram alterados, seus valores anteriores e posteriores, o autor e a data/hora da operação. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Não executado |

### CT-HIS-03 — Registrar exclusão lógica

| Campo | Descrição |
|---|---|
| Objetivo | Verificar se a exclusão lógica de um registro é registrada no histórico. |
| Pré-condições | Existe um registro que pode ser excluído. |
| Passos | 1. Realizar a exclusão lógica do registro. 2. Consultar o histórico de alterações. |
| Resultado esperado | A operação de exclusão é registrada, identificando o autor e a data/hora, sem apagar fisicamente o registro de auditoria. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Não executado |

### CT-HIS-04 — Identificar o responsável pela alteração

| Campo | Descrição |
|---|---|
| Objetivo | Garantir a identificação correta do usuário que realizou uma operação. |
| Pré-condições | Existem dois usuários autenticados diferentes. |
| Passos | 1. O usuário A realiza uma operação. 2. O usuário B realiza outra operação. 3. Consultar os eventos gerados. |
| Resultado esperado | Cada evento é atribuído ao usuário que efetivamente realizou a operação, sem troca ou atribuição incorreta de autoria. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Não executado |

### CT-HIS-05 — Registrar data e hora da alteração

| Campo | Descrição |
|---|---|
| Objetivo | Verificar o registro temporal dos eventos de histórico. |
| Pré-condições | Sistema em funcionamento e usuário autenticado. |
| Passos | 1. Realizar uma operação de criação, edição ou exclusão. 2. Consultar o evento gerado. 3. Conferir a data e hora. |
| Resultado esperado | O evento contém data e hora válidas, correspondentes ao momento da operação, considerando o padrão de horário adotado pelo sistema. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Não executado |

### CT-HIS-06 — Consultar histórico de alterações

| Campo | Descrição |
|---|---|
| Objetivo | Verificar se o histórico pode ser consultado e se as informações são apresentadas corretamente. |
| Pré-condições | Existem eventos de histórico previamente registrados. |
| Passos | 1. Acessar a consulta de histórico. 2. Solicitar os eventos registrados. 3. Conferir as informações retornadas. |
| Resultado esperado | A consulta retorna os eventos disponíveis com operação, registro afetado, autor, data/hora e detalhes das alterações, quando aplicável. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Não executado |

### CT-HIS-07 — Permitir consulta de histórico por todos os usuários

| Campo | Descrição |
|---|---|
| Objetivo | Verificar se todos os usuários autenticados podem consultar o histórico. |
| Pré-condições | Existem eventos registrados e pelo menos dois usuários autenticados. |
| Passos | 1. Acessar a consulta com o usuário A. 2. Acessar a consulta com o usuário B. 3. Comparar o acesso e os dados retornados. |
| Resultado esperado | Ambos conseguem consultar o histórico, sem bloqueio indevido baseado no tipo de usuário. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Não executado |

### CT-HIS-08 — Registrar edição de bloqueio de manutenção

| Campo | Descrição |
|---|---|
| Objetivo | Verificar se alterações em bloqueios de manutenção geram eventos de histórico. |
| Pré-condições | Existe um bloqueio de manutenção que pode ser editado, conforme RF-09. |
| Passos | 1. Editar um bloqueio de manutenção. 2. Consultar o histórico. 3. Localizar o evento de edição. |
| Resultado esperado | A alteração gera um evento que identifica o responsável, a data/hora e os valores anteriores e posteriores modificados no bloqueio. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Não executado |
