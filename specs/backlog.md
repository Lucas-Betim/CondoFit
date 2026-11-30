# Backlog do Produto — CondoFit

Product Owners: Gabriela Slonik da Silva (`@Gabriela-SS`), Lucas Claro de Melo Almeida (`@lucasclaro267`)  
Última atualização: 30/11/2026

> **Nota de Planejamento:** As estimativas em Story Points (escala Fibonacci: 1, 2, 3, 5, 8) e os ajustes do backlog (itens que entram, saem e são adiados) foram estruturados por **Lucas Claro de Melo Almeida** em conjunto com a equipe técnica, com confirmação final de prioridade pela PO **Gabriela Slonik da Silva**.

---

## 1. Resumo dos Ajustes no Backlog

### Itens que ENTRAM no Backlog (incorporados do histórico aprovado)
- **`HU-ARQ-05` (Identificar apartamento):** Incorporada de `specs/historiasScrumMaster.md` como pré-requisito de segurança e vínculo para reservas e cancelamentos.
- **`HU-ARQ-06` (Confirmação por e-mail):** Incorporada de `specs/historiasScrumMaster.md` para explicitar o comportamento tolerante a falhas do adapter de e-mail (`RF-04`).
- **`HU-ARQ-03` (Consultar horários disponíveis):** Incorporada de `specs/historias.md` para permitir ao morador visualizar horários livres antes de reservar (`RF-07`).
- **`HU-ARQ-04` (Consultar minhas reservas):** Incorporada de `specs/historias.md` para permitir ao morador acompanhar suas reservas ativas e canceladas (`RF-08`).
- **Operação de edição em `HU-ARQ-08`:** Incorporada a edição de motivo e encerramento antecipado de bloqueios de manutenção (`RF-09`), mantendo a decisão de não haver edição direta de reservas.

### Itens que SAEM do Backlog (mantidos fora de escopo)
- Nenhum item previamente aprovado foi descartado. Permanecem explicitamente **fora do backlog** demandas de frontend, pagamento, controle de acesso físico, integração com calendário externo e edição direta (`PUT`/`PATCH`) de reservas.

### Itens ADIADOS (Planejados para Sprint 2)
- **`HU-ARQ-08` (Cadastrar, consultar e editar/encerrar bloqueios de manutenção):** Mantido para a **Sprint 2**, pois depende do detalhamento complementar no ADR-001/arquitetura antes da implementação.
- **`HU-ARQ-04` (Consultar minhas reservas):** Alocado para a **Sprint 2**, priorizando na Sprint 1 o ciclo mínimo operacional (identificar apartamento, consultar horários disponíveis, reservar, cancelar/remarcar e consulta administrativa).

---

## 2. Backlog Priorizado e Estimado

| Prioridade | ID | Tipo | História / Item | Origem | Estimativa *(SP)* | Situação / Sprint |
| :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| **1** | `ITEM-ARQ-01` | Arquitetura | Estruturar projeto base FastAPI, modelos (`Apartamento`, `Morador`, `Reserva`) e camada de serviços/dados com índice único parcial conforme ADR-001 | Arquiteto Técnico | **5 SP** | Mantido — **Sprint 1** |
| **2** | `HU-ARQ-05` | Funcionalidade | **Identificar meu apartamento:** Validar identidade do morador e vincular operações ao seu apartamento (bloco/número) (`RF-01`) | Scrum Master (Histórico) | **3 SP** | **Entra** — **Sprint 1** |
| **3** | `HU-PO-01` | Funcionalidade | **Reservar horário na academia:** Agendar sessão de 1h com limite de 1 reserva ativa/dia por apartamento e simultaneidade entre apartamentos (`RF-02`) | Product Owner | **5 SP** | Mantido — **Sprint 1** |
| **4** | `HU-ARQ-06` | Funcionalidade | **Receber confirmação por e-mail:** Enviar e-mail na criação/cancelamento sem invalidar a transação em caso de falha do provedor (`RF-04`) | Scrum Master (Histórico) | **3 SP** | **Entra** — **Sprint 1** |
| **5** | `HU-ARQ-03` | Funcionalidade | **Consultar horários disponíveis:** Listar horários livres para agendamento em uma data válida (`RF-07`) | Qualidade / Testes (Histórico) | **2 SP** | **Entra** — **Sprint 1** |
| **6** | `HU-PO-02` | Funcionalidade | **Cancelar própria reserva e remarcar:** Cancelar logicamente reserva ativa (`cancelada`) e liberar nova marcação no mesmo dia (`RF-03`) | Product Owner | **3 SP** | Mantido — **Sprint 1** |
| **7** | `HU-ARQ-07` | Funcionalidade | **Consultar reservas por data:** Permitir à administração listar reservas do dia com apartamento, horário e status (`RF-05`) | Arquiteto Técnico | **2 SP** | Mantido — **Sprint 1** |
| **8** | `ITEM-DOC-01` | Documentação | Consolidar SPEC oficial, critérios de edição, registro de uso de IA e contratos no repositório (`specs/` e `docs/`) | PO / Equipe | **2 SP** | Mantido — **Sprint 1** |
| **9** | `HU-ARQ-04` | Funcionalidade | **Consultar minhas reservas:** Listar reservas futuras e anteriores do apartamento do morador identificado (`RF-08`) | Qualidade / Testes (Histórico) | **2 SP** | **Entra (Adiado)** — **Sprint 2** |
| **10** | `HU-ARQ-08` | Funcionalidade | **Gerenciar bloqueios de manutenção:** Cadastrar, consultar e editar/encerrar bloqueios com alerta de conflito sem cancelamento automático (`RF-06`, `RF-09`) | Arquiteto Técnico | **5 SP** | **Adiado** — **Sprint 2** |

**Total estimado Sprint 1:** 25 Story Points  
**Total estimado Sprint 2:** 7 Story Points

---

## 3. Validação e Priorização

- **Elaboração da proposta de ajuste e estimativas:** Lucas Claro de Melo Almeida (`@lucasclaro267`) — Product Owner
- **Confirmação final da prioridade:** Gabriela Slonik da Silva (`@Gabriela-SS`) — Product Owner
- **Data da revisão:** 30/11/2026
