import json

from psycopg.types.json import Jsonb

# Lista explícita: nunca serializar uma linha inteira de usuário/sessão.
CAMPOS_PERMITIDOS_NO_HISTORICO = {
    'apartamento': ('bloco', 'numero'),
    'usuario': ('apartamento_id', 'administrador'),
    'reserva': ('apartamento_id', 'data', 'hora_inicio', 'hora_fim', 'situacao'),
    'bloqueio': ('data', 'hora_inicio', 'hora_fim', 'motivo', 'situacao'),
}


def converter_data_ou_hora_para_texto(valor):
    return valor.isoformat()


def estado_publico(entidade, registro):
    dados_permitidos = {}
    nomes_dos_campos = CAMPOS_PERMITIDOS_NO_HISTORICO[entidade]

    for nome_do_campo in nomes_dos_campos:
        dados_permitidos[nome_do_campo] = registro[nome_do_campo]

    # O JSON transforma datas e horas em texto, sem incluir outros campos da linha.
    dados_em_json = json.dumps(dados_permitidos, default=converter_data_ou_hora_para_texto)
    return json.loads(dados_em_json)


def registrar(conexao, entidade, registro, autor_id, acao, anterior=None, origem='api'):
    estado_atual = estado_publico(entidade, registro)
    estado_anterior = None
    estado_anterior_em_json = None

    if anterior is not None:
        estado_anterior = estado_publico(entidade, anterior)
        estado_anterior_em_json = Jsonb(estado_anterior)

    if estado_anterior == estado_atual:
        return

    estado_atual_em_json = Jsonb(estado_atual)
    id_do_registro = registro['id']
    apartamento_do_registro = registro.get('apartamento_id')

    # Usa a conexão recebida: evento e alteração serão confirmados juntos.
    conexao.execute(
        '''INSERT INTO historico
           (entidade, registro_id, apartamento_id, autor_id, acao, origem, anterior, posterior)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)''',
        (entidade, id_do_registro, apartamento_do_registro, autor_id, acao,
         origem, estado_anterior_em_json, estado_atual_em_json),
    )


def consultar(conexao, filtros, apartamento_id=None):
    condicoes_da_consulta = []
    parametros_da_consulta = []

    if apartamento_id is not None:
        # Esta restrição vem do usuário autenticado, não de um filtro livre.
        condicoes_da_consulta.append("entidade = 'reserva'")
        condicoes_da_consulta.append('apartamento_id = %s')
        parametros_da_consulta.append(apartamento_id)

    campos_que_aceitam_filtro = ('entidade', 'registro_id', 'acao', 'apartamento_id')
    for nome_do_campo in campos_que_aceitam_filtro:
        valor_do_filtro = filtros.get(nome_do_campo)
        if valor_do_filtro is not None:
            # Só os nomes fixos acima entram no SQL; valores usam parâmetros.
            condicoes_da_consulta.append(f'{nome_do_campo} = %s')
            parametros_da_consulta.append(valor_do_filtro)

    instante_inicial = filtros.get('inicio')
    if instante_inicial is not None:
        condicoes_da_consulta.append('instante >= %s')
        parametros_da_consulta.append(instante_inicial)

    instante_final = filtros.get('fim')
    if instante_final is not None:
        condicoes_da_consulta.append('instante <= %s')
        parametros_da_consulta.append(instante_final)

    if condicoes_da_consulta:
        trecho_das_condicoes = ' AND '.join(condicoes_da_consulta)
    else:
        trecho_das_condicoes = 'TRUE'

    quantidade_por_pagina = filtros['limite']
    numero_da_pagina = filtros['pagina']
    quantidade_a_pular = (numero_da_pagina - 1) * quantidade_por_pagina
    parametros_da_consulta.append(quantidade_por_pagina)
    parametros_da_consulta.append(quantidade_a_pular)

    return conexao.execute(
        f'''SELECT id, entidade, registro_id, autor_id, instante, acao, origem, anterior, posterior
            FROM historico WHERE {trecho_das_condicoes}
            ORDER BY instante, id LIMIT %s OFFSET %s''',
        parametros_da_consulta,
    ).fetchall()
