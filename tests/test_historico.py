from datetime import date, datetime, time

import pytest

from app import config, dados, historico, schemas, servicos
from app.erros import ErroNegocio


@pytest.fixture(autouse=True)
def sem_banco_real(monkeypatch):
    def proibir():
        pytest.fail('Teste unitário do histórico abriu PostgreSQL')
    monkeypatch.setattr(dados, 'conectar', proibir)


def test_RF10_estado_publico_exclui_segredos_e_dados_pessoais():
    usuario = {'id': 5, 'nome': 'Ana', 'email': 'ana@example.com', 'senha_hash': 'segredo',
               'token': 'token-secreto', 'apartamento_id': 3, 'administrador': False}
    assert historico.estado_publico('usuario', usuario) == {
        'apartamento_id': 3, 'administrador': False,
    }
    reserva = {'data': date(2027, 1, 20), 'hora_inicio': time(10), 'hora_fim': time(11),
               'apartamento_id': 3, 'situacao': 'ativa', 'senha': 'não copiar'}
    estado = historico.estado_publico('reserva', reserva)
    assert estado['data'] == '2027-01-20' and estado['hora_inicio'] == '10:00:00'
    assert 'senha' not in estado


def test_RF10_edicao_sem_diferenca_nao_registra():
    class ConexaoProibida:
        def execute(self, *args):
            pytest.fail('Uma edição sem diferença tentou registrar evento')
    usuario = {'id': 5, 'apartamento_id': 3, 'administrador': False}
    historico.registrar(ConexaoProibida(), 'usuario', usuario, 1, 'EDICAO', dict(usuario))


def test_RF11_consulta_do_morador_propagada_com_escopo(monkeypatch):
    chamadas = []
    monkeypatch.setattr(dados, 'consultar_historico', lambda *args: chamadas.append(args) or [])
    usuario = {'id': 1, 'apartamento_id': 3, 'administrador': False}
    assert servicos.consultar_historico(usuario, schemas.HistoricoFiltros(pagina=2)) == []
    assert chamadas[0][1] == 3 and chamadas[0][0]['pagina'] == 2


@pytest.mark.parametrize('filtros', [{'entidade': 'usuario'}, {'apartamento_id': 99}])
def test_RF11_recusa_acesso_antes_da_persistencia(filtros):
    usuario = {'id': 1, 'apartamento_id': 3, 'administrador': False}
    with pytest.raises(ErroNegocio) as erro:
        servicos.consultar_historico(usuario, schemas.HistoricoFiltros(**filtros))
    assert erro.value.status == 403


def test_RF09_edicao_sem_banco_real(monkeypatch):
    anterior = {'id': 1, 'data': date(2027, 1, 20), 'hora_inicio': time(10),
                'hora_fim': time(12), 'motivo': 'Preventiva', 'situacao': 'ativo'}
    monkeypatch.setattr(servicos, 'agora', lambda: datetime(2027, 1, 19, 9, tzinfo=config.FUSO))
    monkeypatch.setattr(dados, 'obter_bloqueio', lambda *args: anterior)
    monkeypatch.setattr(dados, 'alterar_bloqueio', lambda *args, **kwargs: {**anterior, **kwargs})
    resposta = servicos.alterar_bloqueio({'id': 8, 'administrador': True}, 1,
                                        schemas.BloqueioEditar(motivo='Corretiva'))
    assert resposta['motivo'] == 'Corretiva'


def test_RF09_morador_nao_chega_a_camadas_de_dados():
    with pytest.raises(ErroNegocio) as erro:
        servicos.alterar_bloqueio({'id': 1, 'administrador': False}, 1,
                                  schemas.BloqueioEditar(motivo='Corretiva'))
    assert erro.value.status == 403
