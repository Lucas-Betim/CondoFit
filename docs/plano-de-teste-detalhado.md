# Plano de Testes

## 1. Objetivo

Definir como serão verificados os requisitos funcionais e não funcionais do CondoFit, garantindo que as funcionalidades atendam aos critérios de aceitação das histórias priorizadas no backlog.

## 2. O que foi testado

Foram verificadas as funcionalidades de reserva, cancelamento e consulta de reservas por data, incluindo identificação do morador, limite de reservas por apartamento, duração das sessões, persistência dos dados e operações simultâneas.

Também foram verificados o gerenciamento de manutenção e o histórico de alterações, incluindo autoria dos eventos, consulta, filtros, isolamento entre apartamentos, integridade das operações e tratamento de falhas.

Os requisitos não funcionais de arquitetura e latência foram avaliados por testes unitários, de integração e medições locais, conforme os resultados registrados em `docs/resultados-teste.md` e `docs/resultados-historico.md`.

## 3. Níveis de teste

- **Teste unitário:** verifica regras e funções isoladamente, utilizando substitutos para o banco de dados e o serviço de e-mail.
- **Teste de integração:** verifica a comunicação entre as camadas e a persistência no PostgreSQL, incluindo operações simultâneas.
- **Teste de sistema:** verifica o funcionamento integrado das funcionalidades da aplicação.
- **Teste de aceitação:** verifica se os critérios de aceitação das histórias priorizadas foram atendidos.

## 4. Item selecionado para TDD

Foi utilizado TDD na HU-01 — Reservar horário na academia. O teste da regra que impede mais de uma reserva ativa por apartamento na mesma data falhou antes da implementação, pois a segunda reserva chegava à operação de gravação. Após a implementação da regra, o teste passou.

A concorrência foi verificada separadamente por testes de integração com PostgreSQL, incluindo dez tentativas simultâneas de reserva.

Também foi registrado TDD para a consulta inicial do histórico (RF-11/HU-10): o teste falhou antes da criação da rota e passou após sua implementação. As evidências estão em `docs/resultados-historico.md`.

## 5. Registro dos resultados

Os resultados das execuções estão documentados em `docs/resultados-teste.md` e `docs/resultados-historico.md`.

Os registros apresentam os requisitos relacionados, cenários, resultados obtidos, situação dos testes, ambiente de execução e observações relevantes.

Os testes automatizados estão no diretório `tests/`. As execuções realizadas pelo GitHub Actions podem ser consultadas nos respectivos logs e relatórios. Falhas identificadas devem ser corrigidas e os testes executados novamente.

## 6. Etapas de teste realizadas

| Etapa | Atividades |
|---|---|
| Sprint 1 | Preparação e execução dos testes das funcionalidades básicas: reserva, consulta por data, cancelamento, identificação, e-mail e manutenção. |
| Sprint 1 | Verificação da regra de uma reserva diária por apartamento, incluindo TDD e concorrência com PostgreSQL. |
| Sprint 2 | Automação e execução dos testes de histórico de alterações e edição/encerramento de manutenção. |
| Sprint 2 | Regressão da suíte, verificações de lint e compilação, análise dos resultados e revisão da documentação. |

As execuções e seus resultados estão detalhados em `docs/resultados-teste.md` e `docs/resultados-historico.md`.

## 7. Critérios de aceitação prioritários

A tabela apresenta critérios das três histórias básicas de maior prioridade no backlog consolidado: HU-05, HU-01 e HU-06. A regra de reserva da HU-01 permanece o item escolhido para TDD.

| História | Critério de aceitação | Tipo de teste | Automatizável? |
| --- | --- | --- | --- |
| HU-05 | Validar login, expiração e logout; usar o vínculo do morador sem aceitar apartamento arbitrário. | Unitário/Integração | Sim |
| HU-05 | Impedir cadastro administrativo por morador e acesso a reservas de outro apartamento. | Integração | Sim |
| HU-01 | Criar uma reserva de uma hora e recusar outra ativa do mesmo apartamento/dia. | Unitário/Integração | Sim |
| HU-01 | Dez tentativas simultâneas geram uma reserva; apartamentos diferentes podem reservar o mesmo horário. | Integração | Sim |
| HU-06 | Solicitar e-mail após commit, com dados da reserva; falha do provedor não desfaz negócio nem afirma sucesso de envio. | Unitário/Integração | Sim |
| HU-06 | Substituir o Adapter em testes unitários sem envio externo real. | Unitário | Sim |

HU-02 continua na regressão de cancelamento/remarcação e isolamento por apartamento; HU-07 continua na regressão de filtro por data e p95 inferior a 2.000 ms. Os testes existentes dessas histórias são preservados.

## Testes executáveis da base

| História / requisito | Evidência no repositório |
| --- | --- |
| HU-01, RNF-ARQ-02 | [test_integracao.py](../tests/test_integracao.py): dez tentativas concorrentes, apartamentos diferentes no mesmo horário e restrições reais do PostgreSQL. |
| HU-02, RNF-02 | [test_integracao.py](../tests/test_integracao.py): cancelamento, remarcação, preservação do histórico e recusa de outro apartamento. |
| HU-03 e HU-04 | [test_integracao.py](../tests/test_integracao.py): disponibilidade sem bloqueio de outros apartamentos e consultas isoladas por apartamento. |
| HU-05 | [test_integracao.py](../tests/test_integracao.py): login, expiração, logout e cadastros restritos ao administrador. |
| HU-06 | [test_email_adapter.py](../tests/test_email_adapter.py) e [test_integracao.py](../tests/test_integracao.py): Adapter SMTP substituído em teste, arquivo .eml e falha de envio após a operação. |
| HU-07 e RNF-01 | [test_integracao.py](../tests/test_integracao.py): consulta por data e p95 local de criação e consulta, com vinte requisições sequenciais por operação. |
| HU-08 | [test_integracao.py](../tests/test_integracao.py): manutenção, intervalos sobrepostos e concorrência com reserva, sem cancelamento automático. |
| RNF-ARQ-01 | [test_servicos.py](../tests/test_servicos.py): conexão real proibida nos testes unitários e operações externas substituídas. |

O primeiro teste da regra de uma reserva diária falhou antes da implementação porque a segunda reserva chegou à gravação. Após implementar a validação, ele passou. A proteção contra concorrência é verificada separadamente com PostgreSQL.

A medição local não comprova desempenho sob qualquer carga e não inclui SMTP externo real. Os testes de integração exigem TEST_DATABASE_URL e usam schema exclusivo em banco de teste. O [guia de execução](executar-backend.md) explica os comandos e a distinção entre testes executados e testes ignorados por falta de configuração.


## Histórico de alterações - HU-09/HU-10 e incremento da HU-08

Os [16 casos CT-HIS](casos-de-testes-historico.md) cobrem RF-09/10/11, RNF-05/06 e os cenários TH-01 a TH-12. Incluem criação, edição de manutenção, exclusão lógica, consulta, isolamento entre apartamentos, campos seguros, recusas sem evento, rollback, concorrência, falha de e-mail, migração e medição p95.

Os 16 casos CT-HIS estão documentados em `casos-de-testes-historico.md` e possuem testes automatizados implementados. Os testes foram executados contra PostgreSQL de teste, conforme registrado em `resultados-historico.md`.

A execução posterior à implementação e à refatoração registrou 94 testes aprovados, sem falhas ou testes ignorados. A cobertura inclui criação e consulta de eventos, manutenção, autorização, isolamento, rollback, concorrência, migração e desempenho.

As evidências são de execução local. A confirmação do GitHub Actions deve ser feita separadamente, no commit correspondente à versão final.

## Situação final da estratégia de testes

A estratégia foi aplicada às funcionalidades básicas e aos incrementos de histórico e manutenção. Os relatórios registram 44 testes aprovados na regressão da base e, posteriormente, 94 testes aprovados após a implementação do histórico e da manutenção, sem falhas ou testes ignorados.

As verificações técnicas registradas incluem testes unitários e de integração, TDD, Ruff, compilação e medições locais de latência. Os resultados são detalhados nos relatórios de execução.

A execução local documentada não substitui a conferência do resultado do GitHub Actions no commit integrado à `main`, nem a revisão humana independente.

## Atualização de referência - RF-04/RF-05

A `main` passou a incluir as correções do PR #17 no commit [142977f](https://github.com/Lucas-Betim/CondoFit/commit/142977f4b1bf5694185cee646a2cd8b6353083ac). A suíte passou de 94 para **97 testes aprovados**, preservando os cenários anteriores. O registro de 94 testes acima permanece como resultado da versão anterior.

Os e-mails de criação/cancelamento e a consulta administrativa identificam bloco e número, distinguindo A/101 de B/101. Os cenários e a execução local estão em [resultados-teste.md](resultados-teste.md), seção de RF-04/RF-05; o [CI da referência](https://github.com/Lucas-Betim/CondoFit/actions/runs/46966468344) passou. SMTP simulado e arquivo local não comprovam entrega externa. A revisão humana e o CI do commit final do PR devem ser conferidos separadamente.
