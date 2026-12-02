# Executar o backend do CondoFit

A aplicação utiliza funções em português, schemas Pydantic e SQL direto: rotas → serviços → dados → PostgreSQL. O envio de e-mail passa pelo Adapter.

O backend e a mudança surpresa estão integrados à `main`: histórico transacional, consulta autorizada e edição/encerramento de manutenção pelo PR #12, com as correções de bloco/número pelo PR #17. Consulte os [resultados técnicos](resultados-historico.md) e as [correções RF-04/RF-05](resultados-teste.md). Os registros de revisão e as pendências do fechamento estão no [backlog](../specs/backlog.md).

## 1. Preparar o Python

Requisitos: Python 3.12 e PostgreSQL 18, versões usadas na verificação. Execute na raiz do repositório, pelo PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

Não é necessário ativar o ambiente virtual ou alterar a política de execução do Windows. Para apenas executar a API, também é possível instalar somente `requirements.txt`.

## 2. Criar os bancos e configurar a conexão

No pgAdmin ou psql, usando uma conta administrativa do seu PostgreSQL, crie um usuário próprio e os bancos `condofit` e `condofit_teste`. Exemplo para o psql:

```sql
CREATE ROLE condofit LOGIN;
```

No psql, use `\password condofit` para definir a senha sem escrevê-la no script. Depois execute:

```sql
CREATE DATABASE condofit OWNER condofit;
CREATE DATABASE condofit_teste OWNER condofit;
```

Edite o `.env` com o usuário e a senha que você definiu:

```dotenv
DATABASE_URL=postgresql://condofit:SUA_SENHA@127.0.0.1:5432/condofit
TEST_DATABASE_URL=postgresql://condofit:SUA_SENHA@127.0.0.1:5432/condofit_teste
```

Use a senha codificada para URL se ela contiver caracteres especiais. O `.env` é ignorado pelo Git. Os testes de integração recusam usar o mesmo endereço do banco da aplicação e exigem um nome de banco terminado em `_teste` ou `_test`.

Crie/atualize as tabelas e o primeiro administrador:

```powershell
.\.venv\Scripts\python.exe -m app.iniciar_banco
.\.venv\Scripts\python.exe -m app.criar_admin
```

O primeiro comando aplica `tabelas.sql` e as migrações idempotentes em `migrations/`, na mesma transação. Em um banco já instalado, execute-o antes de iniciar a versão nova; não recrie o banco nem apague dados. A migração acrescenta a situação dos bloqueios e a tabela/índices do histórico, sem inventar eventos das operações antigas. O segundo comando solicita nome, e-mail e senha sem exibir a senha. Não existe senha administrativa padrão. Somente administradores podem cadastrar apartamentos e vincular moradores a eles; isso evita que uma pessoa escolha o apartamento de outra para reservar.

## 3. Iniciar a API

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Abra a documentação interativa em `http://127.0.0.1:8000/docs`. O endpoint `/saude` informa que a API responde; ele não verifica a conexão com PostgreSQL.

## 4. Fazer o primeiro agendamento

1. Use `POST /login` com e-mail e senha do administrador. Copie o valor de `access_token`.
2. Clique em **Authorize** no Swagger e cole esse token.
3. Cadastre um apartamento com `POST /apartamentos`, informando `bloco` e `numero`.
4. Cadastre o morador em `POST /moradores`, com `nome`, `email`, `senha` e `apartamento_id` do cadastro anterior.
5. Faça login com as credenciais desse morador e substitua o token no **Authorize**.
6. Consulte `/horarios?data=2030-01-20` ou use outra data futura.
7. Faça `POST /reservas`:

```json
{"data": "2030-01-20", "hora_inicio": "10:00"}
```

O término é calculado pelo sistema: não envie duração, término ou identificador do apartamento. O vínculo vem da sessão. Para cancelar antes do início, use `POST /reservas/{id}/cancelar` com `{"confirmar": true}`. Depois será possível reservar novamente para a mesma data.

Cada apartamento pode manter uma reserva ativa por dia, inclusive quando há vários moradores. Apartamentos diferentes podem reservar o mesmo horário, sem limite de pessoas. Os horários retornados em `/horarios` são sugestões de uma hora alinhadas às horas inteiras; a criação também aceita início com minutos, desde que a hora completa caiba no funcionamento.

## 5. E-mail e configuração de horários

Por padrão `EMAIL_MODO=arquivo`: o Adapter cria arquivos `.eml` no diretório local `emails/`, que não é enviado ao Git. Essa opção é para desenvolvimento; a resposta informa `registrado_em_arquivo` e não afirma que uma mensagem foi entregue pela internet.

A confirmação de criação ou cancelamento identifica o apartamento por bloco e número, além da data, início, término e situação. O serviço consulta o apartamento vinculado ao morador antes da gravação e chama o Adapter somente depois da confirmação da operação no banco.

Para envio real, configure `EMAIL_MODO=smtp`, `EMAIL_REMETENTE`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USUARIO`, `SMTP_SENHA` e `SMTP_TLS`. O modo SMTP utiliza STARTTLS quando habilitado; o exemplo está preparado para a porta 587. Nenhum envio externo real foi realizado na verificação desta implementação.

Se o envio falhar, a operação já confirmada no banco permanece válida e a resposta traz `notificacao: "falha"`. O código registra a ocorrência pelo ID da reserva, sem senha ou conteúdo do e-mail. Não há fila persistente ou reenvio automático nesta base.

O fuso padrão é `America/Sao_Paulo`. Abertura às 6h e fechamento às 22h são valores iniciais configuráveis por `HORA_ABERTURA` e `HORA_FECHAMENTO`, não horários fixos do condomínio. O funcionamento deve caber no mesmo dia. As sessões de acesso expiram, por padrão, em oito horas.

## 6. Endpoints

| Operação | Acesso | Finalidade |
| --- | --- | --- |
| `POST /login`, `POST /logout`, `GET /me` | Credenciais ou sessão | Identificação e encerramento de sessão. |
| `POST /apartamentos`, `GET /apartamentos` | Administrador | Cadastro e consulta dos apartamentos. |
| `POST /moradores` | Administrador | Cadastro com vínculo ao apartamento e senha protegida. |
| `POST /reservas` | Morador | Criar a reserva de uma hora. |
| `POST /reservas/{id}/cancelar` | Morador do apartamento | Cancelar sem apagar o registro. |
| `GET /reservas/minhas` | Morador | Consultar reservas futuras e anteriores do apartamento. |
| `GET /reservas/{id}` | Morador do apartamento ou administrador | Consultar uma reserva. |
| `GET /reservas?data=...` | Administrador | Consultar a agenda de uma data. |
| `GET /horarios?data=...` | Morador | Consultar disponibilidade do seu apartamento. |
| `POST /bloqueios` | Administrador | Bloquear manutenção; conflito com reserva ativa retorna 409 e não cancela nada. |
| `GET /bloqueios?data=...` | Usuário identificado | Consultar períodos, inclusive os encerrados, identificados pela situação. |
| `PATCH /bloqueios/{id}` | Administrador | Alterar motivo ou reduzir término de bloqueio ativo. |
| `POST /bloqueios/{id}/encerrar` | Administrador | Encerrar logicamente com `{"confirmar": true}`. |
| `GET /historico` | Usuário identificado | Consultar eventos autorizados com filtros e paginação. |

Datas inválidas e campos não aceitos retornam 422. Operações não autorizadas retornam 401/403; itens inexistentes retornam 404; limite diário e conflitos retornam 409. Consultas sem registros retornam lista vazia.

A consulta administrativa `GET /reservas?data=AAAA-MM-DD` inclui os campos `bloco` e `numero`, além de `apartamento_id`, horários e situação. Assim, apartamentos de mesmo número em blocos diferentes ficam identificados na resposta. A consulta continua restrita ao administrador, filtrada pela data e somente de leitura; reservas canceladas permanecem na listagem.

## 7. Verificar a implementação

```powershell
.\.venv\Scripts\python.exe -m compileall -q app
.\.venv\Scripts\python.exe -m ruff check app tests
.\.venv\Scripts\python.exe -m pytest -m "not integracao" -q
.\.venv\Scripts\python.exe -m pytest -q
```

Para a última execução, configure `TEST_DATABASE_URL` no `.env` ou no ambiente. Cada execução de integração cria um schema exclusivo, limpa apenas suas tabelas e remove esse schema ao final. Não usa o banco de produção.

Se `TEST_DATABASE_URL` estiver ausente, a integração é marcada como não executada. Isso não demonstra que a integração passou: o GitHub Actions fornece um PostgreSQL exclusivo e exige a variável para executar a suíte completa.

O teste de latência é uma medição local de consulta por data com vinte requisições sequenciais e poucos registros; não é um benchmark de capacidade ou prova de comportamento sob qualquer volume de uso. A latência com SMTP real também depende do provedor.

## Como ler o código

Comece por `app/rotas.py`, acompanhe a função chamada em `app/servicos.py` e então a operação em `app/dados.py`. Os formatos das entradas ficam em `app/schemas.py`, o SQL em `tabelas.sql` e a integração de e-mail em `app/email_adapter.py`.

As senhas usam PBKDF2-HMAC-SHA256 com sal aleatório e 600.000 iterações. Tokens de sessão são aleatórios e somente seus hashes são persistidos. O script inicial é o único meio de criar o primeiro administrador; a API não aceita elevar o próprio perfil por um campo extra.

Referências: [FastAPI - testes](https://fastapi.tiangolo.com/tutorial/testing/), [Psycopg - conexões e transações](https://www.psycopg.org/psycopg3/docs/basic/usage.html) e [OWASP - armazenamento de senhas](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html).


## 8. Usar o histórico e editar manutenção

No Swagger (`/docs`), mantenha a sessão do administrador para criar um bloqueio futuro com `POST /bloqueios`. Use o ID retornado em `PATCH /bloqueios/{id}`:

```json
{"motivo": "Manutenção corretiva", "hora_fim": "11:00"}
```

O novo fim deve ser posterior ao início e não ampliar o período original. Não há edição de data/início ou edição direta de reserva. Para encerrar manutenção, `POST /bloqueios/{id}/encerrar` recebe `{"confirmar": true}`; mantém o registro com `situacao: "encerrado"` e libera os intervalos descobertos. A disponibilidade ainda respeita outros bloqueios e a reserva diária do apartamento.

Consulte `GET /historico` após criar/alterar/cancelar. Os filtros são `entidade` (`apartamento`, `usuario`, `reserva`, `bloqueio`), `registro_id`, `apartamento_id`, `acao` (`CRIACAO`, `EDICAO`, `EXCLUSAO_LOGICA`), `inicio`/`fim` com fuso UTC, `pagina` e `limite`. Padrão: primeira página com 20 eventos; máximo: 100 por página. Ordem: instante crescente e ID.

Administrador consulta todos os eventos de negócio. Morador consulta somente eventos de reservas do próprio apartamento, em todas as páginas; não recebe eventos de cadastros ou de manutenção. Tentativa de acesso a outro apartamento retorna 403; sessão ausente/expirada retorna 401; filtro inválido retorna 422; ausência autorizada de eventos retorna lista vazia. A consulta é somente leitura.

Cada evento tem autor por ID, instante UTC, origem, ação e campos permitidos antes/depois. Senhas, hashes, tokens e nome/e-mail do morador não entram nos estados. O cadastro do administrador pelo script registra origem `bootstrap_local` e usa o ID da conta criada, sem inventar uma sessão anterior. Falha ao gravar o evento desfaz a operação; o e-mail só é solicitado após commit. Operação rejeitada ou edição sem diferença não gera evento. Não existem endpoints de edição/exclusão de eventos.

Para revisar a implementação, acompanhe `rotas.py` → `servicos.py` → `dados.py` → `historico.py`. O último módulo também pertence à camada de dados e recebe a conexão da transação; não abre banco nem envia e-mail por conta própria.
