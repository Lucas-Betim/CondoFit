# Registro de Uso de Inteligência Artificial — CondoFit

## 1. Organização dos Agentes Codex (E10)

O projeto utiliza o Codex como assistente de desenvolvimento. As instruções gerais estão em `AGENTS.md`, e os agentes implementador e revisor possuem configurações próprias em TOML.

| Entregável | Arquivo |
| --- | --- |
| Instruções gerais e regra arquitetural | [AGENTS.md](../AGENTS.md) |
| Agente implementador | [implementador.toml](../.codex/agents/implementador.toml) |
| Agente revisor | [revisor.toml](../.codex/agents/revisor.toml) |
| Responsabilidade pelo código integrado | Seção "Critério de conclusão e responsabilidade" do [AGENTS.md](../AGENTS.md) |
| Decisão arquitetural | [ADR-001](adr/ADR-001-arquitetura.md) |

A arquitetura e as regras de responsabilidade estão aprovadas desde 16/11/2026.

## 2. Uso Previsto de IA por Área do Projeto *(Atualização — Apoio ao PO)*

Além da configuração dos agentes de código, a equipe prevê o uso controlado de ferramentas de Inteligência Artificial (Codex, Gemini e ChatGPT) nas seguintes frentes:

| Frente de Trabalho | Ferramentas Previstas | Uso Previsto | Limites e Validação Humana Obrigatória |
| :--- | :--- | :--- | :--- |
| **Produto e Especificação (PO / Apoio ao PO)** | Gemini / ChatGPT / Codex | Consolidação cruzada de requisitos históricos, detecção de lacunas/ambiguidades, estruturação de critérios de aceitação e organização de propostas de backlog. | A IA não toma decisões de negócio, não define prioridades e não inventa requisitos. Toda decisão é validada e aprovada pela PO (Gabriela Slonik da Silva). |
| **Implementação Backend (FastAPI / PostgreSQL)** | Codex (`implementador.toml`) | Geração assistida de rotas, schemas Pydantic, serviços de domínio e consultas SQL a partir de histórias aprovadas. | Execução restrita a uma história aprovada por vez; proibido fazer commit, push ou merge automático. |
| **Revisão Técnica e Qualidade (PR Review)** | Codex (`revisor.toml`) | Análise estática de diffs de Pull Requests, verificação de aderência ao `ADR-001` e identificação de riscos de concorrência ou regressão. | O agente revisor não edita arquivos nem aprova PRs; a aprovação e o merge são exclusivamente humanos. |
| **Testes Automatizados** | Codex / Gemini | Apoio na elaboração de cenários de teste unitários (com mocks/stubs) e testes de concorrência para validar o limite diário por apartamento (`RNF-ARQ-02`). | A execução real da suíte de testes e a validação das evidências são verificadas pela responsável de qualidade (Lavínia) e pelo autor do PR. |

## 3. Fluxo de Trabalho com Agentes de Código

1. Fornecer a história aprovada, seus RF/RNF, os critérios de aceitação e os limites da tarefa.
2. O implementador trabalha em uma história, verifica os critérios e informa os resultados reais.
3. O revisor analisa o diff e as evidências, apontando desvios sem alterar arquivos.
4. O revisor humano do PR avalia o parecer, solicita correções e decide sobre a integração. O agente não faz merge.

## 4. Registro, Governança e Responsabilidade

- Todo uso de IA deve ser registrado na descrição do Pull Request correspondente e neste documento.
- Agentes de IA não fazem `commit`, `push` ou `merge`.
- Antes de integrar qualquer alteração, o autor humano deve revisar o código/documentação e ser capaz de explicar seu funcionamento sem auxílio de IA, assumindo integralmente a responsabilidade pelo que foi integrado (`AGENTS.md`).

## Referências técnicas

- [Instruções do projeto com AGENTS.md](https://developers.openai.com/codex/guides/agents-md)
- [Agentes personalizados do Codex](https://developers.openai.com/codex/multi-agent)
