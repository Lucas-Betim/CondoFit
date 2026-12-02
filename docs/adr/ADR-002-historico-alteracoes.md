# ADR-002 - Registro central de alterações

Data: **28/11/2026**. Autor: Lucas Betim Nobre de Oliveira - Arquiteto técnico. Elaborei esta decisão com apoio de IA (Codex).

## Contexto

A mudança surpresa exige registrar quem, quando e o que mudou em cada criação, edição e exclusão, permitindo consulta posterior. A base do CondoFit define reservas, cancelamento como exclusão lógica, identificação por apartamento e bloqueios de manutenção; possuía somente documentação em 28/11. Na atualização de 30/11/2026, a base funcional existe em `feat/backend-base`, commit `c2f794b`, com esquema SQL e testes executáveis. Esse era o estado na análise inicial; em 02/12 o histórico foi implementado e verificado nesta branch, aguardando revisão/integração.

O [ADR-001](ADR-001-arquitetura.md) adota monólito Python/FastAPI/PostgreSQL em camadas. A [análise de impacto](../mudanca-historico.md) relaciona os nove requisitos afetados da base aos módulos e testes reais. O RF-09 publicado pelos POs no PR #10 define edição de motivo e término de manutenção; reservas são remarcadas por cancelamento e nova criação. A consolidação de 01/12 formaliza registro e consulta nos RF-10/RF-11 e as garantias mensuráveis nos RNF-05/RNF-06; esses requisitos foram implementados e verificados localmente em 02/12, conforme o registro de resultados técnicos.

O requisito que mais pesa nesta decisão é **RNF-02 - integridade histórica**: o histórico deve ser preservado e não pode depender de formatos diferentes ou de uma gravação desacoplada que falhe depois da operação. **RNF-ARQ-01** também orienta a separação para testes; **RNF-ARQ-02** continua exigindo consistência do limite diário em concorrência.

### Alternativas: central × espalhado

| Alternativa | Benefício | Custo e risco |
| --- | --- | --- |
| Componente central de registro, chamado pelas mutações na transação | Um formato de evento, uma política de dados e um ponto para inserir e consultar. Facilita testar o contrato e alterar seu formato. | Cada mutação ainda precisa chamar o componente. Existe risco de esquecer uma chamada; a cobertura exige testes de integração de todas as operações, não apenas do módulo central. |
| Código de histórico repetido em cada operação | A lógica fica perto da operação e pode ser escrita sem um módulo compartilhado. | Duplica regras de autor, instante, conteúdo e persistência; aumenta o risco de formatos divergentes, omissões e correções repetidas. |

Não adotamos triggers: a aplicação já possui identidade validada nos serviços; atribuir essa identidade a triggers exigiria contexto adicional no banco. A solução abaixo se aplica às operações de negócio da aplicação; alterações manuais no banco fora desse fluxo são um risco operacional, não uma cobertura que esta proposta promete.

## Decisão

Adotamos um componente central simples, `app/historico.py`, pertencente à camada de dados. Ele fornece operações de registro e consulta, sem classes genéricas, serviço externo, fila ou conexão independente. O módulo existe desde 02/12/2026 e usa a conexão recebida de `app/dados.py`.

O serviço coordena a autorização e o caso de uso; a camada de dados controla uma transação PostgreSQL, altera o objeto de negócio, chama o registro central com a mesma conexão e só então confirma. Se a escrita do histórico falhar, a operação inteira é revertida. O envio de e-mail continua depois do commit.

### Contrato de evento

| Campo | Responsabilidade |
| --- | --- |
| Identificador do evento | Identificação única e critério de desempate na ordenação. |
| Tipo e identificador do item | Indicar o objeto de negócio alterado, sem depender de uma exclusão em cascata para manter a referência histórica. |
| Autor | Identificador da identidade validada da operação; não confiar em um autor arbitrário enviado no corpo da requisição. |
| Instante | Data e hora geradas pelo servidor, armazenadas com informação de fuso; usar UTC na persistência. |
| Ação | Criação, edição ou exclusão lógica. O cancelamento de reserva é registrado como exclusão lógica porque essa é a semântica do RF-03 atual. |
| Estado anterior e posterior | Dados de negócio necessários para identificar o que mudou. Criação não tem estado anterior; edição conserva antes/depois; cancelamento registra ativa → cancelada. Excluir senhas, tokens e dados pessoais desnecessários. |

O histórico não será apagado nem editado por endpoints da aplicação. Não haverá evento recursivo para a própria inserção no histórico. Operações rejeitadas e consultas não produzem eventos de mutação; logs operacionais de erro são distintos desse registro.

Não introduzimos exclusão física de reservas ou bloqueios, pois RNF-02 a proíbe. A edição concreta é a alteração administrativa de motivo ou término de bloqueio definida no RF-09 dos POs. A implementação deve manter o bloqueio por data já usado em `app/dados.py`, validar o intervalo e preservar a proteção contra sobreposição e reservas incompatíveis. O encerramento deve preservar o registro; o estado `encerrado` deve seguir RF-09; reduzir o término não amplia o intervalo original. Não haverá edição direta de data ou horário de reserva. Cancelar e criar outra reserva produz dois eventos referentes a dois registros, sem fingir uma edição do registro original.

### Consulta

A API de histórico utiliza rotas e serviços para validar identidade, filtros e autorização e chama a consulta da camada de dados. O morador consulta somente eventos de reservas do seu apartamento; o administrador consulta eventos de todos os registros de negócio, conforme RF-11. A ordenação usa instante e identificador do evento. RF-11 define filtros e páginas de 20 com máximo de 100; RNF-06 define a carga e a meta mensurável da consulta. Os critérios foram executados em 02/12; resultados e limites estão em [resultados-historico.md](../resultados-historico.md).

## Status

**Aceito em 30/11/2026.** Registrei a aprovação da equipe nesta data. O registro não representa uma aprovação formal no GitHub nem retroage a uma data anterior. A decisão não foi alterada pela implementação de 02/12: módulo, tabela/migração, consulta e testes específicos agora existem; a revisão humana do código e a integração continuam etapas separadas.

## Consequências

- **Custo de escrita e armazenamento:** cada mutação confirmada passa a exigir pelo menos uma inserção adicional; registrar antes/depois aumenta o volume de dados ao longo do tempo. A estimativa deve considerar migração, índice de consulta e testes, não apenas uma função de log.
- **Custo de disponibilidade:** falha na gravação do histórico impede o commit da alteração de negócio. Aceitamos essa consequência para evitar sucesso sem rastreabilidade.
- **Risco de omissão:** centralizar o formato não intercepta automaticamente todas as mutações. Cada criação, edição e exclusão prevista na spec terá teste de integração que exige seu evento. Novas operações seguem a mesma regra.
- **Consistência:** reserva e evento ficam sujeitos ao mesmo commit/rollback. A proteção de unicidade diária permanece no PostgreSQL e deve ser testada junto do histórico.
- **Testabilidade:** serviços podem usar substitutos das operações de dados nos testes unitários, mas a garantia transacional exige teste real de integração com PostgreSQL.
- **Privacidade e acesso:** o evento não deve expor segredos nem permitir acesso entre apartamentos. A política de campos e de consulta precisa fazer parte dos critérios da spec, sem prometer captura indiscriminada de dados pessoais.
- **Limites:** scripts manuais que alterem o banco fora da aplicação não chamam o componente. Se o escopo passar a exigir auditoria também dessas intervenções, será necessária outra decisão sobre triggers e atribuição de identidade.
- **Cronograma:** a base e o histórico estão disponíveis nesta branch, com verificação técnica local concluída em 02/12 e integração ainda pendente. O encaixe na Sprint 2 e eventuais adiamentos são decisões do PO após estimativa com a equipe, não uma consequência automaticamente aprovada pelo ADR.

## Referências

- [Análise de impacto e cenários TH-01 a TH-12](../mudanca-historico.md).
- [Requisitos funcionais e não funcionais](../../specs/requisitos.md) e [RNF de arquitetura](../../specs/requisitos-arquitetura.md).
- [PostgreSQL - transações](https://www.postgresql.org/docs/current/tutorial-transactions.html): operações agrupadas em uma transação são confirmadas ou revertidas em conjunto; a aplicação precisa incluir a mutação e o evento nesse mesmo bloco.
- Exercício B02E05: análise de impacto, spec, ADR, estimativa e decisão sobre a sprint.

Atualização documental em 01/12/2026: RF-10 cobre também cadastros e bootstrap, excluindo segredos e dados pessoais desnecessários; RF-11 limita moradores aos eventos de suas reservas. O componente central usa uma lista explícita dos campos permitidos por entidade. Não serializar indiscriminadamente a linha do banco, mesmo que o retorno atual não contenha senha. A decisão central × espalhado e o custo transacional permanecem aceitos.
