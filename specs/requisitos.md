# Especificação de Requisitos Oficial — CondoFit

Product Owners: Gabriela Slonik da Silva (`@Gabriela-SS`), Lucas Claro de Melo Almeida (`@lucasclaro267`)  
Data de atualização: 30/11/2026  
Status: **Oficial — Aprovada pelos Product Owners**

---

## 1. Escopo do Sistema

### 1.1 O que entra no escopo
- API REST backend desenvolvida em **Python (FastAPI)** com persistência relacional (**PostgreSQL**).
- Identificação de moradores vinculada ao apartamento (incluindo bloco e número) e controle de perfil administrativo (síndico/administração).
- Criação, consulta, cancelamento (exclusão lógica) e remarcação de reservas de 1 hora na academia do condomínio.
- Consulta de horários disponíveis e histórico de reservas por apartamento.
- Envio de notificações de confirmação por e-mail na criação e no cancelamento de reservas.
- Registro, consulta e edição/encerramento de bloqueios de manutenção pela administração.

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
| Consultar horários disponíveis por data (`RF-07`) | Permitido | Permitido | Bloqueado |
| Realizar reserva de 1h para o próprio apartamento (`RF-02`) | Permitido | Não se aplica | Bloqueado |
| Consultar reservas do próprio apartamento (`RF-08`) | Permitido (somente seu apto) | Não se aplica | Bloqueado |
| Cancelar reserva ativa (`RF-03`) | Permitido (somente seu apto) | Não previsto | Bloqueado |
| Editar diretamente data/horário de uma reserva (`RF-09`) | Não existe (usar remarcação) | Não existe | Bloqueado |
| Consultar todas as reservas por data (`RF-05`) | Bloqueado | Permitido | Bloqueado |
| Cadastrar, consultar e editar bloqueio de manutenção (`RF-06` / `RF-09`) | Bloqueado | Permitido | Bloqueado |

---

## 3. Requisitos Funcionais (RF)

### RF-01: Identificação e vínculo com apartamento *(Origem: histórico HU-ARQ-05)*
O sistema deve identificar o solicitante e vincular as operações de morador exclusivamente ao seu respectivo apartamento cadastrado (considerando bloco e número), impedindo que o usuário informe livremente outro apartamento.
- **Critérios verificáveis:**
  - Bloquear qualquer tentativa de reserva, cancelamento ou consulta pessoal sem identificação válida vinculada a um apartamento ativo.
  - Garantir que todas as reservas e cancelamentos utilizem automaticamente o identificador do apartamento associado ao morador autenticado.
  - Diferenciar apartamentos de mesmo número em blocos distintos (ex.: Bloco A Apt 101 vs. Bloco B Apt 101).

### RF-02: Criar reserva de horário na academia *(Origem: histórico HU-PO-01, HU-ARQ-01, RN-ARQ-01, RN-ARQ-02, RN-ARQ-04)*
O sistema deve permitir que o morador identificado agende um horário futuro na academia para o seu apartamento, permitindo uso compartilhado (simultaneidade) entre apartamentos diferentes no mesmo horário.
- **Critérios verificáveis:**
  - Fixar a duração de cada reserva em exatamente **1 hora** (`hora_fim = hora_inicio + 1h`).
  - Permitir no máximo **1 (uma) reserva com status `ativa` por apartamento por dia**, mesmo sob requisições simultâneas/concorrentes (`RNF-ARQ-02`).
  - Permitir que apartamentos distintos reservem o mesmo horário, sem limite máximo de pessoas por período.
  - Recusar reservas para datas passadas, horários fora do funcionamento da academia ou intervalos coincidentes com bloqueios de manutenção ativos.
  - Persistir a reserva aprovada com status inicial `ativa`.

### RF-03: Cancelar reserva ativa (Exclusão Lógica) e permitir remarcação *(Origem: histórico HU-PO-02, HU-ARQ-02, RN-ARQ-03)*
O sistema deve permitir que o morador cancele uma reserva `ativa` do seu próprio apartamento antes do horário de início, liberando imediatamente o limite diário para nova marcação.
- **Critérios verificáveis:**
  - Realizar exclusão lógica alterando o status da reserva de `ativa` para `cancelada`, sem remover o registro do banco de dados (`RNF-02`).
  - Liberar imediatamente o direito do apartamento de criar uma nova reserva (remarcação) no mesmo dia após a confirmação da transação de cancelamento.
  - Impedir que um morador cancele reservas pertencentes a outro apartamento.
  - Recusar cancelamentos de reservas já canceladas, inexistentes ou cujo horário de início já tenha ocorrido.

### RF-04: Envio de confirmação por e-mail *(Origem: histórico HU-ARQ-06, RN-ARQ-05)*
O sistema deve solicitar o envio de uma notificação por e-mail ao morador imediatamente após a criação ou o cancelamento de uma reserva.
- **Critérios verificáveis:**
  - Enviar e-mail contendo apartamento (bloco/número), data, horário de início, horário de término e status (`ativa` ou `cancelada`).
  - Caso o provedor de e-mail falhe após a gravação no banco de dados, manter a reserva ou o cancelamento confirmado no banco, registrar o erro internamente sem dados sensíveis e não informar sucesso de envio ao usuário.

### RF-05: Consultar reservas por data (Visão Administrativa) *(Origem: histórico HU-ARQ-07, RN-ARQ-05)*
O sistema deve permitir que o administrador do condomínio consulte todas as reservas registradas para uma data específica (`AAAA-MM-DD`).
- **Critérios verificáveis:**
  - Retornar apenas as reservas da data informada, exibindo horário de início, horário de término, apartamento (bloco/número) e status (`ativa` ou `cancelada`).
  - Informar claramente quando não houver reservas registradas para a data consultada ou quando o formato da data for inválido.
  - Executar operação estritamente de leitura, sem criar, alterar ou cancelar registros.

### RF-06: Cadastrar e consultar bloqueios de manutenção *(Origem: histórico HU-ARQ-08)*
O sistema deve permitir que o administrador registre e consulte períodos de indisponibilidade da academia por motivo de manutenção.
- **Critérios verificáveis:**
  - Exigir data válida, hora inicial, hora final (maior que a inicial) e descrição obrigatória do motivo.
  - Impedir o cadastro de bloqueios duplicados para o mesmo intervalo já bloqueado.
  - Bloquear a criação de novas reservas que coincidam com qualquer intervalo bloqueado.
  - Emitir alerta explícito ao administrador caso já existam reservas `ativas` no intervalo bloqueado, **sem cancelá-las automaticamente**.
  - Permitir listar os bloqueios cadastrados por data/período com horário e motivo.

### RF-07: Consultar horários disponíveis por data *(Origem: histórico HU-ARQ-03, RN-ARQ-06)*
O sistema deve permitir que o morador identificado consulte os horários disponíveis para agendamento em uma data futura.
- **Critérios verificáveis:**
  - Exibir os horários permitidos de funcionamento que não estejam bloqueados por manutenção na data informada.
  - Não considerar a existência de reservas de outros apartamentos como impedimento de disponibilidade (`RN-ARQ-04` e `RN-ARQ-06`).
  - Indicar se o apartamento do solicitante já possui reserva ativa naquela data.
  - Executar operação estritamente de leitura, sem alterar dados.

### RF-08: Consultar minhas reservas *(Origem: histórico HU-ARQ-04)*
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
  - Liberar imediatamente para reserva os horários que deixarem de estar cobertos pelo bloqueio após o encerramento antecipado ou redução de horário.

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
