import pytest

pytestmark = pytest.mark.integracao


def test_RF11_HU10_consulta_inicial_do_morador_sem_eventos(cliente, base):
    resposta = cliente.get('/historico', headers=base['headers']['ana'])
    assert resposta.status_code == 200
    assert resposta.json() == []
