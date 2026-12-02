# Arquitetura do CondoFit

Status: **Aprovada em 16/11/2026**. Decisões e justificativas: [ADR-001](adr/ADR-001-arquitetura.md).

## Diagrama de blocos

```mermaid
flowchart TD
    C[Cliente da API] --> R[Rotas FastAPI]
    R --> S[Serviços: reservas e cancelamentos]
    S --> D[Camada de dados e transações]
    D --> P[(PostgreSQL)]
    S --> A[Adapter de e-mail]
    A --> E[Provedor de e-mail]
```

O cliente representa uma ferramenta que envia requisições HTTP à API. As setas indicam chamadas, e as respostas retornam pelo mesmo caminho. As consultas passam por rotas, serviços e dados, sem envio de e-mail. O backend básico está implementado nesta branch; a extensão de histórico foi implementada em 02/12 conforme ADR-002, com integração ainda sujeita a revisão.

## Responsabilidades e organização da implementação

| Arquivo | Responsabilidade |
| --- | --- |
| `app/main.py` | Criar e configurar a aplicação. |
| `app/rotas.py` | Receber entradas, identificar solicitante e produzir respostas HTTP. |
| `app/schemas.py` | Definir formatos das entradas e saídas. |
| `app/servicos.py` | Aplicar as regras e coordenar os casos de uso. |
| `app/dados.py` | Consultas, persistência, conexão e transações PostgreSQL. |
| `app/historico.py` | Registro/consulta de eventos na camada de dados, usando a conexão recebida. |
| `app/email_adapter.py` | Traduzir a confirmação para o provedor de e-mail. |
| `tests/` | Testes unitários e de integração. |

Essa estrutura está implementada no backend básico. A divisão adicional de módulos ocorrerá somente quando melhorar a leitura ou a manutenção. Conexões com banco de dados e provedor de e-mail não serão abertas durante a importação dos módulos.

## Regras confirmadas para orientar a implementação

| ID | Regra |
| --- | --- |
| RN-ARQ-01 | Uma reserva ativa por apartamento e dia, considerando todos os moradores desse apartamento. |
| RN-ARQ-02 | Cada reserva dura exatamente uma hora. |
| RN-ARQ-03 | Cancelar permite reservar novamente para o mesmo dia; a cancelada permanece no histórico e não conta para o limite. |
| RN-ARQ-04 | Apartamentos diferentes podem reservar o mesmo horário, sem limite de pessoas por período. |
| RN-ARQ-05 | A reserva é consultável por data e gera confirmação por e-mail. |
| RN-ARQ-06 | A disponibilidade indica se o apartamento pode reservar segundo as regras de agendamento; a ocupação do horário por outros apartamentos não impede a reserva. |

Utilizamos os identificadores RN-ARQ nas [histórias de usuário](../specs/historias.md) para relacionar os fluxos às regras de negócio. Os [requisitos não funcionais de arquitetura](../specs/requisitos-arquitetura.md) possuem identificadores e critérios próprios.

## Fluxo de reserva

1. A rota valida o formato dos dados e recebe a identidade verificada do solicitante, conforme o mecanismo de autenticação definido na spec. O apartamento usado na reserva deve corresponder ao vínculo desse morador, e não apenas a um identificador livre informado na requisição.
2. O serviço verifica apartamento, duração, dia e condições de agendamento definidas na spec.
3. A camada de dados grava e confirma a transação. A unicidade parcial protege o limite diário mesmo em concorrência.
4. Havendo conflito, nenhuma segunda reserva é criada. A transação é revertida e a API explica a recusa.
5. Após persistir, o serviço solicita a confirmação ao Adapter de e-mail. Se o envio falhar, a reserva permanece válida e a falha é registrada sem dados sensíveis. Não informar sucesso de envio nem criar uma segunda reserva para tentar corrigir essa falha.
6. A reserva fica disponível na consulta por data. Não há integração com calendário externo prevista.

No cancelamento, verificar a autorização antes de alterar a reserva: um morador somente pode cancelar uma reserva do apartamento ao qual está vinculado. A alteração confirmada no banco libera o limite diário. Repetir o cancelamento não apaga o histórico nem cria uma nova reserva.

## Dados conceituais mínimos

- Apartamento: identificador próprio, bloco e número; não usar apenas o número para distinguir apartamentos de blocos diferentes.
- Morador: identificador, vínculo com apartamento e e-mail para confirmação. O cadastro e a autenticação são responsabilidades da aplicação e seguem os requisitos de acesso.
- Reserva: identificador, apartamento, morador solicitante, data local, início, fim e estado ativa/cancelada.

Os exemplos e testes utilizarão dados fictícios. O esquema inicial está em [tabelas.sql](../tabelas.sql), aplicado pelo comando python -m app.iniciar_banco.

## O que o diagrama não diz

O diagrama não define tabelas, endpoints, códigos HTTP, política de autenticação, protocolo de e-mail, limites de tempo, transações ou implantação. Ele também não mostra o retorno das chamadas nem garante desempenho ou consistência por si só. Regras estão na spec; decisões arquiteturais no ADR; resultados esperados no plano de testes.

## Rastreabilidade

As [histórias de usuário](../specs/historias.md) descrevem os fluxos de reserva e cancelamento. Os [requisitos de arquitetura](../specs/requisitos-arquitetura.md) definem os critérios de isolamento e concorrência. A regra de responsabilidade pelo código integrado está no [AGENTS.md](../AGENTS.md).

## Identidade e operação da base

A implementação usa login por e-mail e senha com sessão Bearer expirada no banco. Administradores cadastram apartamentos e moradores; o vínculo do morador determina o apartamento utilizado nas reservas. O cliente não escolhe outro apartamento na criação de reserva.

Os módulos auxiliares app/seguranca.py, app/config.py e app/erros.py concentram, respectivamente, proteção de credenciais, configuração e erros de negócio. O script app/criar_admin.py cria o primeiro administrador por entrada interativa, sem senha padrão. Nenhum desses módulos realiza SQL fora da camada de dados.

Reserva e bloqueio de manutenção usam um bloqueio transacional por data para impedir que as duas operações concorrentes confirmem estados incompatíveis. O índice único parcial continua protegendo o limite diário por apartamento. Cancelamentos mantêm o registro.

Horários, fuso e envio de e-mail são configuráveis. O envio em desenvolvimento gera arquivo .eml; SMTP só é utilizado quando configurado. O Adapter é chamado após a transação e falha de notificação não desfaz a reserva.

Para execução e limites da verificação, consulte [Executar o backend](executar-backend.md). Esta implementação contém o histórico da mudança surpresa; os testes e limites estão em [resultados-historico.md](resultados-historico.md).

## Histórico de alterações - decisão aceita

O [ADR-002](adr/ADR-002-historico-alteracoes.md) foi aceito em 30/11/2026, com a aprovação da equipe informada por Lucas Betim. A [análise de impacto](mudanca-historico.md) identifica os pontos reais de alteração e distingue testes de regressão dos testes de auditoria ainda a desenvolver.

```mermaid
flowchart TD
    R[Rotas: identidade e filtros] --> S[Serviços: autorização e regras]
    S --> D[Dados: transação PostgreSQL]
    D --> B[Mutação de negócio]
    B --> H[Registro central de evento na mesma conexão]
    H --> C[Commit conjunto ou rollback]
    C --> E[E-mail após commit quando aplicável]
```

O componente implementado `app/historico.py` pertence à camada de dados: centraliza formato, inserção e consulta; recebe a conexão de `app/dados.py` e não abre transação independente. Serviços autorizam a consulta antes de acessar os eventos. Nenhum endpoint poderá editar ou apagar eventos.

O RF-09 dos POs acrescenta edição de motivo e término de manutenção. Essa operação usa o bloqueio transacional por data já existente, verificar intervalos, preservar reservas e registrar antes/depois. Reduzir o término libera somente os horários descobertos. Não haverá edição direta de reserva: cancelar e criar outra produz dois eventos distintos.

A implementação audita cadastros de apartamentos e moradores, criação/cancelamento de reserva e criação/edição/encerramento de manutenção. Segredos de autenticação são excluídos do conteúdo dos eventos; RF-10.3 define o ID do administrador recém-criado e origem `bootstrap_local` para o bootstrap, sem atribuir uma sessão inexistente. Login/logout e limpeza de sessões são infraestrutura, sem cópia de tokens para auditoria de negócio.

A base utiliza `tabelas.sql`; a instalação nova e a migração de banco existente usam `app.iniciar_banco`, que aplica o esquema e `migrations/001_historico.sql` sem eventos retroativos. RF-10/RF-11 e RNF-05/06 definem o contrato; o backlog registra o plano de 16 SP aceito em 01/12 conforme confirmação de Lucas Betim, com inclusão na sprint atual, responsáveis e prazos. A aceitação do ADR não representa implementação do componente nem execução dos novos testes.

Atualização documental em 01/12/2026: RF-10 cobre também cadastros e bootstrap, excluindo segredos e dados pessoais desnecessários; RF-11 limita moradores aos eventos de suas reservas. O componente central usa uma lista explícita dos campos permitidos por entidade. Não serializar indiscriminadamente a linha do banco, mesmo que o retorno atual não contenha senha. A decisão central × espalhado e o custo transacional permanecem aceitos.


## Implementação verificada em 02/12/2026

O módulo central de histórico possui lista explícita de campos permitidos por entidade. A tabela mantém entidade/ID do item e apartamento em dados próprios, sem depender de apagar o registro de negócio; o autor referencia a conta existente. UTC é usado na resposta e o instante é gerado no banco. Consulta usa filtros parametrizados, autorização do serviço e ordenação instante/ID.

Todas as mutações de negócio chamam o registro antes de sair do contexto transacional. Falha PostgreSQL, incluindo falha na auditoria, retorna erro genérico sem conteúdo SQL e reverte a operação. E-mail permanece após commit. A seleção e atualização de manutenção/cancelamento preservam as condições sob o bloqueio transacional por data, inclusive após esperar outra operação terminar.

A refatoração da consulta de sobreposição está em [relatorio-smells.md](relatorio-smells.md). A validação de atomicidade usou falha real no INSERT do evento em sete operações. Os [resultados](resultados-historico.md) não equivalem à aprovação humana nem à integração na main.
