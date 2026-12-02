# Histórias de usuário - CondoFit

Atualização: **01/12/2026**.

Consolidamos as histórias em um único documento, eliminando a sobreposição entre reserva e cancelamento e preservando as contribuições dos integrantes. Os identificadores HU-01 a HU-10 são usados no [backlog](backlog.md) e no [plano de testes](../docs/plano-de-teste.md). A revisão editorial contou com apoio de IA (Codex).

## Autoria e rastreabilidade

| História | Contribuições de autoria | Requisitos relacionados |
| --- | --- | --- |
| HU-01 - Reservar a academia | Gabriela Slonik da Silva, Lucas Claro de Melo Almeida e Lucas Betim Nobre de Oliveira | RF-01, RF-02, RF-04, RNF-ARQ-02 |
| HU-02 - Cancelar e remarcar | Gabriela Slonik da Silva, Lucas Claro de Melo Almeida e Lucas Betim Nobre de Oliveira | RF-01, RF-03, RF-04, RNF-02, RNF-ARQ-01 |
| HU-03 - Consultar horários disponíveis | Lavínia Borges da Silva | RF-01, RF-07 |
| HU-04 - Consultar minhas reservas | Lavínia Borges da Silva | RF-01, RF-08, RNF-02 |
| HU-05 - Identificar meu apartamento | Rafael Schultz Drzevieski | RF-01 |
| HU-06 - Receber confirmação por e-mail | Rafael Schultz Drzevieski | RF-04, RNF-ARQ-01 |
| HU-07 - Consultar reservas por data | Gabriela Slonik da Silva e Lucas Claro de Melo Almeida | RF-05, RNF-01 |
| HU-08 - Bloquear horários para manutenção | Gabriela Slonik da Silva e Lucas Claro de Melo Almeida | RF-06, RF-09, RF-10, RNF-02 |

Os RF e RNF estão na [especificação de requisitos](requisitos.md). Os RNF-ARQ estão nos [requisitos de arquitetura](requisitos-arquitetura.md). As regras RN-ARQ e as responsabilidades das camadas estão no [documento de arquitetura](../docs/arquitetura.md) e no [ADR-001](../docs/adr/ADR-001-arquitetura.md).

As HU-09/HU-10 foram acrescentadas em 01/12 por Lucas Betim, com apoio do Codex e a partir da mudança solicitada pelo professor. Isso não atribui sua autoria original a colegas nem altera as contribuições preservadas acima.

| Acréscimo | Requisitos relacionados |
| --- | --- |
| HU-09 - Registrar alterações | RF-10, RNF-05 |
| HU-10 - Consultar alterações | RF-11, RNF-06 |

## HU-01: Reservar a academia

Como morador, quero reservar uma hora na academia para organizar meu treino e receber a confirmação do agendamento.

**Fluxo principal:** o morador identificado escolhe uma data e um horário permitido; o sistema utiliza seu vínculo com o apartamento, valida a duração e o limite diário, confirma a reserva no banco e a disponibiliza na consulta por data. Em seguida, solicita a confirmação por e-mail conforme HU-06.

**Fluxos alternativos:** se o apartamento já possuir reserva ativa no dia, os dados forem inválidos, o horário estiver no passado, fora do funcionamento ou bloqueado para manutenção, recusar a operação. Solicitações simultâneas não podem criar duas reservas ativas para o mesmo apartamento e dia. Falha no e-mail não desfaz a reserva confirmada nem produz falsa confirmação de envio.

**Critérios de aceitação:**

1. Criar uma reserva ativa de exatamente uma hora, vinculada ao apartamento do morador identificado, em data e horário permitidos.
2. Impedir outra reserva ativa do mesmo apartamento na mesma data, mesmo que seja solicitada por outro morador desse apartamento.
3. Permitir que apartamentos diferentes reservem o mesmo horário, sem limite de pessoas por período.
4. Recusar reservas em horário passado, fora do funcionamento ou coincidente com bloqueio de manutenção.
5. Com dez tentativas simultâneas válidas para o mesmo apartamento e data, persistir exatamente uma reserva, conforme RNF-ARQ-02.
6. Retornar o identificador da reserva e solicitar o e-mail somente após a confirmação no banco; a reserva permanece válida se o envio falhar.

**Referências:** RF-01, RF-02, RF-04; RN-ARQ-01, RN-ARQ-02, RN-ARQ-04, RN-ARQ-05 e RN-ARQ-06; RNF-ARQ-02.

## HU-02: Cancelar e remarcar

Como morador, quero cancelar uma reserva ativa do meu apartamento para poder agendar novamente no mesmo dia quando meus planos mudarem.

**Fluxo principal:** o morador identificado localiza uma reserva do seu apartamento, solicita e confirma o cancelamento antes do início da reserva. O sistema verifica a autorização, altera o estado para cancelada, mantém o histórico e libera o limite diário após confirmar a transação. Em seguida, solicita a notificação de cancelamento conforme HU-06.

**Fluxos alternativos:** recusar cancelamento de reserva de outro apartamento, já cancelada ou cujo horário já passou; reserva inexistente produz resposta de não encontrada. Repetir a solicitação de uma reserva cancelada não altera o histórico nem cria outra reserva. Falha na notificação não desfaz o cancelamento confirmado.

**Critérios de aceitação:**

1. Cancelar somente uma reserva ativa autorizada, antes do seu horário de início e mediante confirmação do morador.
2. Após a confirmação da transação, permitir uma nova reserva válida para o mesmo apartamento e dia, mantendo a anterior como cancelada e apenas uma reserva ativa.
3. Preservar o registro cancelado no histórico, sem exclusão física.
4. Recusar tentativas sobre outro apartamento ou reserva já cancelada ou passada, sem alterar os dados.
5. Solicitar o e-mail de cancelamento após a confirmação no banco e registrar eventual falha sem comunicar sucesso de envio.
6. Executar os testes unitários do serviço sem PostgreSQL e e-mail reais, conforme RNF-ARQ-01; verificar a liberação do limite também em integração com PostgreSQL.

**Referências:** RF-01, RF-03, RF-04; RN-ARQ-01, RN-ARQ-03 e RN-ARQ-05; RNF-02 e RNF-ARQ-01.

## HU-03: Consultar horários disponíveis

Como morador, quero visualizar os horários disponíveis da academia em determinada data para escolher quando treinar.

**Fluxo principal:** o morador identificado informa a data; o sistema consulta o funcionamento, os bloqueios e a situação de reservas do apartamento e apresenta os horários em que ele pode agendar, sem exigir uma reserva durante a consulta.

**Fluxos alternativos:** recusar data inválida ou usuário não identificado; informar quando não houver opções disponíveis. Reservas de outros apartamentos não tornam o horário indisponível.

**Critérios de aceitação:**

1. Permitir a consulta somente a moradores identificados e com vínculo válido.
2. Para data válida, retornar somente horários permitidos para o apartamento, considerando o limite diário e os bloqueios de manutenção.
3. Não tratar reservas de outros apartamentos como bloqueio nem aplicar limite de pessoas.
4. Informar quando não houver opções disponíveis, sem criar, alterar ou cancelar reservas.

**Referências:** RF-01, RF-07; RN-ARQ-01, RN-ARQ-04 e RN-ARQ-06.

## HU-04: Consultar minhas reservas

Como morador, quero visualizar as reservas futuras e anteriores do meu apartamento para acompanhar meus agendamentos e consultar seu histórico.

**Fluxo principal:** o morador identificado solicita a consulta; o sistema busca apenas as reservas vinculadas ao seu apartamento e apresenta datas, horários e situações, incluindo as reservas anteriores e canceladas.

**Fluxos alternativos:** se não houver reservas, informar que não existem agendamentos registrados; se o usuário não estiver identificado ou não possuir vínculo válido, recusar a consulta.

**Critérios de aceitação:**

1. Permitir a consulta somente a moradores identificados e com vínculo válido.
2. Retornar somente reservas do apartamento vinculado ao morador, sem expor reservas de outros apartamentos.
3. Identificar corretamente datas, horários e estados ativa ou cancelada nas reservas futuras e anteriores.
4. Informar a ausência de registros quando aplicável; a consulta não altera as reservas.

**Referências:** RF-01, RF-08; RN-ARQ-03 e RN-ARQ-05; RNF-02.

## HU-05: Identificar meu apartamento

Como morador, quero acessar o sistema com minha identificação vinculada ao apartamento para realizar agendamentos autorizados.

**Fluxo principal:** o morador informa sua identificação; o sistema a valida, recupera o apartamento vinculado e utiliza esse vínculo nas operações de reserva, cancelamento e consulta do histórico.

**Fluxos alternativos:** recusar acesso às operações quando a identificação for inválida ou não houver vínculo válido com um apartamento. Não aceitar um apartamento arbitrário informado na requisição como prova de autorização.

**Critérios de aceitação:**

1. Com identificação válida e vinculada a um apartamento ativo, permitir as operações autorizadas para esse apartamento.
2. Com identificação inválida ou sem vínculo, impedir agendamentos e cancelamentos.
3. Usar o apartamento da identificação validada, sem permitir que o morador escolha livremente outro apartamento para agir em nome dele.

**Referências:** RF-01 e regra de autorização do documento de arquitetura.

## HU-06: Receber confirmação por e-mail

Como morador, quero receber uma confirmação por e-mail após realizar ou cancelar uma reserva para ter um registro da operação.

**Fluxo principal:** após a confirmação da criação ou do cancelamento no banco, o sistema solicita ao Adapter de e-mail uma notificação para o endereço associado ao morador, contendo apartamento, data, início, término e situação da reserva.

**Fluxos alternativos:** se o envio falhar, manter a operação confirmada, registrar a falha e não informar sucesso de envio. O envio não cria ou cancela uma segunda reserva.

**Critérios de aceitação:**

1. Solicitar a confirmação de criação somente após persistir a reserva.
2. Solicitar a confirmação de cancelamento somente após confirmar a alteração no banco.
3. Incluir os dados do agendamento e encaminhar a notificação ao morador associado à operação.
4. Se o envio falhar, manter os dados confirmados e registrar a falha sem afirmar que a notificação foi enviada.
5. Permitir substituir o Adapter nos testes, sem envio externo real, conforme RNF-ARQ-01.

**Referências:** RF-04; RN-ARQ-05; RNF-ARQ-01; política de confirmação do ADR-001.

## HU-07: Consultar reservas por data

Como administrador do condomínio, quero consultar as reservas da academia por data para acompanhar a utilização do espaço.

**Fluxo principal:** o administrador identificado informa uma data; o sistema retorna as reservas daquele dia, com apartamentos, horários e situações.

**Fluxos alternativos:** informar quando não houver registros; recusar data inválida. Reservas canceladas devem continuar identificáveis como canceladas, sem aparecer como ativas.

**Critérios de aceitação:**

1. Para data válida, retornar somente as reservas correspondentes àquele dia.
2. Apresentar início, término, apartamento e situação ativa ou cancelada de cada reserva.
3. Informar quando não houver agendamentos para a data, sem criar, alterar ou cancelar dados.
4. Atender ao critério de latência inferior a 2.000 ms no percentil 95, conforme RNF-01 e o plano de testes.

**Referências:** RF-05; RN-ARQ-05; RNF-01.

## HU-08: Bloquear horários para manutenção

Como administrador do condomínio, quero bloquear horários ou datas da academia para manutenção para impedir agendamentos durante períodos em que o espaço não estiver disponível.

**Fluxo principal:** o administrador identificado informa data, início, término e motivo. O sistema registra o bloqueio e considera o período indisponível para novas reservas.

**Fluxos alternativos:** recusar dados inválidos; informar quando já houver bloqueio no período para evitar duplicação. Se existirem reservas ativas, informar o conflito sem cancelá-las automaticamente.

**Critérios de aceitação:**

1. Registrar o bloqueio com data, início, término e motivo, com término posterior ao início.
2. Impedir novas reservas coincidentes com o período bloqueado.
3. Informar reservas ativas existentes no período sem cancelá-las automaticamente.
4. Permitir consultar os bloqueios e seus dados, mantendo o histórico sem exclusão física.

5. Permitir ao administrador editar o motivo, reduzir o término ou encerrar logicamente bloqueio ainda ativo, conforme RF-09, preservando os dados e gerando o evento do RF-10.
6. Recusar edição por morador, bloqueio inexistente ou encerrado, motivo vazio, intervalo inválido ou ampliação do período; liberar somente os horários descobertos e preservar a consistência em concorrência.

**Referências:** RF-06, RF-09, RF-10 e RNF-02. Criação/consulta, edição/encerramento e auditoria estão implementados e verificados localmente em 02/12; revisão humana e integração permanecem pendentes, conforme backlog.


## HU-09: Registrar alterações

Como administrador, quero que as criações, edições e exclusões lógicas dos registros de negócio guardem quem, quando e o que mudou para rastrear as operações do sistema.

**Fluxo principal:** a operação validada altera o registro e insere o evento na mesma transação; somente após o commit há confirmação e eventual e-mail.

**Fluxos alternativos:** falha no evento reverte a operação; recusas, repetição sem alteração e consultas não geram evento. Segredos não entram no histórico. O bootstrap local segue a autoria explícita do RF-10.

**Critérios de aceitação:** cumprir RF-10.1 a RF-10.8 e RNF-05; criação tem anterior vazio, edição conserva antes/depois e exclusão lógica conserva transição e registro. Provar atomicidade e evento único também em concorrência.

**Referências:** RF-10, RNF-05 e ADR-002. Implementada e verificada localmente em 02/12; revisão humana e integração pendentes. Resultados em [resultados-historico.md](../docs/resultados-historico.md).

## HU-10: Consultar alterações

Como usuário identificado, quero consultar as alterações dos registros que posso acessar para acompanhar seu histórico sem ver dados de outros apartamentos.

**Fluxo principal:** informar filtros e página; o sistema aplica autorização, consulta eventos e apresenta autor, instante, ação e estados permitidos em ordem estável.

**Fluxos alternativos:** recusar sessão ausente, acesso fora do escopo e filtros inválidos; retornar lista vazia quando não houver eventos; nenhuma consulta gera evento.

**Critérios de aceitação:** cumprir RF-11.1 a RF-11.6 e RNF-06, com isolamento por apartamento em todas as páginas, acesso administrativo e exclusão dos campos sensíveis.

**Referências:** RF-11, RNF-06 e ADR-002. Implementada e verificada localmente em 02/12; revisão humana e integração pendentes. Resultados em [resultados-historico.md](../docs/resultados-historico.md).
