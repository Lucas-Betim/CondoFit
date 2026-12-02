# CondoFit

Projeto final de Engenharia de Software.

## Executar o backend

O backend, o histórico de alterações e a edição/encerramento de manutenção estão implementados e integrados à `main`. Veja o [passo a passo de instalação, banco, administrador e uso da API](docs/executar-backend.md). O PR #12 integrou o histórico; o PR #17 acrescentou bloco e número do apartamento no e-mail e na consulta administrativa.

## Documentação

- [Plano de Testes](docs/plano-de-teste.md)
- [Backlog do Projeto](specs/backlog.md)
- [Registro de revisão humana da entrega](docs/registro-revisao-humana.md)

## Equipe

| Nome completo | GitHub | Papel | Perfil |
|---------------|--------|-------|--------|
| Gabriela Slonik da Silva | @Gabriela-SS | Product Owner | Convive com o problema do condomínio e conhece as necessidades dos moradores |
| Lucas Claro de Melo Almeida | @lucasclaro267 | Product Owner | Já conviveu com um problema semelhante e conhece as dificuldades enfrentadas pelos moradores |
| Rafael Schultz Drzevieski | @Schultz126 | Scrum Master | Facilita o processo, acompanha os prazos e organiza a entrega |
| Lucas Betim Nobre de Oliveira | @Lucas-Betim | Arquiteto técnico | Familiaridade com agentes de IA e banco de dados; assinatura Plus do Codex |
| Lavínia Borges da Silva | @Lavinia-tech | Qualidade / testes | Responsável pelos critérios de aceitação, pelos testes e pela revisão da qualidade |

### Justificativa dos papéis

- **Product Owner:** Gabriela convive com as consequências do problema e confirma a ordem final do backlog. Lucas Claro contribui na definição, organização e priorização dos requisitos.
- **Scrum Master:** Facilita o processo do grupo e remove obstáculos, mantendo as entregas e o índice organizados.
- **Arquiteto técnico:** Lucas Betim é o membro mais familiarizado com agentes de IA e banco de dados e tem assinatura Plus do Codex, o que o torna a melhor escolha para as decisões técnicas críticas.
- **Qualidade e testes:** Cuida de que os critérios de aceitação sejam verificáveis e de que os testes validem as regras de reserva e cancelamento.

## Aprovação, integração e responsabilidade

| Pergunta | Regra |
|----------|-------|
| **Quem aprova?** | Um integrante da equipe que **não seja o autor** do PR. Para mudanças em arquitetura ou ADR, a aprovação inclui o arquiteto técnico (Lucas Betim). Para mudanças em requisitos, histórias ou backlog, inclui o Product Owner (Gabriela). |
| **Quem integra?** | O **autor do PR** faz o merge na `main`, somente depois da aprovação e com o CI passando. |
| **Quem responde pelo código integrado?** | O **autor humano do PR**, mesmo que o código tenha sido gerado com ajuda de IA. O revisor responde pela qualidade da sua revisão. |

Agentes de IA (Codex) não aprovam, não integram e não respondem por código: eles não fazem commit, push nem merge, e todo código gerado passa por revisão humana antes de entrar.

Antes de integrar, o autor deve conseguir explicar a mudança e os testes sem ajuda de IA.

### Cobertura das habilidades

O grupo cobre as quatro frentes: negociar com o cliente (Gabriela e Lucas Claro), programar e decidir a arquitetura (Lucas Betim), testar (Lavínia) e documentar (Rafael).

## Tema e escopo

- **Para quem:** moradores do condomínio (reservam) e a administração (consulta a agenda).
- **Problema:** sem um controle, vários moradores do mesmo apartamento ocupam a academia no mesmo dia e a agenda é feita de forma manual e desencontrada.
- **O que não entra:** frontend, pagamento, controle de acesso físico e integração com calendário externo.

**Linguagem:** Python (FastAPI).

## Definição de Pronto

Uma funcionalidade será considerada pronta quando atender a todos os seguintes critérios:

1. Todos os critérios de aceitação da história correspondente foram atendidos.
2. Os testes automatizados relacionados à funcionalidade foram executados e aprovados.
3. O código passou pelas verificações de lint e build no CI.
4. O Pull Request foi revisado e aprovado por pelo menos um integrante diferente do autor.
5. A implementação respeita a arquitetura e os padrões definidos no ADR.
6. A documentação, as especificações e os testes relacionados à funcionalidade foram atualizados, quando necessário.
7. O uso de ferramentas de IA durante o desenvolvimento foi registrado no documento de registro de uso de IA e, quando aplicável, na descrição do Pull Request.

## Mudança surpresa - histórico de alterações

- [Análise de impacto com arquivos e testes reais](docs/mudanca-historico.md).
- [ADR-002 aceito em 30/11/2026](docs/adr/ADR-002-historico-alteracoes.md).
- [Parecer técnico sobre o PR #10](docs/revisao-pr-10.md).

A decisão arquitetural está aceita. Registro/consulta de eventos e edição/encerramento de manutenção foram implementados e integrados em 02/12. Consulte os [resultados técnicos e o TDD](docs/resultados-historico.md) e o [relatório da refatoração](docs/relatorio-smells.md).

A consolidação documental de 01/12 preserva as contribuições de produto e qualidade: [RF-10/RF-11 e RNF-05/06](specs/requisitos.md), [catálogo único](specs/historias.md), [backlog com proposta técnica de esforço](specs/backlog.md) e [casos de teste do histórico](docs/casos-de-testes-historico.md). O plano de 16 SP, responsáveis e prazos está registrado no backlog conforme confirmação de Lucas Betim em 01/12. Implementação e verificação técnica local concluídas em 02/12.

## Status da integração
O backend e o histórico foram integrados pelo PR #12. As correções de RF-04/RF-05 entraram pelo PR #17; os documentos de qualidade, pelo PR #13; e o complemento de produto e das revisões informadas, pelo PR #18. A referência da `main` usada neste fechamento é `6aee6bb`, com CI aprovado e suíte de 97 testes.

A integração não substitui a revisão humana. A conferência de qualidade está em [registro-revisao-qualidade.md](docs/registro-revisao-qualidade.md) e a validação complementar de produto está no [relatório de testes](docs/Relatório-Testes.md). O [registro de revisão humana](docs/registro-revisao-humana.md) distingue revisões informadas de conferência do próprio autor: o PR #17 ainda precisa de registro independente. O [backlog](specs/backlog.md) mantém as pendências de fechamento.

O envio de e-mail permanece em modo de arquivo ou SMTP configurável. Não foi configurado nem validado um provedor externo para esta entrega; o RF-04 não tem entrega real ao destinatário demonstrada. Essa limitação é mantida nos relatórios, sem alterar o requisito para considerá-lo integralmente atendido.
