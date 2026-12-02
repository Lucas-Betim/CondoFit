import json

from psycopg.types.json import Jsonb

# Lista explícita: nunca serializar uma linha inteira de usuário/sessão.
CAMPOS = {
    'apartamento': ('bloco', 'numero'),
    'usuario': ('apartamento_id', 'administrador'),
    'reserva': ('apartamento_id', 'data', 'hora_inicio', 'hora_fim', 'situacao'),
    'bloqueio': ('data', 'hora_inicio', 'hora_fim', 'motivo', 'situacao'),
}


def estado_publico(entidade, registro):
    campos = {campo: registro[campo] for campo in CAMPOS[entidade]}
    return json.loads(json.dumps(campos, default=lambda valor: valor.isoformat()))


def registrar(conexao, entidade, registro, autor_id, acao, anterior=None, origem='api'):
    posterior = estado_publico(entidade, registro)
    antes = estado_publico(entidade, anterior) if anterior is not None else None
    if antes == posterior:
        return
    conexao.execute(
        '''INSERT INTO historico
           (entidade, registro_id, apartamento_id, autor_id, acao, origem, anterior, posterior)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)''',
        (entidade, registro['id'], registro.get('apartamento_id'), autor_id, acao,
         origem, Jsonb(antes) if antes is not None else None, Jsonb(posterior)),
    )


def consultar(conexao, filtros, apartamento_id=None):
    condicoes, valores = [], []
    if apartamento_id is not None:
        condicoes.extend(["entidade = 'reserva'", 'apartamento_id = %s'])
        valores.append(apartamento_id)
    for campo in ('entidade', 'registro_id', 'acao', 'apartamento_id'):
        if filtros.get(campo) is not None:
            # Nomes vêm da lista fixa acima; somente valores vêm da requisição.
            condicoes.append(f'{campo} = %s')
            valores.append(filtros[campo])
    for campo, operador in (('inicio', '>='), ('fim', '<=')):
        if filtros.get(campo) is not None:
            condicoes.append(f'instante {operador} %s')
            valores.append(filtros[campo])
    where = ' AND '.join(condicoes) or 'TRUE'
    limite = filtros['limite']
    valores.extend([limite, (filtros['pagina'] - 1) * limite])
    return conexao.execute(
        f'''SELECT id, entidade, registro_id, autor_id, instante, acao, origem, anterior, posterior
            FROM historico WHERE {where} ORDER BY instante, id LIMIT %s OFFSET %s''',
        valores,
    ).fetchall()
