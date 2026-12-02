# CondoFit — Relatório de testes da API

Verificação de produto e qualidade realizada em 2 de dezembro de 2026.

## Parecer da verificação inicial na API publicada

A API permitiu reservar, cancelar e remarcar no mesmo dia. A consulta de reservas preservou as duas marcações canceladas, e o histórico identificou quem fez cada alteração. As 20 verificações do roteiro com perfil de morador passaram. [API de demonstração](https://condofit-six.vercel.app/docs)

Na versão pública daquela verificação, a API informou falha na notificação por e-mail e a listagem administrativa documentada omitia bloco e número do apartamento. O ciclo administrativo de manutenção havia passado no CI, sem conferência nessa versão publicada. Esses resultados permanecem como registro da verificação inicial; o complemento abaixo trata a versão atual da `main` em ambiente local isolado.

## Evidências e limites

| Origem | O que foi verificado |
| --- | --- |
| **Demonstração na Vercel** | Chamadas HTTP com a conta fictícia de morador. O OpenAPI declara versão 0.2.0. O commit implantado não foi identificado. |
| **CI da main** | 94 testes passaram, com um aviso de depreciação, em 15,98 s de pytest. A suíte usa PostgreSQL 18 de teste e cobre operações com perfis distintos. |
| **Critérios de produto** | Requisitos RF-01 a RF-11, plano de testes integrado e catálogo CT-HIS-01 a 16. O registro da execução não substitui o aceite formal da equipe. |

Documentação consultada. [Requisitos](https://github.com/Lucas-Betim/CondoFit/blob/aa26b36f297927d6296230e8cc9a421b39455288/specs/requisitos.md), [plano de testes](https://github.com/Lucas-Betim/CondoFit/blob/aa26b36f297927d6296230e8cc9a421b39455288/docs/plano-de-teste.md), [casos de histórico](https://github.com/Lucas-Betim/CondoFit/blob/aa26b36f297927d6296230e8cc9a421b39455288/docs/casos-de-testes-historico.md) e [log do CI](https://github.com/Lucas-Betim/CondoFit/actions/runs/46920290247/job/143599529289).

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

## Fechamento da conferência de produto - 02/12/2026

Eu, Lucas Betim, solicitei a conclusão das verificações de produto e da consistência documental, com apoio do Codex. Preservei a autoria da verificação inicial de Gabriela e o trabalho de requisitos/backlog de Gabriela e Lucas Claro. Esta atualização registra a validação técnica complementar solicitada por mim; não atribui aos dois uma nova execução ou aprovação que não registraram.

**Versão conferida:** [main 590320e](https://github.com/Lucas-Betim/CondoFit/commit/590320e422098948a9c56f454ed70e2e56016f04), que inclui RF-04/RF-05 do PR #17 e a documentação de qualidade do PR #13. O [CI dessa referência](https://github.com/Lucas-Betim/CondoFit/actions/runs/46979409764) passou, com a suíte de 97 testes, Ruff e compilação. Não confundir essa referência com o commit publicado na Vercel.

### Verificação complementar executada

Executei 25 chamadas HTTP a um Uvicorn real em loopback, com Python 3.12, PostgreSQL 18 exclusivo de teste e schema temporário. Usei um administrador e moradores fictícios de A/101 e B/101. Ao concluir, encerrei o servidor e removi o schema; não alterei o Neon nem a API pública. O transporte de e-mail permaneceu em arquivo local, sem entrega externa.

| Critério | Resultado observado |
| --- | --- |
| RF-02/03: reserva compartilhada, cancelamento e remarcação | A/101 e B/101 reservaram 10h no mesmo dia. A unidade A cancelou e remarcou 12h. As três reservas terminaram canceladas e preservadas. |
| RF-04: identificação na confirmação | Seis arquivos de e-mail, referentes a três criações e três cancelamentos, identificaram corretamente bloco/número, data e situação. A confirmação ativa/cancelada foi verificada para as duas unidades. |
| RF-05: agenda administrativa | `GET /reservas` retornou bloco e número para A/101 e B/101 e manteve as três reservas canceladas identificadas. |
| RF-06/09: manutenção administrativa | O administrador criou bloqueio 10h–12h, reduziu para 11h e alterou o motivo. A consulta mostrou 10h indisponível e 11h livre. Depois do encerramento, 10h ficou livre e o bloqueio continuou consultável como encerrado. |
| RF-10/11: rastreabilidade | O histórico administrativo apresentou eventos de criação, edição e exclusão lógica do bloqueio. A consulta do morador continuou limitada ao seu escopo; o conteúdo consultado não continha a senha de teste. |

### Consistência de produto

O catálogo único [historias.md](../specs/historias.md) mantém HU-01 a HU-10. Os requisitos e critérios estão em [requisitos.md](../specs/requisitos.md); o [backlog](../specs/backlog.md) usa esses IDs e prioriza HU-05, HU-01 e HU-06, também presentes no [plano resumido](plano-de-teste.md). As correções RF-04/RF-05 implementam os critérios existentes, sem trocar os requisitos para acomodar o defeito. Os casos CT-HIS e seus testes permanecem nas evidências de qualidade.

### Resultado e pendência de aceite integral

A conferência técnica complementar dos fluxos de morador, agenda e manutenção administrativa foi concluída com sucesso em ambiente local. As pendências de bloco/número e de verificação administrativa foram verificadas nessa referência. A implantação na Vercel não foi atualizada nesta tarefa; os resultados locais não devem ser apresentados como novos testes da API pública.

O **envio real de e-mail continua pendente de configuração e validação de SMTP**. Por isso, não declaro aceite integral de entrega externa do RF-04. O registro encerra a conferência documental e técnica solicitada, com essa ressalva explícita, sem simular aprovação humana de PR ou de outra pessoa.
