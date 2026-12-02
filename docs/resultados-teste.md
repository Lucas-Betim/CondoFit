# Registro de resultados dos testes - Backend básico

Data: **28/11/2026**. Implementação e verificação com apoio de IA (Codex).

Ambiente: Windows, Python 3.12, PostgreSQL 18 em instância exclusiva de teste, sem conexão com o banco de uso real. Cada execução criou e removeu um schema próprio. O envio de e-mail em integração foi feito somente para arquivos locais; o transporte SMTP foi substituído no teste do Adapter.

## Resultado da execução local

**44 testes aprovados, nenhum teste ignorado ou reprovado.** A execução final levou 21,06 segundos neste ambiente. Houve um aviso de depreciação do cliente HTTP de testes na dependência Starlette; não foi uma falha da aplicação ou de teste.

| História / requisito | Cenário e evidência | Resultado esperado | Resultado obtido |
| --- | --- | --- | --- |
| HU-01, RNF-ARQ-02 | Dez tentativas concorrentes em test_dez_tentativas_concorrentes_resultam_em_uma_reserva | Uma criação, nove conflitos e uma reserva persistida | Aprovado |
| HU-01 | Apartamentos diferentes reservam o mesmo horário | Duas reservas aceitas, sem lotação por período | Aprovado |
| HU-01 | Inserção direta no banco e duração inválida | Índice e CHECK impedem violação mesmo sem passar pelo serviço | Aprovado |
| HU-02, RNF-02 | Cancelar e remarcar, inclusive por outro morador do mesmo apartamento | Cancelada preservada e apenas uma nova reserva ativa | Aprovado |
| HU-02 | Cancelar outro apartamento, repetir ou cancelar após o início | Operação recusada, sem alterar registro indevido | Aprovado |
| HU-03, HU-04 | Disponibilidade e reservas do apartamento | Sem bloqueio por reservas alheias e sem vazamento entre apartamentos | Aprovado |
| HU-05 | Login, token expirado, logout e cadastro administrativo | Sessão validada e autorização exigida | Aprovado |
| HU-06 | Arquivo .eml, transporte SMTP substituído e falha de envio | Conteúdo válido; falha não desfaz reserva/cancelamento nem afirma envio | Aprovado |
| HU-07 | Consulta administrativa por data | Somente a data solicitada, sem alterar registros | Aprovado |
| RNF-01 | Vinte criações e vinte consultas sequenciais no ambiente local | p95 de cada operação inferior a dois segundos | Aprovado nesse cenário local |
| HU-08 | Manutenção sobreposta e criação concorrente com reserva | Não confirmar estados incompatíveis nem cancelar reservas automaticamente | Aprovado |
| RNF-ARQ-01 | Testes unitários proíbem conectar ao PostgreSQL | Regras verificadas com operações externas substituídas | Aprovado |

Os testes estão em [test_servicos.py](../tests/test_servicos.py), [test_email_adapter.py](../tests/test_email_adapter.py) e [test_integracao.py](../tests/test_integracao.py). A medição de latência não comprova comportamento sob qualquer volume ou com SMTP externo. O histórico de alterações da mudança surpresa ainda não é parte desta base.

## Evidência do TDD

Antes de implementar a regra diária, o teste `test_apartamento_nao_pode_reservar_duas_vezes_no_dia` foi executado e falhou porque a segunda reserva chegou à operação de gravação. Após a implementação, o mesmo teste passou. A suíte foi ampliada com integração real para verificar a concorrência e o índice PostgreSQL.

## Verificações de código

- `python -m compileall -q app`: aprovado.
- `python -m ruff check app tests`: aprovado.
- `python -m pytest -q` com `TEST_DATABASE_URL` definido: 44 aprovados, zero ignorados.

O workflow de CI está configurado em `.github/workflows/testes.yml`; o resultado de uma execução remota deve ser consultado no GitHub Actions. Este registro descreve a execução local e não substitui revisão humana do PR.


## Regressão após consolidação documental - 01/12/2026

Após incorporar a main e conciliar os documentos na branch existente `feat/backend-base`, executei novamente a suíte completa: **44 testes aprovados, zero falhas, zero testes ignorados, em 21,32 s**. PostgreSQL 18 de teste isolado em 127.0.0.1:55439, banco `condofit_teste`, schemas temporários; sem uso do banco da aplicação ou envio de e-mail externo. `ruff check app tests` e `compileall -q app` passaram.

Permanece o aviso de depreciação da dependência Starlette/TestClient sobre httpx; ele não causou falha. Nenhuma dependência foi alterada nesta consolidação.

A conferência documental validou links e âncoras locais, TOML, referências a funções/testes existentes, os IDs das dez histórias, backlog e três prioridades, RF-01 a RF-11, RNF-01 a RNF-06, os 12 cenários TH e os 16 casos CT-HIS. As alternativas Python/Node.js/Java, o catálogo único e a regra de responsabilidade foram preservados. `git diff --check` passou.

Os 16 casos do histórico continuam **não executados**: os 44 testes são regressão do backend básico. Não comprovam RF-09 (edição/encerramento), RF-10/RF-11 ou RNF-05/RNF-06 implementados. Os arquivos de aplicação, SQL e testes executáveis não foram alterados neste trabalho.

## Atualização técnica de 02/12/2026

O histórico e a manutenção auditada foram implementados. A nova execução tem 94 testes aprovados, sem ignorados; os resultados anteriores de 44 testes permanecem como registro histórico. Consulte [resultados-historico.md](resultados-historico.md) para casos CT-HIS, TDD, desempenho, rollback e refatoração. A conferência final independente da qualidade continua pendente.

## Correções de RF-04 e RF-05 - 02/12/2026

Corrigi a identificação do apartamento nos e-mails de criação/cancelamento e na consulta administrativa por data. As mensagens agora apresentam bloco e número. A resposta de `GET /reservas` acrescenta `bloco` e `numero`, preservando o identificador e os demais campos existentes. Elaborei a correção e os testes com apoio do Codex.

**Resultado local:** 97 testes aprovados, zero falhas e zero ignorados, em 73,72 s. Ambiente: Python 3.12, PostgreSQL 18 local exclusivo de teste em 127.0.0.1:55439, schemas temporários e e-mails em arquivos temporários ou SMTP simulado. Não usei o Neon da demonstração nem enviei e-mails reais. Ruff e compilação Python também passaram. Permanece o aviso de depreciação de Starlette/TestClient, sem falha da suíte.

| Critério | Evidência | Resultado |
| --- | --- | --- |
| RF-04: bloco/número, data, início, término e situação na criação e no cancelamento | `test_rf04_email_identifica_bloco_numero_na_criacao_e_cancelamento`, em [test_integracao.py](../tests/test_integracao.py), com A/101 e B/101 | Aprovado para os dois apartamentos e as duas operações. |
| RF-04: transporte SMTP com conteúdo completo, remetente, destinatário e TLS | `test_smtp_usa_tls_e_enviador_configurado`, em [test_email_adapter.py](../tests/test_email_adapter.py), parametrizado para ativa/cancelada | Aprovado com SMTP simulado; não comprova entrega externa. |
| RF-05: consulta administrativa distingue apartamentos de mesmo número em blocos diferentes e conserva ativa/cancelada | `test_consulta_admin_filtra_data_sem_alterar_registros`, em [test_integracao.py](../tests/test_integracao.py) | Aprovado; morador recebe 403 e outra data sem reservas retorna lista vazia. |
| Regressão: histórico, rollback, concorrência e falha de notificação | Suíte completa em `tests/` | 97 aprovados. |

O envio real depende da configuração de um provedor SMTP. Esta correção não configura provedor, não modifica a publicação na Vercel e não representa aceite ou revisão humana independente. Os relatórios anteriores permanecem como evidência das versões que foram verificadas.
