import psycopg
from psycopg.errors import UniqueViolation
from psycopg.rows import dict_row

from app import config
from app.erros import ErroNegocio


def conectar():
    if not config.DATABASE_URL:
        raise ErroNegocio(503, 'Configure DATABASE_URL antes de usar o banco')
    return psycopg.connect(config.DATABASE_URL, row_factory=dict_row, connect_timeout=5)


def iniciar_banco():
    sql = (config.RAIZ / 'tabelas.sql').read_text(encoding='utf-8')
    with conectar() as conexao:
        conexao.execute(sql)


def criar_apartamento(bloco, numero):
    try:
        with conectar() as conexao:
            return conexao.execute(
                'INSERT INTO apartamentos (bloco, numero) VALUES (%s, %s) RETURNING *',
                (bloco, numero),
            ).fetchone()
    except UniqueViolation:
        raise ErroNegocio(409, 'Apartamento já cadastrado nesse bloco') from None


def listar_apartamentos():
    with conectar() as conexao:
        return conexao.execute('SELECT * FROM apartamentos ORDER BY bloco, numero').fetchall()


def obter_apartamento(apartamento_id):
    with conectar() as conexao:
        return conexao.execute(
            'SELECT * FROM apartamentos WHERE id = %s', (apartamento_id,)
        ).fetchone()


def criar_usuario(nome, email, senha_hash, apartamento_id=None, administrador=False):
    try:
        with conectar() as conexao:
            return conexao.execute(
                '''INSERT INTO usuarios (nome, email, senha_hash, apartamento_id, administrador)
                   VALUES (%s, %s, %s, %s, %s)
                   RETURNING id, nome, email, apartamento_id, administrador''',
                (nome, email, senha_hash, apartamento_id, administrador),
            ).fetchone()
    except UniqueViolation:
        raise ErroNegocio(409, 'E-mail já cadastrado') from None


def obter_usuario_email(email):
    with conectar() as conexao:
        return conexao.execute('SELECT * FROM usuarios WHERE email = %s', (email,)).fetchone()


def criar_sessao(token_hash, usuario_id, expira_em):
    with conectar() as conexao:
        conexao.execute('DELETE FROM sessoes WHERE expira_em <= now()')
        conexao.execute(
            'INSERT INTO sessoes (token_hash, usuario_id, expira_em) VALUES (%s, %s, %s)',
            (token_hash, usuario_id, expira_em),
        )


def obter_usuario_token(token_hash):
    with conectar() as conexao:
        return conexao.execute(
            '''SELECT u.id, u.nome, u.email, u.apartamento_id, u.administrador
               FROM usuarios u JOIN sessoes s ON s.usuario_id = u.id
               WHERE s.token_hash = %s AND s.expira_em > now()''',
            (token_hash,),
        ).fetchone()


def encerrar_sessao(token_hash):
    with conectar() as conexao:
        conexao.execute('DELETE FROM sessoes WHERE token_hash = %s', (token_hash,))


def obter_reserva_ativa(apartamento_id, data):
    with conectar() as conexao:
        return conexao.execute(
            '''SELECT * FROM reservas
               WHERE apartamento_id = %s AND data = %s AND situacao = 'ativa' ''',
            (apartamento_id, data),
        ).fetchone()


def bloquear_dia(conexao, data):
    # ponytail: serializa mutações do dia; separar bloqueios se a carga exigir.
    conexao.execute('SELECT pg_advisory_xact_lock(28, %s)', (data.toordinal(),))


def criar_reserva(usuario_id, apartamento_id, data, inicio, fim):
    try:
        with conectar() as conexao:
            bloquear_dia(conexao, data)
            bloqueio = conexao.execute(
                '''SELECT id FROM bloqueios
                   WHERE data = %s AND hora_inicio < %s AND hora_fim > %s''',
                (data, fim, inicio),
            ).fetchone()
            if bloqueio:
                raise ErroNegocio(409, 'Horário bloqueado para manutenção')
            return conexao.execute(
                '''INSERT INTO reservas (morador_id, apartamento_id, data, hora_inicio, hora_fim)
                   VALUES (%s, %s, %s, %s, %s) RETURNING *''',
                (usuario_id, apartamento_id, data, inicio, fim),
            ).fetchone()
    except UniqueViolation as erro:
        if erro.diag.constraint_name == 'uma_reserva_ativa_por_dia':
            raise ErroNegocio(409, 'Apartamento já possui reserva ativa nessa data') from None
        raise


def obter_reserva(reserva_id):
    with conectar() as conexao:
        return conexao.execute('SELECT * FROM reservas WHERE id = %s', (reserva_id,)).fetchone()


def cancelar_reserva(reserva_id, apartamento_id):
    with conectar() as conexao:
        reserva = conexao.execute(
            'SELECT data FROM reservas WHERE id = %s AND apartamento_id = %s',
            (reserva_id, apartamento_id),
        ).fetchone()
        if not reserva:
            return None
        bloquear_dia(conexao, reserva['data'])
        return conexao.execute(
            '''UPDATE reservas SET situacao = 'cancelada'
               WHERE id = %s AND apartamento_id = %s AND situacao = 'ativa' RETURNING *''',
            (reserva_id, apartamento_id),
        ).fetchone()


def listar_reservas_apartamento(apartamento_id):
    with conectar() as conexao:
        return conexao.execute(
            'SELECT * FROM reservas WHERE apartamento_id = %s ORDER BY data, hora_inicio, id',
            (apartamento_id,),
        ).fetchall()


def listar_reservas_data(data):
    with conectar() as conexao:
        return conexao.execute(
            'SELECT * FROM reservas WHERE data = %s ORDER BY hora_inicio, id', (data,)
        ).fetchall()


def listar_bloqueios(data):
    with conectar() as conexao:
        return conexao.execute(
            'SELECT * FROM bloqueios WHERE data = %s ORDER BY hora_inicio, id', (data,)
        ).fetchall()


def criar_bloqueio(data, inicio, fim, motivo, usuario_id):
    with conectar() as conexao:
        bloquear_dia(conexao, data)
        reserva = conexao.execute(
            '''SELECT id FROM reservas WHERE data = %s AND situacao = 'ativa'
               AND hora_inicio < %s AND hora_fim > %s''', (data, fim, inicio)
        ).fetchone()
        if reserva:
            raise ErroNegocio(409, 'Existem reservas ativas no período; nenhuma foi cancelada')
        bloqueio = conexao.execute(
            '''SELECT id FROM bloqueios WHERE data = %s
               AND hora_inicio < %s AND hora_fim > %s''', (data, fim, inicio)
        ).fetchone()
        if bloqueio:
            raise ErroNegocio(409, 'O período já possui bloqueio de manutenção')
        return conexao.execute(
            '''INSERT INTO bloqueios (data, hora_inicio, hora_fim, motivo, criado_por)
               VALUES (%s, %s, %s, %s, %s) RETURNING *''',
            (data, inicio, fim, motivo, usuario_id),
        ).fetchone()
