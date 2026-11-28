# ADR-002 - Registro central de alterações

Data: **28/11/2026**. Autor: Lucas Betim Nobre de Oliveira - Arquiteto técnico. Elaborei esta proposta com apoio de IA (Codex).

## Contexto

A mudança surpresa exige registrar quem, quando e o que mudou em cada criação, edição e exclusão, permitindo consulta posterior. A base do CondoFit define reservas, cancelamento como exclusão lógica, identificação por apartamento e bloqueios de manutenção; possui somente documentação, sem backend, migrações ou testes executáveis publicados na data desta análise.

O [ADR-001](ADR-001-arquitetura.md) adota monólito Python/FastAPI/PostgreSQL em camadas. A [análise de impacto](../mudanca-historico.md) identifica nove requisitos existentes afetados e a ausência de rastreabilidade até código e testes reais. As operações concretas de edição e a abrangência dos cadastros ainda precisam ser formalizadas pelos POs na spec.

O requisito que mais pesa nesta decisão é **RNF-02 - integridade histórica**: o histórico deve ser preservado e não pode depender de formatos diferentes ou de uma gravação desacoplada que falhe depois da operação. **RNF-ARQ-01** também orienta a separação para testes; **RNF-ARQ-02** continua exigindo consistência do limite diário em concorrência.

### Alternativas: central × espalhado

| Alternativa | Benefício | Custo e risco |
| --- | --- | --- |
| Componente central de registro, chamado pelas mutações na transação | Um formato de evento, uma política de dados e um ponto para inserir e consultar. Facilita testar o contrato e alterar seu formato. | Cada mutação ainda precisa chamar o componente. Existe risco de esquecer uma chamada; a cobertura exige testes de integração de todas as operações, não apenas do módulo central. |
| Código de histórico repetido em cada operação | A lógica fica perto da operação e pode ser escrita sem um módulo compartilhado. | Duplica regras de autor, instante, conteúdo e persistência; aumenta o risco de formatos divergentes, omissões e correções repetidas. |

Não adotamos triggers nesta proposta: a base ainda não tem operações reais e a atribuição do usuário da aplicação exigiria contexto adicional no banco. A solução abaixo se aplica às operações de negócio da aplicação; alterações manuais no banco fora desse fluxo são um risco operacional, não uma cobertura que esta proposta promete.

## Decisão

Proponho um componente central simples, `app/historico.py`, pertencente à camada de dados. Ele fornece operações de registro e consulta, sem classes genéricas, serviço externo, fila ou conexão independente. Esse caminho é planejado e ainda não existe.

O serviço coordena a autorização e o caso de uso; a camada de dados controla uma transação PostgreSQL, altera o objeto de negócio, chama o registro central com a mesma conexão e só então confirma. Se a escrita do histórico falhar, a operação inteira é revertida. O envio de e-mail continua depois do commit.

### Contrato de evento proposto

| Campo | Responsabilidade |
| --- | --- |
| Identificador do evento | Identificação única e critério de desempate na ordenação. |
| Tipo e identificador do item | Indicar o objeto de negócio alterado, sem depender de uma exclusão em cascata para manter a referência histórica. |
| Autor | Identificador da identidade validada da operação; não confiar em um autor arbitrário enviado no corpo da requisição. |
| Instante | Data e hora geradas pelo servidor, armazenadas com informação de fuso; usar UTC na persistência. |
| Ação | Criação, edição ou exclusão lógica. O cancelamento de reserva é registrado como exclusão lógica porque essa é a semântica do RF-03 atual. |
| Estado anterior e posterior | Dados de negócio necessários para identificar o que mudou. Criação não tem estado anterior; edição conserva antes/depois; cancelamento registra ativa → cancelada. Excluir senhas, tokens e dados pessoais desnecessários. |

O histórico não será apagado nem editado por endpoints da aplicação. Não haverá evento recursivo para a própria inserção no histórico. Operações rejeitadas e consultas não produzem eventos de mutação; logs operacionais de erro são distintos desse registro.

Não introduzimos exclusão física de reservas ou bloqueios, pois RNF-02 a proíbe. Para cobrir edição, os POs devem definir uma operação concreta, como alterar um campo de bloqueio, e seus critérios. Registrar cancelamento como exclusão lógica não é argumento para afirmar que uma edição ainda inexistente já está coberta.

### Consulta proposta

A API de histórico utiliza rotas e serviços para validar identidade, filtros e autorização e chama a consulta da camada de dados. O morador consulta somente eventos do seu apartamento; o escopo administrativo é definido na spec. A ordenação usa instante e identificador do evento. A seleção e a limitação de resultados devem evitar retorno irrestrito; o contrato e as metas mensuráveis da consulta pertencem à spec atualizada.

## Status

**Proposto.** A decisão está pronta para revisão técnica pelo grupo. Não há implementação, migração aplicada, teste executado ou aprovação de grupo presumida neste registro.

## Consequências

- **Custo de escrita e armazenamento:** cada mutação confirmada passa a exigir pelo menos uma inserção adicional; registrar antes/depois aumenta o volume de dados ao longo do tempo. A estimativa deve considerar migração, índice de consulta e testes, não apenas uma função de log.
- **Custo de disponibilidade:** falha na gravação do histórico impede o commit da alteração de negócio. Aceitamos essa consequência na proposta para evitar sucesso sem rastreabilidade; ela precisa ser considerada na avaliação da equipe.
- **Risco de omissão:** centralizar o formato não intercepta automaticamente todas as mutações. Cada criação, edição e exclusão prevista na spec terá teste de integração que exige seu evento. Novas operações seguem a mesma regra.
- **Consistência:** reserva e evento ficam sujeitos ao mesmo commit/rollback. A proteção de unicidade diária permanece no PostgreSQL e deve ser testada junto do histórico.
- **Testabilidade:** serviços podem usar substitutos das operações de dados nos testes unitários, mas a garantia transacional exige teste real de integração com PostgreSQL.
- **Privacidade e acesso:** o evento não deve expor segredos nem permitir acesso entre apartamentos. A política de campos e de consulta precisa fazer parte dos critérios da spec, sem prometer captura indiscriminada de dados pessoais.
- **Limites:** scripts manuais que alterem o banco fora da aplicação não chamam o componente. Se o escopo passar a exigir auditoria também dessas intervenções, será necessária outra decisão sobre triggers e atribuição de identidade.
- **Cronograma:** o histórico depende da base funcional ainda inexistente no repositório. O encaixe na Sprint 2 e eventuais adiamentos são decisões do PO após estimativa com a equipe, não uma consequência automaticamente aprovada pelo ADR.

## Referências

- [Análise de impacto e cenários TH-01 a TH-10](../mudanca-historico.md).
- [Requisitos funcionais e não funcionais](../../specs/requisitos.md) e [RNF de arquitetura](../../specs/requisitos-arquitetura.md).
- [PostgreSQL - transações](https://www.postgresql.org/docs/current/tutorial-transactions.html): operações agrupadas em uma transação são confirmadas ou revertidas em conjunto; a aplicação precisa incluir a mutação e o evento nesse mesmo bloco.
- Exercício B02E05: análise de impacto, spec, ADR, estimativa e decisão sobre a sprint.
