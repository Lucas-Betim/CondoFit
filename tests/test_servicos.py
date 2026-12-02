from datetime import date, datetime, time

import pytest

from app import config, dados, email_adapter, schemas, seguranca, servicos
from app.erros import ErroNegocio


@pytest.fixture(autouse=True)
def sem_conexao_real(monkeypatch):
    def conexao_proibida():
        pytest.fail('Teste unitário tentou acessar PostgreSQL')
    monkeypatch.setattr(dados, 'conectar', conexao_proibida)
    monkeypatch.setattr(servicos, 'agora', lambda: datetime(2027, 1, 20, 9, tzinfo=config.FUSO))


def test_apartamento_nao_pode_reservar_duas_vezes_no_dia(monkeypatch):
    usuario = {'id': 1, 'apartamento_id': 10, 'administrador': False}
    monkeypatch.setattr(dados, 'obter_reserva_ativa', lambda *args: {'id': 5})

    def nao_deve_gravar(*args):
        pytest.fail('A segunda reserva não deveria chegar à gravação')

    monkeypatch.setattr(dados, 'criar_reserva', nao_deve_gravar)
    with pytest.raises(ErroNegocio, match='reserva ativa'):
        servicos.criar_reserva(usuario, date(2030, 1, 20), time(10))


@pytest.mark.parametrize('data,inicio', [
    (date(2027, 1, 19), time(10)),
    (date(2027, 1, 20), time(8)),
    (date(2027, 1, 20), time(9)),
    (date(2027, 1, 21), time(5)),
    (date(2027, 1, 21), time(21, 30)),
    (date(2027, 1, 21), time(23, 30)),
])
def test_recusa_horario_passado_ou_fora_do_funcionamento(data, inicio):
    with pytest.raises(ErroNegocio):
        servicos.validar_horario(data, inicio)


def test_duracao_calculada_e_uma_hora():
    assert servicos.validar_horario(date(2027, 1, 21), time(10, 30)) == time(11, 30)


def test_reserva_valida_notifica_depois_da_gravacao(monkeypatch):
    chamadas = []
    monkeypatch.setattr(dados, 'obter_reserva_ativa', lambda *args: None)
    monkeypatch.setattr(dados, 'obter_apartamento', lambda *args: {'bloco': 'A', 'numero': '101'})

    def gravar(*args):
        chamadas.append('banco')
        return {'id': 4, 'situacao': 'ativa'}

    def enviar(*args):
        chamadas.append('email')
        return 'enviado'

    monkeypatch.setattr(dados, 'criar_reserva', gravar)
    monkeypatch.setattr(email_adapter, 'notificar', enviar)
    resposta = servicos.criar_reserva(
        {'id': 1, 'apartamento_id': 10}, date(2027, 1, 21), time(10)
    )
    assert chamadas == ['banco', 'email']
    assert resposta['notificacao'] == 'enviado'


def test_falha_no_banco_nao_notifica(monkeypatch):
    monkeypatch.setattr(dados, 'obter_reserva_ativa', lambda *args: None)
    monkeypatch.setattr(dados, 'obter_apartamento', lambda *args: {'bloco': 'A', 'numero': '101'})

    def falhar(*args):
        raise ErroNegocio(409, 'conflito')

    def nao_enviar(*args):
        pytest.fail('Não pode notificar operação que não foi confirmada')

    monkeypatch.setattr(dados, 'criar_reserva', falhar)
    monkeypatch.setattr(email_adapter, 'notificar', nao_enviar)
    with pytest.raises(ErroNegocio):
        servicos.criar_reserva({'id': 1, 'apartamento_id': 10}, date(2027, 1, 21), time(10))


def test_cancelamento_nao_aceita_outro_apartamento(monkeypatch):
    monkeypatch.setattr(dados, 'obter_reserva', lambda *args: {'apartamento_id': 20})
    with pytest.raises(ErroNegocio) as erro:
        servicos.cancelar_reserva({'apartamento_id': 10, 'administrador': False}, 1)
    assert erro.value.status == 403


def test_cancelamento_isolado_do_banco_e_email(monkeypatch):
    reserva = {'id': 1, 'apartamento_id': 10, 'situacao': 'ativa',
               'data': date(2027, 1, 21), 'hora_inicio': time(10)}
    monkeypatch.setattr(dados, 'obter_reserva', lambda *args: reserva)
    monkeypatch.setattr(dados, 'obter_apartamento', lambda *args: {'bloco': 'A', 'numero': '101'})
    monkeypatch.setattr(dados, 'cancelar_reserva', lambda *args: {**reserva, 'situacao': 'cancelada'})
    monkeypatch.setattr(email_adapter, 'notificar', lambda *args: 'enviado')
    resposta = servicos.cancelar_reserva({'id': 1, 'apartamento_id': 10, 'administrador': False}, 1)
    assert resposta['situacao'] == 'cancelada'


def test_disponibilidade_nao_usa_ocupacao_de_outro_apartamento(monkeypatch):
    monkeypatch.setattr(dados, 'obter_reserva_ativa', lambda *args: None)
    monkeypatch.setattr(dados, 'listar_bloqueios', lambda *args, **kwargs: [])
    horarios = servicos.consultar_horarios({'apartamento_id': 10}, date(2027, 1, 21))
    assert horarios and all(h['disponivel'] for h in horarios)


def test_disponibilidade_bloqueia_todo_o_dia_para_apartamento_com_reserva(monkeypatch):
    monkeypatch.setattr(dados, 'obter_reserva_ativa', lambda *args: {'id': 1})
    monkeypatch.setattr(dados, 'listar_bloqueios', lambda *args, **kwargs: [])
    horarios = servicos.consultar_horarios({'apartamento_id': 10}, date(2027, 1, 21))
    assert all(not h['disponivel'] for h in horarios)


def test_senha_e_token_nao_sao_guardados_em_texto():
    senha_hash = seguranca.gerar_hash_senha('Senha-teste-123')
    assert seguranca.conferir_senha('Senha-teste-123', senha_hash)
    assert not seguranca.conferir_senha('errada', senha_hash)
    assert 'Senha-teste-123' not in senha_hash
    token = seguranca.gerar_token()
    assert seguranca.hash_token(token) != token


def test_schema_nao_aceita_apartamento_escolhido_na_reserva():
    with pytest.raises(ValueError):
        schemas.ReservaCriar(data='2027-01-21', hora_inicio='10:00', apartamento_id=99)
