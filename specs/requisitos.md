# Especificação de Requisitos Oficial — CondoFit

Product Owners: Gabriela Slonik da Silva (`@Gabriela-SS`), Lucas Claro de Melo Almeida (`@lucasclaro267`)

Data de atualização: 01/12/2026
Status: **Consolidada para revisão e integração**. A base dos POs foi preservada; o complemento do histórico foi solicitado por Lucas Betim em 01/12/2026, com apoio de IA (Codex). Isso não registra aprovação formal de PR pelos demais integrantes.

---

## 1. Escopo do Sistema

### 1.1 O que entra no escopo
- API REST backend desenvolvida em **Python (FastAPI)** com persistência relacional (**PostgreSQL**).
- Identificação de moradores vinculada ao apartamento (incluindo bloco e número) e controle de perfil administrativo (síndico/administração).
- Criação, consulta, cancelamento (exclusão lógica) e remarcação de reservas de 1 hora na academia do condomínio.
- Consulta de horários disponíveis e histórico de reservas por apartamento.
- Envio de notificações de confirmação por e-mail na criação e no cancelamento de reservas.
- Registro e edição/encerramento de manutenção pela administração; consulta dos bloqueios por usuários identificados.
- Registro transacional e consulta autorizada do histórico de alterações dos registros de negócio (`RF-10` e `RF-11`).

### 1.2 O que está fora do escopo (Exclusões explícitas)
- Interface gráfica (frontend web ou aplicativo mobile).
- Processamento de pagamentos ou cobranças.
- Integração com catracas, biometria ou controle de acesso físico.
- Integração com calendários externos (Google Calendar, Outlook, etc.).
- Exclusão física (remoção definitiva) de reservas ou bloqueios no banco de dados.

---

## 2. Matriz de Permissões por Perfil

| Operação | Morador Identificado | Administrador / Síndico | Usuário Não Identificado |
| :--- | :---: | :---: | :---: |
| Consultar horários disponíveis por data (`RF-07`) | Permitido | Não previsto sem vínculo de morador | Bloqueado |
| Realizar reserva de 1h para o próprio apartamento (`RF-02`) | Permitido | Não se aplica | Bloqueado |
| Consultar reservas do próprio apartamento (`RF-08`) | Permitido (somente seu apto) | Não se aplica | Bloqueado |
| Cancelar reserva ativa (`RF-03`) | Permitido (somente seu apto) | Não previsto | Bloqueado |
| Editar diretamente data/horário de uma reserva (`RF-09`) | Não existe (usar remarcação) | Não existe | Bloqueado |
| Consultar todas as reservas por data (`RF-05`) | Bloqueado | Permitido | Bloqueado |
| Cadastrar ou editar/encerrar manutenção (`RF-06` / `RF-09`) | Bloqueado | Permitido | Bloqueado |
| Consultar bloqueios de manutenção (`RF-06`) | Permitido | Permitido | Bloqueado |
| Consultar eventos de alterações (`RF-11`) | Somente reservas do próprio apartamento | Todos os registros de negócio | Bloqueado |

---

## 3. Requisitos Funcionais (RF)

### RF-01: Identificação e vínculo com apartamento *(Origem: histórico HU-05)*
O sistema deve identificar o solicitante e vincular as operações de morador exclusivamente ao seu respectivo apartamento cadastrado (considerando bloco e número), impedindo que o usuário informe livremente outro apartamento.
- **Critérios verificáveis:**
  - Bloquear qualquer tentativa de reserva, cancelamento ou consulta pessoal sem identificação válida vinculada a um apartamento ativo.
  - Garantir que todas as reservas e cancelamentos utilizem automaticamente o identificador do apartamento associado ao morador autenticado.
  - Diferenciar apartamentos de mesmo número em blocos distintos (ex.: Bloco A Apt 101 vs. Bloco B Apt 101).

### RF-02: Criar reserva de horário na academia *(Origem: histórico HU-01, RN-ARQ-01, RN-ARQ-02, RN-ARQ-04)*
O sistema deve permitir que o morador identificado agende um horário futuro na academia para o seu apartamento, permitindo uso compartilhado (simultaneidade) entre apartamentos diferentes no mesmo horário.
- **Critérios verificáveis:**
  - Fixar a duração de cada reserva em exatamente **1 hora** (`hora_fim = hora_inicio + 1h`).
  - Permitir no máximo **1 (uma) reserva com status `ativa` por apartamento por dia**, mesmo sob requisições simultâneas/concorrentes (`RNF-ARQ-02`).
  - Permitir que apartamentos distintos reservem o mesmo horário, sem limite máximo de pessoas por período.
  - Recusar reservas para datas passadas, horários fora do funcionamento da academia ou intervalos coincidentes com bloqueios de manutenção ativos.
  - Persistir a reserva aprovada com status inicial `ativa`.

### RF-03: Cancelar reserva ativa (Exclusão Lógica) e permitir remarcação *(Origem: histórico HU-02, RN-ARQ-03)*
O sistema deve permitir que o morador cancele uma reserva `ativa` do seu próprio apartamento antes do horário de início, liberando imediatamente o limite diário para nova marcação.
- **Critérios verificáveis:**
  - Realizar exclusão lógica alterando o status da reserva de `ativa` para `cancelada`, sem remover o registro do banco de dados (`RNF-02`).
  - Liberar imediatamente o direito do apartamento de criar uma nova reserva (remarcação) no mesmo dia após a confirmação da transação de cancelamento.
  - Impedir que um morador cancele reservas pertencentes a outro apartamento.
  - Recusar cancelamentos de reservas já canceladas, inexistentes ou cujo horário de início já tenha ocorrido.

### RF-04: Envio de confirmação por e-mail *(Origem: histórico HU-06, RN-ARQ-05)*
O sistema deve solicitar o envio de uma notificação por e-mail ao morador imediatamente após a criação ou o cancelamento de uma reserva.
- **Critérios verificáveis:**
  - Enviar e-mail contendo apartamento (bloco/número), data, horário de início, horário de término e status (`ativa` ou `cancelada`).
  - Caso o provedor de e-mail falhe após a gravação no banco de dados, manter a reserva ou o cancelamento confirmado no banco, registrar o erro internamente sem dados sensíveis e não informar sucesso de envio ao usuário.

### RF-05: Consultar reservas por data (Visão Administrativa) *(Origem: histórico HU-07, RN-ARQ-05)*
O sistema deve permitir que o administrador do condomínio consulte todas as reservas registradas para uma data específica (`AAAA-MM-DD`).
- **Critérios verificáveis:**
  - Retornar apenas as reservas da data informada, exibindo horário de início, horário de término, apartamento (bloco/número) e status (`ativa` ou `cancelada`).
  - Informar claramente quando não houver reservas registradas para a data consultada ou quando o formato da data for inválido.
  - Executar operação estritamente de leitura, sem criar, alterar ou cancelar registros.

### RF-06: Cadastrar e consultar bloqueios de manutenção *(Origem: histórico HU-08)*
O sistema deve permitir que o administrador registre e consulte períodos de indisponibilidade da academia por motivo de manutenção.
- **Critérios verificáveis:**
  - Exigir data válida, hora inicial, hora final (maior que a inicial) e descrição obrigatória do motivo.
  - Impedir o cadastro de bloqueios duplicados para o mesmo intervalo já bloqueado.
  - Bloquear a criação de novas reservas que coincidam com qualquer intervalo bloqueado.
  - Emitir alerta explícito ao administrador caso já existam reservas `ativas` no intervalo bloqueado, **sem cancelá-las automaticamente**.
  - Permitir a usuários identificados listar os bloqueios cadastrados por data com horário e motivo; somente administradores podem criá-los ou alterá-los.

### RF-07: Consultar horários disponíveis por data *(Origem: histórico HU-03, RN-ARQ-06)*
O sistema deve permitir que o morador identificado consulte os horários disponíveis para agendamento em uma data futura.
- **Critérios verificáveis:**
  - Exibir os horários permitidos de funcionamento que não estejam bloqueados por manutenção na data informada.
  - Não considerar a existência de reservas de outros apartamentos como impedimento de disponibilidade (`RN-ARQ-04` e `RN-ARQ-06`).
  - Indicar se o apartamento do solicitante já possui reserva ativa naquela data.
  - Executar operação estritamente de leitura, sem alterar dados.

### RF-08: Consultar minhas reservas *(Origem: histórico HU-04)*
O sistema deve permitir que o morador identificado consulte o histórico e os agendamentos futuros do seu próprio apartamento.
- **Critérios verificáveis:**
  - Retornar exclusivamente as reservas vinculadas ao apartamento do solicitante, sem expor dados de outros apartamentos.
  - Exibir reservas futuras e anteriores com data, horário de início, horário de término e status (`ativa` ou `cancelada`).
  - Informar claramente caso o apartamento não possua reservas registradas.

### RF-09: Operação de edição no sistema *(Definição Oficial — Product Owners)*
Para manter a integridade auditável do histórico (`RNF-02`) e evitar conflitos de concorrência (`RNF-ARQ-02`), a operação de edição no CondoFit fica oficialmente estabelecida da seguinte forma:
1. **Edição de Reservas (Inexistente de forma direta):** Não haverá endpoint de edição direta (`PUT`/`PATCH`) de data ou horário de reserva. Caso o morador deseje alterar seu horário, deverá utilizar o fluxo de **remarcação**: cancelar a reserva ativa (`RF-03`) e criar uma nova reserva (`RF-02`).
2. **Edição de Bloqueios de Manutenção (Administrativa):** O administrador poderá editar um bloqueio de manutenção ativo para **atualizar o motivo** ou **alterar o horário de término / encerrar antecipadamente a manutenção**, liberando os horários subsequentes para novas reservas.
- **Critérios verificáveis (Edição de Bloqueio de Manutenção):**
  - Permitir alteração apenas por perfil Administrador/Síndico em bloqueios existentes e não encerrados.
  - Validar que o novo horário final seja posterior ao horário inicial e que o motivo não fique vazio.
  - Registrar a alteração mantendo o histórico rastreável sem exclusão física do registro.
  - Aceitar atualização do motivo, redução do horário de término ou encerramento lógico de um bloqueio; a data e o início permanecem iguais. Novo término deve ser maior que o início e não ampliar o intervalo atual. Não aceitar motivo vazio.
  - Ao encerrar, manter o registro com estado `encerrado`; consultas de disponibilidade consideram somente bloqueios ativos. Bloqueio cujo término já passou também não aceita edição.
  - Liberar os horários que deixarem de estar cobertos, preservando outros bloqueios e o limite diário de reserva do apartamento.
  - Na concorrência com reserva ou outra manutenção, confirmar apenas estados compatíveis, usando a transação por data. Registrar o evento no mesmo commit (`RF-10`).

---


### RF-10: Registrar alterações dos registros de negócio
Toda criação, edição ou exclusão lógica confirmada deve gerar um evento de histórico na mesma transação PostgreSQL da alteração.

- **Escopo:** cadastro de apartamento, cadastro de morador/administrador, criação de reserva, cancelamento de reserva, criação, edição e encerramento de bloqueio. Cancelamento e encerramento são exclusões lógicas. Reservas não têm edição direta; remarcar gera um evento de cancelamento e outro de criação.
- **Critérios verificáveis:**
  1. Criar exatamente um evento por registro de negócio efetivamente alterado, com ID próprio, entidade, ID do registro, autor, instante UTC do servidor, ação (`CRIACAO`, `EDICAO`, `EXCLUSAO_LOGICA`), origem (`api` ou `bootstrap_local`), estado anterior e posterior.
  2. Criação tem estado anterior vazio; edição contém os valores antes/depois; cancelamento preserva a transição ativa → cancelada; encerramento preserva ativo → encerrado. Requisição sem diferença efetiva não produz evento de alteração.
  3. O autor vem da sessão validada; não aceitar autor/instante arbitrários no corpo. O cadastro inicial via `app/criar_admin.py` usa o ID do administrador recém-criado e origem `bootstrap_local`, definidos pelo script, sem fingir sessão anterior. O evento identifica a conta criada e o fluxo local, sem afirmar quem era o operador físico da máquina.
  4. Se inserir o evento falhar, reverter a alteração e não enviar confirmação. Falha só do e-mail após commit mantém alteração e evento.
  5. Não criar evento para operação recusada, cancelamento repetido, consulta ou alteração sem diferença. Não gerar eventos recursivos do próprio histórico.
  6. Não copiar senha, hash, token, conteúdo de e-mail ou nome/e-mail de morador para estados anterior/posterior. Usar IDs e campos de negócio: bloco/número no apartamento; vínculo/perfil no usuário; data, intervalo, apartamento e situação na reserva; data, intervalo, motivo e situação na manutenção. O motivo deve tratar apenas da manutenção, sem dados pessoais.
  7. Não oferecer edição/exclusão de eventos pela API; evento e item permanecem consultáveis após exclusão lógica. Criação/limpeza de sessões são infraestrutura de autenticação, fora do histórico de negócio e sem cópia de tokens.
  8. A migração preserva os registros preexistentes, sem inventar evento, autor ou estado anterior para operações passadas.

### RF-11: Consultar histórico de alterações
Permitir consulta autenticada dos eventos de `RF-10`, distinguindo auditoria de alterações da consulta de reservas anteriores (`RF-08`).

- **Critérios verificáveis:**
  1. Morador consulta somente eventos de reservas do apartamento vinculado à sessão, incluindo as canceladas. A relação com o apartamento permanece disponível no evento; não confiar em filtro arbitrário como autorização.
  2. Administrador consulta eventos de todos os registros de negócio. Morador não consulta eventos de cadastros de usuários/apartamentos nem alterações administrativas de manutenção; a consulta de bloqueios do RF-06 permanece disponível.
  3. Aceitar filtros opcionais por entidade, registro, ação e intervalo temporal UTC. Recusar intervalo inicial maior que o final, ação/entidade inválida e identificação de outro apartamento sem autorização.
  4. Retornar ID do evento, entidade/registro, autor por ID, origem, instante, ação e estados permitidos. Nunca expor segredos ou dados pessoais excluídos pelo RF-10.
  5. Ordenar por instante crescente e ID como desempate; paginação com página inicial 1, limite padrão 20 e máximo 100. Paginação deve preservar o filtro de autorização em todas as páginas.
  6. Consulta autorizada sem eventos retorna lista vazia; usuário sem sessão recebe 401, acesso fora do escopo recebe 403 e filtro inválido recebe 422. A consulta não altera os dados nem cria eventos.

---

## 4. Requisitos Não Funcionais (RNF)

### RNF-01: Desempenho nas consultas e reservas
O tempo de resposta entre o envio da solicitação (criação, cancelamento ou consulta por data) e o retorno da aplicação deve ser **inferior a 2.000 ms (2 segundos) no percentil 95 (p95)**, utilizando consultas indexadas por data.

### RNF-02: Integridade histórica e exclusão lógica
Nenhuma reserva ou bloqueio de manutenção deve ser excluído fisicamente do banco de dados; cancelamentos e encerramentos devem ser registrados por alteração de status (`cancelada` / encerrado), garantindo rastreabilidade e auditoria.

### RNF-03: Testabilidade e isolamento dos serviços *(Alinhado a RNF-ARQ-01)*
As regras de negócio de reserva, cancelamento e manutenção devem ser testáveis unitariamente por meio de injeção de dependências/adaptadores, sem dependência de conexão ativa com PostgreSQL ou envio real de e-mails.

### RNF-04: Consistência sob concorrência *(Alinhado a RNF-ARQ-02)*
O limite de uma reserva `ativa` por apartamento/dia deve ser garantido mesmo diante de múltiplas requisições simultâneas, por meio de índice único parcial na camada de persistência e tratamento adequado de conflito na aplicação.


### RNF-05: Atomicidade e integridade do histórico
Em todos os testes de criação/edição/exclusão lógica abrangidos pelo RF-10, uma falha forçada ao inserir o evento deve deixar **zero alterações de negócio confirmadas, zero novos eventos e zero e-mails solicitados**. Com dez criações concorrentes válidas para o mesmo apartamento/dia, deve existir exatamente uma reserva ativa e um evento de criação; nove solicitações são recusadas sem evento de mutação. Verificar com PostgreSQL de teste, além dos testes unitários isolados.

### RNF-06: Desempenho da consulta de eventos
Em ambiente de teste com PostgreSQL e configuração registrada, carregar **10.000 eventos sintéticos**, autenticar antes da medição e executar 100 consultas HTTP sequenciais autorizadas, filtradas por entidade e intervalo temporal e com página de 20 resultados. O p95 do tempo de resposta completo deve ser **inferior a 2.000 ms**. Registrar tamanho da base, parâmetros, máquina/versões, número de requisições, método de cálculo e resultado. A carga é um cenário de aceitação, não prova de capacidade para qualquer volume. As operações de reserva e consulta existentes continuam sujeitas ao RNF-01 após a inclusão da escrita de histórico.

## 5. Rastreabilidade e estado de implementação

Use somente [historias.md](historias.md) como catálogo e [backlog.md](backlog.md) como planejamento. RNF-03 e RNF-04 alinham-se a RNF-ARQ-01/02, detalhados em [requisitos-arquitetura.md](requisitos-arquitetura.md); não são somados novamente como comportamentos independentes na métrica da base original.

RF-01 a RF-08 possuem implementação básica e testes. RF-09 (edição/encerramento), RF-10, RF-11 e RNF-05/06 foram implementados e verificados tecnicamente em 02/12, conforme [resultados-historico.md](../docs/resultados-historico.md). A execução dos [casos do histórico](../docs/casos-de-testes-historico.md) está mapeada aos testes automatizados nesse registro. A revisão humana e a integração na main continuam pendentes; resultado técnico não simula aceite dos POs.
