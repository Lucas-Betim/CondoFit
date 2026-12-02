# Plano de Testes — CondoFit

## 1. Objetivo

Verificar se as funcionalidades do CondoFit atendem aos requisitos funcionais e não funcionais e aos critérios de aceitação das histórias priorizadas.

## 2. Escopo

Foram contemplados os testes de:

- Reserva, cancelamento e consulta por data.
- Identificação e autorização de moradores e administradores.
- Limite de reservas por apartamento e data e operações simultâneas.
- Edição e encerramento de manutenção.
- Histórico de alterações, autoria, filtros e isolamento de dados.
- Envio de e-mail e tratamento de falhas.
- Integridade das operações e desempenho das consultas.

## 3. Estratégia de testes

Foram utilizados os seguintes níveis:

- **Unitário:** verifica regras de negócio isoladamente, com dependências externas substituídas.
- **Integração:** verifica a comunicação entre as camadas e a persistência no PostgreSQL, incluindo concorrência.
- **Sistema:** verifica os fluxos integrados da aplicação.
- **Aceitação:** verifica o atendimento aos critérios das histórias priorizadas.
- **Regressão:** verifica se novas alterações preservam funcionalidades anteriores.

## 4. TDD

O TDD foi aplicado à HU-01, referente à regra de uma reserva ativa por apartamento na mesma data, e à consulta inicial do histórico (RF-11/HU-10). Nos dois registros, o teste falhou antes da implementação e passou após sua conclusão.

## 5. Resultados gerais

Os relatórios registram:

- 44 testes aprovados na regressão da base funcional.
- 94 testes aprovados na execução posterior, incluindo histórico e manutenção.
- Nenhuma falha ou teste ignorado na execução de 94 testes documentada.
- Verificações de Ruff, compilação e medições locais de latência aprovadas.

Os resultados são provenientes de execuções locais documentadas. A confirmação do CI deve ser consultada no GitHub Actions, no commit correspondente à versão final.

## 6. Documentação e evidências

- `docs/plano-de-teste-detalhado.md` — estratégia completa, critérios e evidências.
- `docs/resultados-teste.md` — resultados dos testes da base funcional.
- `docs/resultados-historico.md` — resultados de histórico e manutenção.
- `docs/casos-de-testes-historico.md` — detalhamento dos 16 casos CT-HIS.
- `tests/` — testes automatizados.
- `.github/workflows/` — configuração do GitHub Actions.
