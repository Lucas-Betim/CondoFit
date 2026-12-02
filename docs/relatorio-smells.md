# Refatoração do código gerado com apoio de IA

Autor: Lucas Betim. Data: 02/12/2026. Refatorei o código com apoio do Codex. A revisão humana do PR permanece necessária.

## Problema identificado

Em `app/dados.py`, a consulta de sobreposição de manutenção estava repetida em `criar_reserva` e `criar_bloqueio`. Esse código foi gerado durante a implementação assistida. Duplicar o nome da tabela, a situação ativa e os limites do intervalo facilita corrigir um ponto e esquecer outro.

Durante a primeira verificação completa desta implementação, uma alteração incorreta do agente colocou `situacao = 'ativo'` na consulta de reservas, que usa `ativa`, e não filtrou bloqueios encerrados no ponto certo. O teste existente `test_bloqueio_com_reserva_avisa_e_nao_cancela_nada` detectou o problema: recebeu 201 onde esperava 409. Essa saída foi corrigida; não alterei o resultado esperado nem desativei o teste.

## Antes da refatoração

Após corrigir o defeito, as duas operações ainda repetiam a seleção de bloqueios ativos que cruzam o intervalo. A implementação anterior está no commit [fd30fa0](https://github.com/Lucas-Betim/CondoFit/commit/fd30fa0).

```python
# Em criar_reserva e novamente em criar_bloqueio:
bloqueio = conexao.execute(
    """SELECT id FROM bloqueios WHERE data = %s AND situacao = 'ativo'
       AND hora_inicio < %s AND hora_fim > %s""", (data, fim, inicio)
).fetchone()
```

## Depois da refatoração

Extraí a consulta comum para `obter_bloqueio_sobreposto(conexao, data, inicio, fim)`, no mesmo módulo. As duas operações chamam a função com a conexão da transação atual. Ela procura apenas um conflito, sem abrir outra conexão ou confirmar a transação.

```python
def obter_bloqueio_sobreposto(conexao, data, inicio, fim):
    return conexao.execute(
        """SELECT id FROM bloqueios WHERE data = %s AND situacao = 'ativo'
           AND hora_inicio < %s AND hora_fim > %s LIMIT 1""", (data, fim, inicio)
    ).fetchone()

# Nos dois pontos:
bloqueio = obter_bloqueio_sobreposto(conexao, data, inicio, fim)
```

Os limites continuam tratando intervalos como início inclusivo e fim exclusivo: um bloqueio que termina às 11h não impede uma reserva iniciada às 11h. O índice diário, o bloqueio transacional por data e o registro central do histórico foram preservados. Não introduzi classe, fábrica, serviço externo ou dependência para eliminar essa duplicação.

## Verificação real

| Momento | Resultado local em 02/12/2026 |
| --- | --- |
| Após corrigir o defeito e antes de extrair a consulta | 94 testes aprovados, zero ignorados; relatório JUnit com 63.76 s. |
| Depois da refatoração | 94 testes aprovados, zero ignorados; relatório JUnit com 64.67 s. |

A suíte inclui conflito de manutenção com reserva, limites sem sobreposição, liberação após redução/encerramento e concorrência entre manutenção e reserva. O teste que detectou o erro continua intacto. Os detalhes de execução estão em [resultados-historico.md](resultados-historico.md). Passar nos testes não substitui a revisão por outro integrante.
