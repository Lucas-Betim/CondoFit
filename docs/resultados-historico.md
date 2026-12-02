# Resultados técnicos do histórico e da manutenção

Autor: Lucas Betim. Execução local: **02/12/2026**. Código e testes com apoio do Codex; não é uma aprovação humana em nome dos colegas.

## Execução e ambiente

- Python 3.12.16, Windows 10, processador AMD64; PostgreSQL 18 em 127.0.0.1:55439.
- Banco exclusivo `condofit_teste`, schemas aleatórios por execução, removidos ao final. Não usei banco da aplicação nem enviei e-mail externo.
- Comandos: `python -m compileall -q app`, `python -m ruff check app tests` e `python -m pytest -q --junitxml=resultados.xml`, com `TEST_DATABASE_URL` apontando para o banco isolado.
- Dependências mantidas. Há um aviso de depreciação Starlette/TestClient referente ao httpx; os testes continuam executando. `junit_family = "xunit1"` permite registrar as métricas do pytest no relatório, sem desativar testes.

## TDD registrado antes da implementação

O commit [eb3503f](https://github.com/Lucas-Betim/CondoFit/commit/eb3503f) contém o teste RF-11/HU-10 antes da rota. Executei `test_RF11_HU10_consulta_inicial_do_morador_sem_eventos`: falhou com **404 != 200**, porque `/historico` ainda não existia. Após implementar rota, autorização, consulta e armazenamento, o mesmo teste passou (1 aprovado). Não retrodatei commits nem inventei uma execução anterior.

## Resultado completo e refatoração

Depois da implementação corrigida: **94 testes aprovados**, zero falhas e zero ignorados. Após extrair a consulta duplicada: **94 aprovados**, zero falhas e zero ignorados, relatório com 64.67 s. A refatoração está em [relatorio-smells.md](relatorio-smells.md).

Os 44 testes da base foram preservados e atualizados somente onde a identidade do autor e o estado de manutenção passaram a fazer parte do contrato. Os novos testes identificam o RF/RNF no próprio nome. As evidências abaixo são locais; a aprovação do CI deve ser conferida no commit final da branch e, depois da integração, na main.

## Rastreabilidade da mudança e critérios verificados

| Requisitos / casos | Teste executável | Código principal | Resultado |
| --- | --- | --- | --- |
| RF-10; CT-HIS-01/04/05 | `test_RF10_CT01_criacao_tem_autor_instante_utc_e_estados` | `dados.criar_reserva`, `historico.registrar` | Aprovado. |
| RF-03/10; CT-HIS-03 | `test_RF10_CT03_cancelamento_e_remarcacao_preservam_os_eventos` | `servicos.cancelar_reserva`, `dados.cancelar_reserva` | Aprovado. |
| RF-09/10; CT-HIS-02/08 | `test_RF09_CT08_edicao_sem_diferenca_e_encerramento` | `servicos.alterar_bloqueio`, `dados.alterar_bloqueio` | Aprovado. |
| RF-09/10; CT-HIS-10 | `test_RF09_CT10_edicoes_invalidas_nao_alteram_nem_auditam` e `test_RF10_CT10_recusas_e_autoria_forjada_nao_auditam` | Schemas, serviços e registro central | Aprovado. |
| RF-11; CT-HIS-06/07 | `test_RF11_CT06_filtros_paginacao_ordem_e_consulta_sem_mutacao`, `test_RF11_CT07_isola_apartamentos_e_eventos_administrativos` e filtros inválidos | `schemas.HistoricoFiltros`, `servicos.consultar_historico`, `historico.consultar` | Aprovado. |
| RNF-05; CT-HIS-09 | `test_RNF05_CT09_falha_real_no_insert_reverte_toda_mutacao` (sete operações) | Mesma conexão PostgreSQL em dados/histórico | Aprovado. |
| RNF-05; CT-HIS-11 | `test_RNF05_CT11_dez_tentativas_um_evento` | Índice único diário e transação por data | Aprovado. |
| RF-04/10; CT-HIS-12 | `test_RF10_CT12_email_falha_mas_reserva_e_eventos_permanecem` | Serviço e Adapter após commit | Aprovado. |
| RF-09; CT-HIS-13 | Testes `test_RF09_CT13_*` de liberação e concorrência com reserva/novo bloqueio | Validação de serviço e transação por data | Aprovado. |
| RF-10; CT-HIS-14 | `test_RF10_CT14_cadastros_bootstrap_sem_segredos`, `test_RF10_CT14_script_cria_admin_com_evento_de_bootstrap` | `dados.criar_usuario`, `app/criar_admin.py`, campos permitidos do histórico | Aprovado. |
| RF-10; CT-HIS-15 | `test_RF10_CT15_migracao_preserva_base_antiga_sem_inventar_auditoria` e ausência de endpoints para alterar/apagar eventos | `dados.iniciar_banco`, `migrations/001_historico.sql`, rotas | Aprovado. |
| RNF-01/06; CT-HIS-16 | `test_RNF06_CT16_p95_historico_com_dez_mil_eventos` e `test_latencia_consulta_p95_local` da base | Índices e consulta paginada; reserva com escrita de evento | Aprovado no cenário local. |
| RNF-03/RNF-ARQ-01 | `tests/test_historico.py` e `tests/test_servicos.py` | Serviços com operações substituídas e conexão real proibida nos unitários | Aprovado. |

Os nomes referem-se a [test_historico_integracao.py](../tests/test_historico_integracao.py), salvo quando indicado. Não são apenas casos escritos: foram executados contra PostgreSQL de teste. Os cenários documentados CT-HIS estão em [casos-de-testes-historico.md](casos-de-testes-historico.md).

## Medição de consulta do histórico

RNF-06: **10.000 eventos sintéticos**, 100 consultas HTTP sequenciais via TestClient, sessão autenticada antes da medição, entidade `reserva`, intervalo UTC 2000-01-01 a 2100-01-01 e página de 20 resultados. O tempo inclui autenticação do token, serviço, consultas e resposta HTTP simulada pelo TestClient. Método: ordenar os 100 tempos e usar a 95ª observação (nearest rank).

**p95 obtido: 155.482 ms; meta: menor que 2.000 ms.** O valor está registrado em `RF11_RNF06_p95_ms` no JUnit. É medição local com essa carga e índices; não é prova de desempenho na internet, com SMTP real ou em qualquer volume de uso. Repetir no CI e conferir o ambiente final.

## Limites e revisão

Também iniciei o Uvicorn real em uma porta local temporária, apliquei a instalação em um schema exclusivo do banco de teste e executei **13 chamadas HTTP reais**: saúde, login de administrador, cadastro de apartamento/morador, login do morador, reserva, consulta de eventos, cancelamento, criação/edição/encerramento de manutenção, consulta administrativa e OpenAPI. O fluxo passou; o processo foi encerrado e o schema de teste removido. E-mail permaneceu em arquivo local, sem envio externo.

Não executei envio SMTP externo, não fiz deploy nem integrei na main. Os testes e este registro não substituem a revisão de outro integrante, a validação dos POs ou a conferência final de qualidade da Lavínia. Scripts que alterem diretamente o banco ficam fora da auditoria da aplicação, conforme ADR-002.


## Verificação após simplificação didática - 02/12/2026

Depois de substituir expressões compactas por passos e nomes mais explícitos em histórico, serviços, schemas e dados, os mesmos **94 testes passaram**, zero falhas e zero ignorados; relatório com 62.96 s. Nenhum teste ou critério foi alterado nesta tarefa. `ruff check app tests`, `compileall -q app` e `git diff --check` passaram.

RNF-06 foi medido novamente: p95 **158.426 ms**, com os mesmos 10.000 eventos, 100 requisições sequenciais e páginas de 20. Também repeti o fluxo de **13 chamadas HTTP ao Uvicorn real**, com sucesso, usando schema exclusivo do banco de teste e e-mail em arquivo local. O servidor temporário foi encerrado e o schema removido. O aviso de depreciação de Starlette/TestClient permanece sem causar falha.

Esta revisão de legibilidade preserva o comportamento verificado. Revisão por outro integrante e integração na main continuam etapas separadas.
