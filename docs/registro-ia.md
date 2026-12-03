# Registro de uso de IA

| Data | Responsável pela solicitação | Tarefa | Ferramenta e decisão | Consumo |
| --- | --- | --- | --- | --- |
| 28/11/2026 | Lucas Betim | Implementar o backend básico das histórias HU-01 a HU-08, usando os exemplos pessoais de FastAPI como referência de estilo. | Codex apoiou código, testes e documentação. Foram mantidas funções em português, schemas e SQL direto, acrescentando persistência, autorização e proteção de concorrência. A aceitação e a integração na main dependem de revisão humana. | Não mensurado por tarefa; não foi utilizada cota do Copilot. |

O histórico de alterações não foi implementado nesta tarefa. O código da base foi verificado por testes automatizados locais; isso não substitui a revisão dos integrantes nem demonstra aprovação humana de um PR ainda não revisado.

## Atualização de arquitetura e revisão

Em 30/11/2026, usei Codex para concluir a contribuição arquitetural do B02E05 e revisar o PR #10 de Lucas Claro. O apoio abrangeu rastreabilidade até código/testes reais, atualização do ADR-002 para aceito conforme aprovação da equipe e parecer de correções necessárias no PR #10. Não houve aprovação retroativa de PR nem implementação do histórico. O consumo não foi mensurado por tarefa; não usei cota do Copilot.

## Consolidação em 01/12/2026

A pedido de Lucas Betim, usei Codex para consolidar os documentos na branch existente `feat/backend-base`, incorporar a base dos POs e os casos da Lavínia, completar RF-10/RF-11 e RNF-05/06, alinhar histórias/backlog/testes e preservar as correções do professor. A estimativa de 16 SP é proposta técnica, sem atribuir capacidade ou aprovação de sprint aos POs. Não implementei o histórico nem registrei aprovação humana em nome de outro integrante. Consumo por tarefa não mensurado; sem cota do Copilot.


## Registro do plano aceito - 01/12/2026

Confirmei nesta conversa que a equipe aceitou os 16 SP e que a mudança cabe na sprint atual. Em seguida, aprovei a divisão de tarefas e os prazos sugeridos. Usei Codex para registrar essa decisão no backlog/A5 e alinhar as referências documentais, na branch existente `feat/backend-base`. Não houve implementação do histórico, aprovação formal de PR ou registro de trabalho concluído pelos colegas nesta atualização. Consumo por tarefa não mensurado; sem cota do Copilot.


## Implementação e refatoração - 02/12/2026

**Pedido:** realizar a contribuição técnica de Lucas Betim para a entrega final: histórico, manutenção auditada, migração, testes e refatoração, mantendo a branch existente e o estilo simples do backend. Usei Codex, sem iniciar subagentes nem executar os dois papéis como se fossem revisores humanos.

| Saída/decisão | Aceitação ou correção e motivo |
| --- | --- |
| Componente central na camada de dados, mesma conexão da mutação | Aceitei: atende ADR-002 e evita sucesso sem evento. A falha real no INSERT é verificada em sete operações. |
| Copiar a linha completa para o evento ou gravar o evento depois do commit | Rejeitei como abordagem: copiaria segredos e permitiria perda de rastreabilidade. Implementei lista explícita de campos e commit conjunto; não afirmo que uma versão insegura foi integrada. |
| Filtro gerado incorretamente na primeira implementação de manutenção | Corrigi: o teste existente recebeu 201 em vez de 409. Separei os estados `ativa` da reserva e `ativo` do bloqueio; mantive o teste e seu resultado esperado. |
| Duplicação da consulta de manutenção em dois pontos | Refatorei para `obter_bloqueio_sobreposto`; 94 testes passaram antes e depois, sem adicionar dependência ou abstração genérica. |
| Autoria informada pelo cliente ou consulta de todos os eventos pelo morador | Não adotadas: autor vem da sessão, bootstrap tem origem explícita e o serviço restringe moradores aos eventos das próprias reservas. Testes verificam forjamento e acesso indevido. |
| Evidência de TDD e resultados | Registrei a falha 404 != 200 antes da implementação no commit eb3503f e o teste passando depois. Resultados reais em resultados-historico.md; não inventei revisão humana nem execução de SMTP externo. |

**Consumo aproximado verificável:** uma sessão de implementação, aproximadamente 13 minutos desde o primeiro teste até este registro, com cinco execuções locais do pytest (red, green e três verificações completas, incluindo a primeira com defeito). Isso descreve trabalho observado, não cobrança de tokens. A sessão não fornece consumo por tarefa em tokens/créditos; não atribuí um número fictício. Não usei cota do Copilot nem contratei créditos ou dependências adicionais. Foram usadas as dependências já instaladas.

**Responsabilidade e revisão:** eu, Lucas Betim, sou o responsável humano pela alteração; aceitação deste código pelo grupo ainda depende da revisão registrada no PR e da validação final de produto/qualidade. Esta execução automatizada não substitui a revisão dos integrantes.


## Simplificação didática - 02/12/2026

**Pedido:** aproximar a leitura dos exemplos pessoais de Lucas Betim, usando nomes didáticos e testar novamente. Usei Codex para expandir compreensões, lambda, expressões condicionais, geradores e passagem compacta de argumentos em quatro módulos existentes. Aceitei passos explícitos com `if`/`for` e nomes que descrevem o conteúdo das variáveis, mesmo aumentando o número de linhas. Mantive os mecanismos de segurança e consistência, pois removê-los mudaria os requisitos.

**Resultado:** 94 testes aprovados sem alterar seus critérios, lint/compilação aprovados e 13 chamadas HTTP reais verificadas. A revisão está em relatorio-smells.md e resultados-historico.md. Consumo observável: uma sessão de simplificação, uma execução local da suíte completa e um fluxo HTTP; tokens/créditos por tarefa não são informados pela sessão. Sem dependências novas, cota do Copilot, aprovação humana simulada ou merge na main.

## Correções de RF-04 e RF-05 - 02/12/2026

Usei Codex para corrigir o bloco e o número do apartamento na confirmação por e-mail e na consulta administrativa de reservas, conforme os requisitos existentes. Mantive SQL na camada de dados, autorização no serviço e envio no Adapter após commit. Passei o apartamento consultado pelo serviço ao Adapter e acrescentei `bloco`/`numero` somente ao modelo da resposta administrativa, preservando os contratos dos demais endpoints. Não troquei identificação por ID como se fosse equivalente ao bloco/número nem alterei a spec para acomodar o defeito.

Os testes verificam apartamentos A/101 e B/101, criação/cancelamento, conteúdo no SMTP simulado, filtro por data e recusa de morador na consulta administrativa. Os dois testes diretos do Adapter foram adaptados primeiro ao novo argumento; a execução inicial teve três falhas de assinatura antes da implementação. Depois da correção, passaram 26 testes unitários e, na execução completa, 97 testes, sem ignorados. Resultados e limites em [resultados-teste.md](resultados-teste.md).

Consumo observável: uma sessão de correção, uma execução inicial do Adapter, uma execução unitária e uma execução completa; sem dependências novas e sem envio real de e-mail. Tokens/créditos por tarefa não são informados pela sessão. Trabalhei na branch existente `feat/backend-base`, sem alterar a `main`, as branches das entregas anteriores ou a implantação na Vercel. A revisão humana e a decisão de integração ficam com a equipe.

## Conciliação documental do PR #13 - 02/12/2026

Eu, Lucas Betim, solicitei ao Codex a correção dos documentos na branch existente `Responsavel_qualidade-Lavinia`. Preservei a arquitetura, os casos do histórico e os resultados atuais da `main`, incluindo os 97 testes após RF-04/RF-05. Mantive a contribuição da Lavínia com o plano resumido, o plano detalhado e o registro documental de qualidade. Substituí o campo de commit indefinido por uma referência técnica identificada, sem atribuir a ela uma revisão de código ou data que não registrou.

O código, SQL, testes e dependências permanecem iguais à referência `142977f`; as verificações desta tarefa são documentais e a execução do CI deve ser conferida no commit atualizado do PR. Não usei o Neon, não enviei mensagens reais nem alterei a `main`, a Vercel ou `entrega-b02e05`. Consumo observável: uma sessão de conciliação e conferência de documentos/CI; tokens e créditos não são informados por tarefa. Não houve aprovação humana simulada.

## Complemento de produto e registro humano - 02/12/2026

Solicitei ao Codex a conclusão das verificações pendentes de produto, preservando a documentação de Gabriela e Lucas Claro. A validação complementar executou 25 chamadas HTTP locais com Uvicorn e PostgreSQL de teste: reserva/cancelamento/remarcação, A/101 e B/101, conteúdo de seis confirmações locais, agenda administrativa, criação/edição/encerramento de manutenção e histórico. Aceitei registrar os resultados locais e o envio SMTP externo ainda pendente, sem apresentar o teste como execução na Vercel nem declarar aceite integral de e-mail.

Confirmei também que revisei os últimos PRs; registrei esse relato com a data atual, sem criar aprovações retroativas. Para o PR #17, registrei conferência do autor, pois eu o abri e isso não substitui revisão independente. O complemento foi preparado na branch existente `Product-Owner-Gabriela`. Consumo observável: uma sessão de documentação e uma execução do fluxo HTTP; sem dependências novas, tokens/créditos mensurados ou envios reais de e-mail. O schema temporário e o servidor local foram encerrados ao concluir.

## Fechamento do PR #19 - 02/12/2026

Solicitei ao Codex a correção do PR de Rafael na branch existente `Scrum-Master-Schultz`, para minha revisão posterior. Conciliei README, guia de execução e backlog com a referência `main 6aee6bb`, preservando o código, os testes, os resultados de qualidade/produto e os registros humanos já integrados. Mantive a contribuição do Rafa sobre riscos e acrescentei as pendências concretas de revisão e de entrega.

Corrigi a contradição entre a tabela ITEM-QUAL-01 e a lista de tarefas, sem transformar a conferência do autor do PR #17 em revisão independente. Registrei os recursos de IA conhecidos e a ausência de autorização para novas compras, sem inventar valor de orçamento do grupo ou custo das assinaturas. A decisão de manter o e-mail sem provedor externo permanece explícita. A conferência de links e o CI do novo commit são verificações técnicas; não simulam minha aprovação do PR nem a aprovação de outro integrante. Consumo observável: uma sessão de conciliação documental; sem novas dependências, operações na API pública ou tokens/créditos mensurados.

## Registro da revisão do PR #19 - 02/12/2026

Confirmei a revisão e a aprovação do PR #19 e solicitei ao Codex atualizar o registro humano e o checklist após o merge ddc9270, cujo CI passou. Mantive explícita minha participação nas correções e distingui esse relato da aprovação formal no GitHub. A pendência de revisão independente do PR #17 e o envio no Classroom não foram marcados como concluídos. Atualização somente documental na branch existente do Rafa; sem alteração de código ou execução na API pública. Consumo por tarefa em tokens/créditos não informado pela sessão.
