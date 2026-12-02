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
    data_hora_inicio = datetime.combine(data, inicio, tzinfo=config.FUSO)
    data_hora_fim = data_hora_inicio + timedelta(hours=1)
    if data_hora_inicio <= agora():
        raise ErroNegocio(400, 'Não é possível reservar um horário passado')

    termina_em_outro_dia = data_hora_fim.date() != data
    comeca_antes_da_abertura = inicio < time(config.HORA_ABERTURA)
    termina_depois_do_fechamento = data_hora_fim.time() > time(config.HORA_FECHAMENTO)
    if termina_em_outro_dia or comeca_antes_da_abertura or termina_depois_do_fechamento:
        raise ErroNegocio(400, 'A reserva deve caber no horário de funcionamento da academia')
    return data_hora_fim.time()


def criar_reserva(usuario, data, inicio):
    apartamento_id = exigir_apartamento(usuario)
    fim = validar_horario(data, inicio)
    if dados.obter_reserva_ativa(apartamento_id, data):
        raise ErroNegocio(409, 'Apartamento já possui reserva ativa nessa data')
    apartamento = dados.obter_apartamento(apartamento_id)
    reserva = dados.criar_reserva(usuario['id'], apartamento_id, data, inicio, fim)
    reserva['notificacao'] = email_adapter.notificar(reserva, usuario, apartamento)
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
    apartamento = dados.obter_apartamento(apartamento_id)
    reserva_cancelada = dados.cancelar_reserva(reserva_id, apartamento_id, usuario['id'])
    if not reserva_cancelada:
        raise ErroNegocio(409, 'Reserva já cancelada por outra solicitação')
    reserva_cancelada['notificacao'] = email_adapter.notificar(
        reserva_cancelada, usuario, apartamento
    )
    return reserva_cancelada


def minhas_reservas(usuario):
    return dados.listar_reservas_apartamento(exigir_apartamento(usuario))


def reservas_por_data(usuario, data):
    exigir_admin(usuario)
    return dados.listar_reservas_data(data)


def consultar_horarios(usuario, data):
    apartamento_id = exigir_apartamento(usuario)
    reserva_do_apartamento = dados.obter_reserva_ativa(apartamento_id, data)
    bloqueios_de_manutencao = dados.listar_bloqueios(data, somente_ativos=True)
    horarios_da_academia = []
    for hora in range(config.HORA_ABERTURA, config.HORA_FECHAMENTO):
        hora_inicio = time(hora)
        hora_fim = time(hora + 1)
        data_hora_inicio = datetime.combine(data, hora_inicio, config.FUSO)
        motivo_da_indisponibilidade = None

        if data_hora_inicio <= agora():
            motivo_da_indisponibilidade = 'Horário já passou'
        elif reserva_do_apartamento:
            motivo_da_indisponibilidade = 'Apartamento já possui reserva ativa nessa data'
        else:
            for bloqueio in bloqueios_de_manutencao:
                bloqueio_comeca_antes_do_fim = bloqueio['hora_inicio'] < hora_fim
                bloqueio_termina_depois_do_inicio = bloqueio['hora_fim'] > hora_inicio
                if bloqueio_comeca_antes_do_fim and bloqueio_termina_depois_do_inicio:
                    motivo_da_indisponibilidade = 'Manutenção'
                    break

        horarios_da_academia.append({
            'hora_inicio': hora_inicio, 'hora_fim': hora_fim,
            'disponivel': motivo_da_indisponibilidade is None,
            'motivo': motivo_da_indisponibilidade,
        })
    return horarios_da_academia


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
    if bloqueio['situacao'] != 'ativo':
        raise ErroNegocio(409, 'Bloqueio já encerrado')

    data_hora_fim_do_bloqueio = datetime.combine(
        bloqueio['data'], bloqueio['hora_fim'], config.FUSO,
    )
    if data_hora_fim_do_bloqueio <= agora():
        raise ErroNegocio(409, 'Bloqueio já encerrado')

    novo_motivo = None
    novo_horario_fim = None
    if entrada is not None:
        novo_motivo = entrada.motivo
        novo_horario_fim = entrada.hora_fim

    horario_fim_para_validar = bloqueio['hora_fim']
    if novo_horario_fim is not None:
        horario_fim_para_validar = novo_horario_fim

    termina_antes_ou_no_inicio = horario_fim_para_validar <= bloqueio['hora_inicio']
    amplia_periodo_original = horario_fim_para_validar > bloqueio['hora_fim']
    if termina_antes_ou_no_inicio or amplia_periodo_original:
        raise ErroNegocio(400, 'O novo término deve reduzir o período sem ultrapassar o início')

    bloqueio_atualizado = dados.alterar_bloqueio(
        bloqueio_id, usuario['id'], motivo=novo_motivo,
        hora_fim=novo_horario_fim, encerrar=encerrar,
    )
    if not bloqueio_atualizado:
        raise ErroNegocio(409, 'Bloqueio alterado ou encerrado por outra solicitação')
    return bloqueio_atualizado


def consultar_historico(usuario, filtros):
    filtros_da_consulta = filtros.model_dump()
    apartamento_permitido = None
    if not usuario['administrador']:
        apartamento_permitido = exigir_apartamento(usuario)
        entidade_solicitada = filtros_da_consulta['entidade']
        if entidade_solicitada is not None and entidade_solicitada != 'reserva':
            raise ErroNegocio(403, 'Morador consulta somente eventos de suas reservas')

        apartamento_solicitado = filtros_da_consulta['apartamento_id']
        if apartamento_solicitado is not None and apartamento_solicitado != apartamento_permitido:
            raise ErroNegocio(403, 'Histórico pertence a outro apartamento')

        id_do_registro = filtros_da_consulta['registro_id']
        if id_do_registro is not None:
            reserva = dados.obter_reserva(id_do_registro)
            if reserva and reserva['apartamento_id'] != apartamento_permitido:
                raise ErroNegocio(403, 'Histórico pertence a outro apartamento')

    return dados.consultar_historico(filtros_da_consulta, apartamento_permitido)
