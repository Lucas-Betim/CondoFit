# Mini-Spec: Agendamento de Academia e Gestão de Indisponibilidade

**Pedido original (vago):** *"Precisamos de um jeito simples para os moradores reservarem a academia do prédio sem dar confusão de horário, e que o síndico consiga fechar o espaço quando tiver manutenção."*

---

## 1. Objetivo

Implementar o fluxo central de agendamento de horários da academia do condomínio (com identificação por apartamento e confirmação por e-mail) e o controle administrativo de bloqueios por manutenção, garantindo o cumprimento das regras de uso por apartamento/dia e mantendo histórico auditável das operações.

## 2. Público-Alvo

- **Moradores do condomínio:** identificados pelo número e bloco do apartamento, utilizam o sistema para consultar disponibilidade, agendar sessões de 1 hora, consultar suas reservas, remarcar após cancelamento e receber confirmações por e-mail.
- **Administrador do condomínio / Síndico:** utiliza o sistema para acompanhar as reservas diárias e registrar, consultar ou editar/encerrar bloqueios preventivos ou corretivos de manutenção.

## 3. Critérios Verificáveis de Sucesso

1. **Criação e regra de agendamento (1h / 1 por dia / simultaneidade):** O sistema permite que apartamentos diferentes reservem o mesmo horário, sem limite de pessoas por período, mas bloqueia 100% das tentativas de um mesmo apartamento possuir mais de 1 reserva `ativa` no mesmo dia, garantindo duração fixa de 1 hora por reserva.
2. **Exclusão lógica e remarcação (sem edição direta de reserva):** Uma reserva criada nasce como `ativa`; ao ser cancelada, muda para `cancelada`, permanece no histórico sem exclusão física e libera imediatamente o direito para que aquele apartamento faça uma nova reserva no mesmo dia. Não há edição direta de reserva.
3. **Vínculo e confirmação:** Toda reserva exige vínculo válido com um apartamento (bloco e número) e dispara e-mail de confirmação na criação e no cancelamento (falhas no envio não invalidam a operação persistida).
4. **Gestão e edição de manutenção:** O administrador consegue cadastrar um bloqueio (data, início, fim, motivo), recebe alerta explícito caso já existam reservas ativas naquele intervalo sem cancelá-las automaticamente, e pode editar o motivo ou encerrar antecipadamente o bloqueio ativo.
5. **Consultas (Administrativa e Morador):** Ao informar uma data válida (`AAAA-MM-DD`), o administrador visualiza todas as reservas daquele dia com apartamento, horário e status; o morador identificado consulta os horários disponíveis e o histórico de reservas apenas do seu próprio apartamento.

6. **Auditoria das alterações:** toda criação, edição ou exclusão lógica efetiva de negócio gera evento com autor, instante e estados permitidos na mesma transação (RF-10); a consulta de eventos respeita o apartamento e o perfil, com filtros/paginação (RF-11).

## 4. Requisito Não Funcional (RNF) Mensurável

- **Latência de validação e consulta (alinhado ao RNF-01):** O tempo de resposta entre o envio da solicitação (criação de reserva, validação de regras ou consulta por data) e o retorno da aplicação deve ser inferior a 2.000 ms (2 segundos) no percentil 95 (p95), utilizando consultas indexadas por data.

## 5. Contexto Arquitetural

- **Camada de Serviços e Dados (ADR-001):** As regras de reserva (duração de 1 hora, limite de 1 reserva ativa por apartamento/dia, cancelamento e simultaneidade sem limite de pessoas por período) são aplicadas na camada de serviços e protegidas pela camada de dados, conforme ADR-001. As regras específicas de bloqueio e edição/encerramento de manutenção são definidas nos `RF-06` e `RF-09` e detalhadas no ADR-002/arquitetura; sua implementação permanece pendente.
- **Integridade de Histórico:** Reservas e bloqueios de manutenção não devem ser excluídos fisicamente, preservando os registros para rastreabilidade. Reservas canceladas são identificadas pelo status `cancelada`.
- **Modelo Conceitual:** Uma `Reserva` vincula `apartamento` (bloco e número), `morador`, `data`, `hora_inicio`, `hora_fim` (sempre +1h), `email_contato` e `status`. Um `BloqueioManutencao` vincula `data`, `hora_inicio`, `hora_fim`, `motivo` e `status`.

## 6. Armadilha (Risco Técnico / Regra de Negócio)

- **Armadilha de Bloqueio Exclusivo vs. Simultaneidade e Remarcação:**
  1. *Bloqueio exclusivo indevido:* Tratar a academia como sala privativa (impedindo que o Apt 101 e o Apt 102 reservem às `08:00`) viola a regra aprovada de uso compartilhado. O sistema deve validar a duplicidade do mesmo apartamento no dia e os períodos de manutenção, sem impor exclusividade por horário ou limite de pessoas.
  2. *Bloqueio de remarcação após cancelamento:* Se a validação contar reservas com status `cancelada` no limite diário, o morador que cancelar um horário não conseguirá remarcar no mesmo dia. A regra deve filtrar estritamente `status == 'ativa'`.
  3. *Cancelamento automático silencioso na manutenção:* Ao criar um bloqueio em cima de reservas ativas, o sistema não deve cancelá-las automaticamente sem aviso, mas alertar o administrador.

O histórico de alterações é distinto do histórico de reservas. Seus critérios transacionais e de desempenho estão nos RNF-05/06 da [spec](requisitos.md); os cenários estão nos [casos de teste](../docs/casos-de-testes-historico.md). A extensão foi implementada e verificada tecnicamente em 02/12; os [resultados](../docs/resultados-historico.md) não substituem a revisão humana e a integração na main.
