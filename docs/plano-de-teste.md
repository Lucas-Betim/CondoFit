# Plano de testes — CondoFit

Responsável pela qualidade: Lavínia Borges da Silva. Atualização documental: 02/12/2026, com apoio do Codex solicitado por Lucas Betim.

## Objetivo e prioridades

Verificar os critérios de HU-05 (identificação), HU-01 (reserva) e HU-06 (confirmação), as três histórias básicas prioritárias. Preservar cancelamento/remarcação, consultas e manutenção; verificar HU-09/HU-10, histórico transacional e consulta autorizada. O detalhamento está no [plano completo](plano-de-teste-detalhado.md).

## Estratégia e critérios

- **Unitários:** regras e Adapter isolados, sem PostgreSQL ou envio externo.
- **Integração:** PostgreSQL exclusivo de teste e chamadas HTTP via TestClient; verificar autenticação, permissões, limite diário, duração de uma hora e concorrência.
- **Histórico:** verificar autoria, instante, estados, criação, edição, exclusão lógica e consulta; testar rollback, migração, paginação e isolamento entre apartamentos.
- **Regressão e desempenho:** repetir a suíte e medir p95 nos cenários de RNF-01/RNF-06. Cobrir recusas, além de fluxos válidos.
- **RF-04/RF-05:** distinguir A/101 de B/101 nos e-mails de criação/cancelamento e na consulta administrativa por data.

## TDD e execução

Os registros documentam falha antes da implementação da regra diária (HU-01) e da consulta inicial do histórico (HU-10). O teste anterior da consulta está no commit [eb3503f](https://github.com/Lucas-Betim/CondoFit/commit/eb3503f).

Executar `python -m compileall -q app`, `python -m ruff check app tests` e `python -m pytest -q`, com `TEST_DATABASE_URL` de banco isolado. O CI deve executar lint e toda a suíte em cada PR e na `main`.

## Evidências e aceite

A suíte evoluiu de 44 para 94 e depois 97 testes aprovados. O [CI da main 142977f](https://github.com/Lucas-Betim/CondoFit/actions/runs/46966468344) passou. Resultados: [base e correções](resultados-teste.md), [histórico](resultados-historico.md) e [16 casos CT-HIS](casos-de-testes-historico.md).

Registrar falhas, corrigir e repetir os testes afetados. Conferir o CI do commit final e obter revisão humana independente antes do merge. SMTP real não foi validado; testes simulados não comprovam entrega de e-mail.
