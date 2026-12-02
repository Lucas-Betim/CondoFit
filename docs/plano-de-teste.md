# Plano de Testes

## 1. Objetivo

Definir como serão verificados os requisitos funcionais e não funcionais do CondoFit, garantindo que as funcionalidades atendam aos critérios de aceitação das histórias priorizadas no backlog.

## 2. O que será testado

Serão testadas as funcionalidades de reserva, cancelamento e consulta de reservas por data, incluindo as regras de identificação do morador, limite de reservas por apartamento, duração das sessões, persistência dos dados e simultaneidade.

Também será verificada a latência das operações, conforme o requisito não funcional definido na mini-spec.

## 3. Níveis de teste

- **Teste unitário:** verifica regras e funções isoladamente, utilizando substitutos para o banco de dados e o serviço de e-mail.
- **Teste de integração:** verifica a comunicação entre as camadas e a persistência no PostgreSQL, incluindo operações simultâneas.
- **Teste de sistema:** verifica o funcionamento integrado das funcionalidades da aplicação.
- **Teste de aceitação:** verifica se os critérios de aceitação das histórias priorizadas foram atendidos.

## 4. Item selecionado para TDD

Será utilizada a HU-01 — Reservar horário na academia.

O desenvolvimento será iniciado pela regra que impede mais de uma reserva ativa por apartamento na mesma data. Primeiro será escrito um teste unitário que deverá falhar; em seguida, será implementada a regra até que o teste passe. Depois, o código poderá ser refatorado, mantendo os testes aprovados.

A situação de dez tentativas simultâneas será verificada separadamente por teste de integração com PostgreSQL, garantindo que apenas uma reserva seja persistida.

## 5. Registro dos resultados

Os resultados das execuções serão documentados em `docs/resultados-teste.md`.

Para cada teste, serão registrados a história ou requisito relacionado, o cenário, o resultado esperado, o resultado obtido, a situação (aprovado ou reprovado), a data da execução e eventuais observações.

Os testes automatizados ficarão no diretório `tests/`. Quando executados pelo GitHub Actions, seus logs e relatórios também poderão ser consultados na execução correspondente. Falhas deverão ser corrigidas e os testes executados novamente.

## 6. Cronograma

O cronograma será organizado conforme as sprints definidas no backlog do projeto.

| Sprint | Atividades |
|---|---|
| Sprint 1 | Revisar critérios de aceitação e preparar os casos de teste das histórias HU-01, HU-07 e HU-02. |
| Sprint 1 | Desenvolver a reserva utilizando TDD e executar testes unitários e de integração, incluindo concorrência. |
| Sprint 1 | Executar testes de sistema e aceitação para reserva, consulta por data e cancelamento. |
| Sprint 1 | Registrar os resultados, corrigir falhas e atualizar a documentação. |
| Sprint 2 | Verificar os incrementos da HU-08 (edição/encerramento) e HU-09/HU-10 (histórico); seguir o plano aceito em 01/12: preparação com desenvolvimento em 02/12 e verificação final até 03/12 às 9h, conforme backlog. |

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

Os casos foram automatizados em `tests/test_historico.py` e `tests/test_historico_integracao.py`, reaproveitando o banco isolado de `tests/conftest.py`. A execução técnica de 02/12 e o mapeamento CT-HIS estão em [resultados-historico.md](resultados-historico.md). A conferência final independente da qualidade permanece pendente; somente o CI do commit atual comprova sua execução remota.
