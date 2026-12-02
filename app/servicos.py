from datetime import datetime, time, timedelta, timezone

from app import config, dados, email_adapter, seguranca
from app.erros import ErroNegocio


def agora():
    return datetime.now(config.FUSO)


def exigir_admin(usuario):
    if not usuario['administrador']:
        raise ErroNegocio(403, 'Somente administradores podem realizar essa operação')


def exigir_apartamento(usuario):
    if usuario['apartamento_id'] is None:
        raise ErroNegocio(403, 'Esta operação exige vínculo com um apartamento')
    return usuario['apartamento_id']


def criar_apartamento(usuario, bloco, numero):
    exigir_admin(usuario)
    return dados.criar_apartamento(bloco, numero, usuario['id'])


def cadastrar_morador(usuario, entrada):
    exigir_admin(usuario)
    if not dados.obter_apartamento(entrada.apartamento_id):
        raise ErroNegocio(404, 'Apartamento não encontrado')
    return dados.criar_usuario(
        entrada.nome, str(entrada.email),
        seguranca.gerar_hash_senha(entrada.senha.get_secret_value()), entrada.apartamento_id,
        autor_id=usuario['id'],
    )


def entrar(email, senha):
    usuario = dados.obter_usuario_email(email)
    if not usuario or not seguranca.conferir_senha(senha, usuario['senha_hash']):
        raise ErroNegocio(401, 'E-mail ou senha incorretos')
    token = seguranca.gerar_token()
    expira_em = datetime.now(timezone.utc) + timedelta(hours=config.SESSAO_HORAS)
    dados.criar_sessao(seguranca.hash_token(token), usuario['id'], expira_em)
    return {'access_token': token, 'token_type': 'bearer', 'expira_em': expira_em}


def autenticar_token(token):
    usuario = dados.obter_usuario_token(seguranca.hash_token(token))
    if not usuario:
        raise ErroNegocio(401, 'Sessão inválida ou expirada')
    return usuario


def sair(token):
    dados.encerrar_sessao(seguranca.hash_token(token))


def listar_apartamentos(usuario):
    exigir_admin(usuario)
    return dados.listar_apartamentos()


def listar_bloqueios(usuario, data):
    return dados.listar_bloqueios(data)


def validar_horario(data, inicio):
    if inicio.tzinfo is not None:
        raise ErroNegocio(400, 'Use a hora local do condomínio, sem fuso')
    momento = datetime.combine(data, inicio, tzinfo=config.FUSO)
    fim = momento + timedelta(hours=1)
    if momento <= agora():
        raise ErroNegocio(400, 'Não é possível reservar um horário passado')
    if (fim.date() != data or inicio < time(config.HORA_ABERTURA)
            or fim.time() > time(config.HORA_FECHAMENTO)):
        raise ErroNegocio(400, 'A reserva deve caber no horário de funcionamento da academia')
    return fim.time()


def criar_reserva(usuario, data, inicio):
    apartamento_id = exigir_apartamento(usuario)
    fim = validar_horario(data, inicio)
    if dados.obter_reserva_ativa(apartamento_id, data):
        raise ErroNegocio(409, 'Apartamento já possui reserva ativa nessa data')
    reserva = dados.criar_reserva(usuario['id'], apartamento_id, data, inicio, fim)
    reserva['notificacao'] = email_adapter.notificar(reserva, usuario)
    return reserva


def obter_reserva(usuario, reserva_id):
    reserva = dados.obter_reserva(reserva_id)
    if not reserva:
        raise ErroNegocio(404, 'Reserva não encontrada')
    if not usuario['administrador'] and reserva['apartamento_id'] != usuario['apartamento_id']:
        raise ErroNegocio(403, 'Reserva pertence a outro apartamento')
    return reserva


def cancelar_reserva(usuario, reserva_id):
    apartamento_id = exigir_apartamento(usuario)
    reserva = obter_reserva(usuario, reserva_id)
    if reserva['apartamento_id'] != apartamento_id:
        raise ErroNegocio(403, 'Reserva pertence a outro apartamento')
    if reserva['situacao'] != 'ativa':
        raise ErroNegocio(409, 'Reserva já cancelada')
    if datetime.combine(reserva['data'], reserva['hora_inicio'], config.FUSO) <= agora():
        raise ErroNegocio(409, 'Não é possível cancelar uma reserva que já começou')
    cancelada = dados.cancelar_reserva(reserva_id, apartamento_id, usuario['id'])
    if not cancelada:
        raise ErroNegocio(409, 'Reserva já cancelada por outra solicitação')
    cancelada['notificacao'] = email_adapter.notificar(cancelada, usuario)
    return cancelada


def minhas_reservas(usuario):
    return dados.listar_reservas_apartamento(exigir_apartamento(usuario))


def reservas_por_data(usuario, data):
    exigir_admin(usuario)
    return dados.listar_reservas_data(data)


def consultar_horarios(usuario, data):
    apartamento_id = exigir_apartamento(usuario)
    reserva_ativa = dados.obter_reserva_ativa(apartamento_id, data)
    bloqueios = dados.listar_bloqueios(data, somente_ativos=True)
    horarios = []
    for hora in range(config.HORA_ABERTURA, config.HORA_FECHAMENTO):
        inicio, fim = time(hora), time(hora + 1)
        motivo = None
        if datetime.combine(data, inicio, config.FUSO) <= agora():
            motivo = 'Horário já passou'
        elif reserva_ativa:
            motivo = 'Apartamento já possui reserva ativa nessa data'
        elif any(b['hora_inicio'] < fim and b['hora_fim'] > inicio for b in bloqueios):
            motivo = 'Manutenção'
        horarios.append({
            'hora_inicio': inicio, 'hora_fim': fim,
            'disponivel': motivo is None, 'motivo': motivo,
        })
    return horarios


def criar_bloqueio(usuario, entrada):
    exigir_admin(usuario)
    inicio = datetime.combine(entrada.data, entrada.hora_inicio, config.FUSO)
    if entrada.hora_fim <= entrada.hora_inicio or inicio <= agora():
        raise ErroNegocio(400, 'Informe um período futuro com término posterior ao início')
    return dados.criar_bloqueio(
        entrada.data, entrada.hora_inicio, entrada.hora_fim, entrada.motivo, usuario['id'],
    )


def alterar_bloqueio(usuario, bloqueio_id, entrada=None, encerrar=False):
    exigir_admin(usuario)
    bloqueio = dados.obter_bloqueio(bloqueio_id)
    if not bloqueio:
        raise ErroNegocio(404, 'Bloqueio não encontrado')
    if (bloqueio['situacao'] != 'ativo'
            or datetime.combine(bloqueio['data'], bloqueio['hora_fim'], config.FUSO) <= agora()):
        raise ErroNegocio(409, 'Bloqueio já encerrado')
    alteracoes = entrada.model_dump(exclude_unset=True) if entrada is not None else {}
    novo_fim = alteracoes.get('hora_fim', bloqueio['hora_fim'])
    if not bloqueio['hora_inicio'] < novo_fim <= bloqueio['hora_fim']:
        raise ErroNegocio(400, 'O novo término deve reduzir o período sem ultrapassar o início')
    alterado = dados.alterar_bloqueio(bloqueio_id, usuario['id'], **alteracoes, encerrar=encerrar)
    if not alterado:
        raise ErroNegocio(409, 'Bloqueio alterado ou encerrado por outra solicitação')
    return alterado


def consultar_historico(usuario, filtros):
    valores = filtros.model_dump()
    apartamento_id = None
    if not usuario['administrador']:
        apartamento_id = exigir_apartamento(usuario)
        if valores['entidade'] not in (None, 'reserva'):
            raise ErroNegocio(403, 'Morador consulta somente eventos de suas reservas')
        if valores['apartamento_id'] not in (None, apartamento_id):
            raise ErroNegocio(403, 'Histórico pertence a outro apartamento')
        if valores['registro_id'] is not None:
            reserva = dados.obter_reserva(valores['registro_id'])
            if reserva and reserva['apartamento_id'] != apartamento_id:
                raise ErroNegocio(403, 'Histórico pertence a outro apartamento')
    return dados.consultar_historico(valores, apartamento_id)
