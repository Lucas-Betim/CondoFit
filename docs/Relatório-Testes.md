# CondoFit — Relatório de testes da API

Verificação de produto e qualidade realizada em 2 de dezembro de 2026.

## Parecer para o aceite

A API permitiu reservar, cancelar e remarcar no mesmo dia. A consulta de reservas preservou as duas marcações canceladas, e o histórico identificou quem fez cada alteração. As 20 verificações do roteiro com perfil de morador passaram. [API de demonstração](https://condofit-six.vercel.app/docs)

O aceite integral ainda depende de três pontos. A API informou falha na notificação por e-mail. A listagem administrativa documentada omite bloco e número do apartamento. Para manutenção, o ciclo de criação, edição e encerramento passou no CI e aguarda conferência com administrador na versão publicada.

## Evidências e limites

| Origem | O que foi verificado |
| --- | --- |
| **Demonstração na Vercel** | Chamadas HTTP com a conta fictícia de morador. O OpenAPI declara versão 0.2.0. O commit implantado não foi identificado. |
| **CI da main** | 94 testes passaram, com um aviso de depreciação, em 15,98 s de pytest. A suíte usa PostgreSQL 18 de teste e cobre operações com perfis distintos. |
| **Critérios de produto** | Requisitos RF-01 a RF-11, plano de testes integrado e catálogo CT-HIS-01 a 16. O registro da execução não substitui o aceite formal da equipe. |

Documentação consultada. [Requisitos](https://github.com/Lucas-Betim/CondoFit/blob/aa26b36f297927d6296230e8cc9a421b39455288/specs/requisitos.md), [plano de testes](https://github.com/Lucas-Betim/CondoFit/blob/aa26b36f297927d6296230e8cc9a421b39455288/docs/plano-de-teste.md), [casos de histórico](https://github.com/Lucas-Betim/CondoFit/blob/aa26b36f297927d6296230e8cc9a421b39455288/docs/casos-de-testes-historico.md) e [log do CI](https://github.com/Lucas-Betim/CondoFit/actions/runs/46920290247/job/143599529289).

## Situação da branch da PO

Product-Owner-Gabriela estava em 1b986c3, com 21 commits atrás de main (aa26b36) e nenhum commit exclusivo. O PR #12 já havia integrado o backend à main. A atualização da branch da PO admite avanço direto, sem resolver conflitos. [Integração do backend](https://github.com/Lucas-Betim/CondoFit/pull/12)

Em uma cópia limpa, quem tem permissão de escrita pode executar os comandos abaixo. A opção --ff-only interrompe a atualização se as branches tiverem divergido desde a conferência.

~~~sh
git fetch origin
git switch Product-Owner-Gabriela
git merge --ff-only origin/main
git push origin Product-Owner-Gabriela
~~~

## Roteiro executado na API publicada

A sessão usou dois horários inicialmente livres em 10/12/2026. Cada criação foi conferida pelo apartamento vinculado, data, duração e estado. As duas reservas criadas para o teste terminaram canceladas. A sessão foi encerrada.

| Regra e operação | Resultado esperado | Resultado observado |
| --- | --- | --- |
| **RF-01/11<br>Acesso** | Exigir sessão para o histórico e aceitar o login de demonstração. | Histórico sem sessão retornou 401. Login retornou 200 e token. Logout retornou 204. |
| **RF-02/07<br>Reserva** | Aceitar 1h no futuro e recusar passado e segunda ativa no mesmo dia. | 06h–07h, ativa, HTTP 201. Data passada, 400. Segunda tentativa em outro horário, 409. Após reservar, zero horários livres para a unidade. |
| **RF-03/08<br>Cancelamento** | Exigir confirmação e manter a reserva cancelada acessível. | Sem confirmação, 422. Com confirmação, 200 e estado cancelada. Repetir retornou 409 nas duas reservas. Ambas constaram em /reservas/minhas. |
| **RF-03/07<br>Remarcação** | Liberar o limite diário e permitir nova reserva de 1h. | 07h–08h no mesmo dia, ativa, 201. Cancelamento da segunda reserva, 200. Os dois horários voltaram a ficar livres. |
| **RF-10/11<br>Auditoria** | Preservar estado, autor e instante por alteração. Limite máximo de 100 por página. | Cada consulta filtrada pela reserva trouxe dois eventos em ordem, com autor da sessão, instante UTC e transição de ativa para cancelada. Limite 101 retornou 422. |
| **RF-06<br>Manutenção** | Permitir que o morador consulte os bloqueios por data. | GET /bloqueios retornou 200 e lista vazia para o dia escolhido. A criação e a edição requerem perfil administrativo. |
| **RF-04<br>Notificação** | Uma falha após a gravação deve ser informada e preservar a operação. | A primeira criação e seu cancelamento retornaram notificacao = falha. O estado e os eventos persistiram. A entrega ao destinatário ficou sem confirmação. |

## Como repetir o fluxo

Entrar com conta de teste, escolher dois horários livres do mesmo dia e consultar os bloqueios. Reservar o primeiro, tentar o segundo, confirmar o cancelamento e remarcar. Consultar /reservas/minhas e /historico com entidade=reserva e registro_id de cada criação. Ao encerrar, cancelar a remarcação e conferir a disponibilidade.

## Manutenção e histórico no CI

A conta de demonstração fornecida é de morador. Para verificar os critérios administrativos, foram conferidas as asserções dos testes e o resultado do job da main. A suíte combina FastAPI TestClient, PostgreSQL de teste e perfis de administrador e moradores de unidades distintas.

| Casos do plano | Comportamento coberto na suíte aprovada |
| --- | --- |
| **RF-06/09 e CT-HIS-02/08/13** | O administrador cria, reduz o término e encerra o bloqueio. Consultas preservam o registro encerrado. A redução libera só os horários descobertos. Conflito com reserva ativa retorna 409 e preserva a reserva. |
| **RF-10/11 e CT-HIS-06/07/09/10/11** | Filtros e páginas respeitam a unidade do morador. Recusas e alterações sem diferença não geram evento. Uma falha ao registrar o evento reverte a operação. Dez tentativas concorrentes produzem uma reserva e um evento. |
| **CT-HIS-15/16** | A migração preserva o acervo anterior sem criar autoria retroativa. O teste do histórico mede 100 consultas sobre 10.000 eventos e verifica p95 inferior a 2.000 ms. |

Testes executáveis. [Integração da base](https://github.com/Lucas-Betim/CondoFit/blob/aa26b36f297927d6296230e8cc9a421b39455288/tests/test_integracao.py) e [integração do histórico](https://github.com/Lucas-Betim/CondoFit/blob/aa26b36f297927d6296230e8cc9a421b39455288/tests/test_historico_integracao.py).

## Melhorias e critérios de reteste

1. **Completar a listagem por data (RF-05).** O OpenAPI de GET /reservas retorna apartamento_id. O requisito pede bloco e número. A consulta atual lê só reservas e o teste confere a quantidade. Retestar com unidades de mesmo número em blocos diferentes e conferir a identificação em cada linha. [Contrato publicado](https://condofit-six.vercel.app/openapi.json)

2. **Validar a entrega de e-mail (RF-04).** Usar caixa de homologação que receba mensagens. Conferir se chegam as confirmações de criação e cancelamento, com bloco, número, data, intervalo e estado. A resposta da API não identifica a causa da falha.

3. **Medir o cancelamento (RNF-01).** A medição atual cobre criação e consulta. Cronometrar também cancelamentos confirmados de reservas independentes, registrar amostra e p95 e aplicar a meta de menos de 2.000 ms.

4. **Conciliar o plano de qualidade.** O plano no PR #13, revisão b6005eb, descreve os testes de histórico como futuros e também registra 94 aprovações. Atualizar o texto com o commit e o CI corretos. Completar o roteiro da Vercel com administrador e dois apartamentos de teste. [PR de qualidade](https://github.com/Lucas-Betim/CondoFit/pull/13)

Registro da verificação e acompanhamento dos retestes. [Issue #15 no GitHub](https://github.com/Lucas-Betim/CondoFit/issues/15)
