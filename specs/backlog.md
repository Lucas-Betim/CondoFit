# Backlog do produto - CondoFit

Autores: Gabriela Slonik da Silva e Lucas Claro de Melo Almeida. Consolidação editorial com apoio de IA (Codex).

Atualização: **27/11/2026**.

Os itens estão ordenados por prioridade, sem estimativa em horas nesta etapa. Todas as histórias são definidas exclusivamente em [historias.md](historias.md); esta tabela resume o planejamento, sem repetir suas especificações.

| Prioridade | ID | Tipo | Item | Contribuições de origem | Sprint |
| --- | --- | --- | --- | --- | --- |
| 1 | ITEM-ARQ-01 | Arquitetura | Estruturar o backend, o modelo de reserva e as camadas conforme ADR-001. | Lucas Betim | Sprint 1 |
| 2 | HU-01 | História | [Reservar a academia](historias.md#hu-01-reservar-a-academia). | Gabriela, Lucas Claro e Lucas Betim | Sprint 1 |
| 3 | HU-07 | História | [Consultar reservas por data](historias.md#hu-07-consultar-reservas-por-data). | Gabriela e Lucas Claro | Sprint 1 |
| 4 | HU-02 | História | [Cancelar e remarcar](historias.md#hu-02-cancelar-e-remarcar). | Gabriela, Lucas Claro e Lucas Betim | Sprint 1 |
| 5 | HU-05 | História | [Identificar meu apartamento](historias.md#hu-05-identificar-meu-apartamento). | Rafael | Sprint 1 |
| 6 | HU-03 | História | [Consultar horários disponíveis](historias.md#hu-03-consultar-horários-disponíveis). | Lavínia | Sprint 1 |
| 7 | HU-04 | História | [Consultar minhas reservas](historias.md#hu-04-consultar-minhas-reservas). | Lavínia | Sprint 1 |
| 8 | HU-06 | História | [Receber confirmação por e-mail](historias.md#hu-06-receber-confirmação-por-e-mail). | Rafael | Sprint 1 |
| 9 | HU-08 | História | [Bloquear horários para manutenção](historias.md#hu-08-bloquear-horários-para-manutenção). | Gabriela e Lucas Claro | Sprint 2 |
| 10 | ITEM-DOC-01 | Documentação | Manter requisitos, histórias, contratos de API e guia de uso alinhados à implementação. | Equipe | Sprint 1 |

## Dependências e critérios prioritários

A ordem representa prioridade de valor, não dispensa pré-requisitos técnicos: HU-05 fornece a identificação necessária para HU-01 e HU-02, e HU-06 fornece suas notificações. A implementação dessas histórias é coordenada dentro da Sprint 1.

As três histórias de maior prioridade são HU-01, HU-07 e HU-02. Seus critérios selecionados estão no [plano de testes](../docs/plano-de-teste.md), que também define TDD para HU-01. Cada história possui uma única entrada nesta tabela e uma única definição no catálogo.
