import psycopg
from psycopg.errors import UniqueViolation
from psycopg.rows import dict_row

from app import config, historico
from app.erros import ErroNegocio


def conectar():
    if not config.DATABASE_URL:
        raise ErroNegocio(503, 'Configure DATABASE_URL antes de usar o banco')
    return psycopg.connect(config.DATABASE_URL, row_factory=dict_row, connect_timeout=5)


def iniciar_banco():
    sql = (config.RAIZ / 'tabelas.sql').read_text(encoding='utf-8')
    with conectar() as conexao:
        conexao.execute(sql)
        for migracao in sorted((config.RAIZ / 'migrations').glob('*.sql')):
            conexao.execute(migracao.read_text(encoding='utf-8'))


def criar_apartamento(bloco, numero, autor_id):
    try:
        with conectar() as conexao:
            apartamento = conexao.execute(
                'INSERT INTO apartamentos (bloco, numero) VALUES (%s, %s) RETURNING *',
                (bloco, numero),
            ).fetchone()
            historico.registrar(conexao, 'apartamento', apartamento, autor_id, 'CRIACAO')
            return apartamento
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


def criar_usuario(nome, email, senha_hash, apartamento_id=None, administrador=False,
                  *, autor_id=None, origem='api'):
    if autor_id is None and not (administrador and origem == 'bootstrap_local'):
        raise ValueError('Informe o autor validado do cadastro')
    try:
        with conectar() as conexao:
            usuario = conexao.execute(
                '''INSERT INTO usuarios (nome, email, senha_hash, apartamento_id, administrador)
                   VALUES (%s, %s, %s, %s, %s)
                   RETURNING id, nome, email, apartamento_id, administrador''',
                (nome, email, senha_hash, apartamento_id, administrador),
            ).fetchone()
            autor_do_cadastro = autor_id
            if autor_do_cadastro is None:
                autor_do_cadastro = usuario['id']
            historico.registrar(conexao, 'usuario', usuario, autor_do_cadastro,
                               'CRIACAO', origem=origem)
            return usuario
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


def obter_bloqueio_sobreposto(conexao, data, inicio, fim):
    return conexao.execute(
        '''SELECT id FROM bloqueios WHERE data = %s AND situacao = 'ativo'
           AND hora_inicio < %s AND hora_fim > %s LIMIT 1''', (data, fim, inicio)
    ).fetchone()


def criar_reserva(usuario_id, apartamento_id, data, inicio, fim):
    try:
        with conectar() as conexao:
            bloquear_dia(conexao, data)
            bloqueio = obter_bloqueio_sobreposto(conexao, data, inicio, fim)
            if bloqueio:
                raise ErroNegocio(409, 'Horário bloqueado para manutenção')
            reserva = conexao.execute(
                '''INSERT INTO reservas (morador_id, apartamento_id, data, hora_inicio, hora_fim)
                   VALUES (%s, %s, %s, %s, %s) RETURNING *''',
                (usuario_id, apartamento_id, data, inicio, fim),
            ).fetchone()
            historico.registrar(conexao, 'reserva', reserva, usuario_id, 'CRIACAO')
            return reserva
    except UniqueViolation as erro:
        if erro.diag.constraint_name == 'uma_reserva_ativa_por_dia':
            raise ErroNegocio(409, 'Apartamento já possui reserva ativa nessa data') from None
        raise


def obter_reserva(reserva_id):
    with conectar() as conexao:
        return conexao.execute('SELECT * FROM reservas WHERE id = %s', (reserva_id,)).fetchone()


def cancelar_reserva(reserva_id, apartamento_id, autor_id):
    with conectar() as conexao:
        reserva = conexao.execute(
            'SELECT data FROM reservas WHERE id = %s AND apartamento_id = %s',
            (reserva_id, apartamento_id),
        ).fetchone()
        if not reserva:
            return None
        bloquear_dia(conexao, reserva['data'])
        anterior = conexao.execute(
            '''SELECT * FROM reservas WHERE id = %s AND apartamento_id = %s
               AND situacao = 'ativa' AND data + hora_inicio > timezone(%s, clock_timestamp())
               FOR UPDATE''', (reserva_id, apartamento_id, config.FUSO.key),
        ).fetchone()
        if not anterior:
            return None
        cancelada = conexao.execute(
            '''UPDATE reservas SET situacao = 'cancelada'
               WHERE id = %s AND apartamento_id = %s AND situacao = 'ativa' RETURNING *''',
            (reserva_id, apartamento_id),
        ).fetchone()
        historico.registrar(conexao, 'reserva', cancelada, autor_id,
                           'EXCLUSAO_LOGICA', anterior)
        return cancelada


def listar_reservas_apartamento(apartamento_id):
    with conectar() as conexao:
        return conexao.execute(
            'SELECT * FROM reservas WHERE apartamento_id = %s ORDER BY data, hora_inicio, id',
            (apartamento_id,),
        ).fetchall()


def listar_reservas_data(data):
    with conectar() as conexao:
        return conexao.execute(
            '''SELECT reservas.*, apartamentos.bloco, apartamentos.numero
               FROM reservas
               JOIN apartamentos ON apartamentos.id = reservas.apartamento_id
               WHERE reservas.data = %s ORDER BY reservas.hora_inicio, reservas.id''',
            (data,),
        ).fetchall()


def listar_bloqueios(data, somente_ativos=False):
    with conectar() as conexao:
        return conexao.execute(
            '''SELECT * FROM bloqueios WHERE data = %s
               AND (NOT %s OR situacao = 'ativo') ORDER BY hora_inicio, id''',
            (data, somente_ativos),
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
        bloqueio = obter_bloqueio_sobreposto(conexao, data, inicio, fim)
        if bloqueio:
            raise ErroNegocio(409, 'O período já possui bloqueio de manutenção')
        bloqueio = conexao.execute(
            '''INSERT INTO bloqueios (data, hora_inicio, hora_fim, motivo, criado_por)
               VALUES (%s, %s, %s, %s, %s) RETURNING *''',
            (data, inicio, fim, motivo, usuario_id),
        ).fetchone()
        historico.registrar(conexao, 'bloqueio', bloqueio, usuario_id, 'CRIACAO')
        return bloqueio


def obter_bloqueio(bloqueio_id):
    with conectar() as conexao:
        return conexao.execute('SELECT * FROM bloqueios WHERE id = %s',
                               (bloqueio_id,)).fetchone()


def alterar_bloqueio(bloqueio_id, autor_id, motivo=None, hora_fim=None, encerrar=False):
    with conectar() as conexao:
        informacoes_do_bloqueio = conexao.execute(
            'SELECT data FROM bloqueios WHERE id = %s', (bloqueio_id,),
        ).fetchone()
        if not informacoes_do_bloqueio:
            return None
        bloquear_dia(conexao, informacoes_do_bloqueio['data'])
        bloqueio_antes_da_alteracao = conexao.execute(
            '''SELECT * FROM bloqueios WHERE id = %s AND situacao = 'ativo'
               AND data + hora_fim > timezone(%s, clock_timestamp()) FOR UPDATE''',
            (bloqueio_id, config.FUSO.key),
        ).fetchone()
        if not bloqueio_antes_da_alteracao:
            return None

        nova_situacao = 'ativo'
        acao_no_historico = 'EDICAO'
        if encerrar:
            nova_situacao = 'encerrado'
            acao_no_historico = 'EXCLUSAO_LOGICA'

        # COALESCE mantém o valor atual quando o campo não foi enviado.
        bloqueio_depois_da_alteracao = conexao.execute(
            '''UPDATE bloqueios SET motivo = COALESCE(%s, motivo),
               hora_fim = COALESCE(%s, hora_fim), situacao = %s
               WHERE id = %s AND COALESCE(%s, hora_fim) > hora_inicio
               AND COALESCE(%s, hora_fim) <= hora_fim RETURNING *''',
            (motivo, hora_fim, nova_situacao, bloqueio_id,
             hora_fim, hora_fim),
        ).fetchone()
        if bloqueio_depois_da_alteracao:
            historico.registrar(
                conexao, 'bloqueio', bloqueio_depois_da_alteracao, autor_id,
                acao_no_historico, bloqueio_antes_da_alteracao,
            )
        return bloqueio_depois_da_alteracao


def consultar_historico(filtros, apartamento_id=None):
    with conectar() as conexao:
        return historico.consultar(conexao, filtros, apartamento_id)
