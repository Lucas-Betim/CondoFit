from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, time, timedelta, timezone
from email import policy
from email.parser import BytesParser
from time import perf_counter

import pytest
from psycopg.errors import CheckViolation, UniqueViolation

from app import config, dados, email_adapter, seguranca

pytestmark = pytest.mark.integracao


def reservar(cliente, base, amanha, usuario='ana', hora='10:00'):
    return cliente.post('/reservas', headers=base['headers'][usuario],
                        json={'data': amanha, 'hora_inicio': hora})


def test_reserva_uma_hora_e_envia_confirmacao_local(cliente, base, amanha):
    resposta = reservar(cliente, base, amanha)
    assert resposta.status_code == 201
    reserva = resposta.json()
    assert reserva['hora_fim'] == '11:00:00'
    assert reserva['situacao'] == 'ativa'
    assert reserva['apartamento_id'] == base['apartamentos'][0]['id']
    assert reserva['notificacao'] == 'registrado_em_arquivo'
    arquivos = list(config.EMAIL_DIR.glob('*.eml'))
    assert len(arquivos) == 1
    mensagem = BytesParser(policy=policy.default).parsebytes(arquivos[0].read_bytes())
    assert mensagem['To'] == 'ana@example.com'
    assert amanha in mensagem.get_content()


def test_outro_morador_do_mesmo_apartamento_nao_reserva_de_novo(cliente, base, amanha):
    assert reservar(cliente, base, amanha).status_code == 201
    resposta = reservar(cliente, base, amanha, usuario='bia', hora='12:00')
    assert resposta.status_code == 409
    assert len(dados.listar_reservas_data(date.fromisoformat(amanha))) == 1
    assert len(list(config.EMAIL_DIR.glob('*.eml'))) == 1


def test_apartamentos_diferentes_reservam_o_mesmo_horario(cliente, base, amanha):
    assert reservar(cliente, base, amanha).status_code == 201
    assert reservar(cliente, base, amanha, usuario='caio').status_code == 201
    horarios = cliente.get('/horarios', params={'data': amanha}, headers=base['headers']['caio'])
    assert all(not h['disponivel'] for h in horarios.json())  # Caio já reservou nesse dia.


def test_reserva_de_outro_apartamento_nao_bloqueia_disponibilidade(cliente, base, amanha):
    assert reservar(cliente, base, amanha).status_code == 201
    resposta = cliente.get('/horarios', params={'data': amanha}, headers=base['headers']['caio'])
    dez = next(h for h in resposta.json() if h['hora_inicio'] == '10:00:00')
    assert dez['disponivel'] is True


def test_cancelamento_preserva_historico_e_permite_remarcar(cliente, base, amanha):
    id_reserva = reservar(cliente, base, amanha).json()['id']
    resposta = cliente.post(f'/reservas/{id_reserva}/cancelar',
                           headers=base['headers']['bia'], json={'confirmar': True})
    assert resposta.status_code == 200
    assert resposta.json()['situacao'] == 'cancelada'
    assert reservar(cliente, base, amanha, hora='12:00').status_code == 201
    reservas = cliente.get('/reservas/minhas', headers=base['headers']['ana']).json()
    assert [r['situacao'] for r in reservas] == ['cancelada', 'ativa']
    assert len(list(config.EMAIL_DIR.glob('*.eml'))) == 3


def test_cancelamento_exige_confirmacao_e_nao_repete(cliente, base, amanha):
    id_reserva = reservar(cliente, base, amanha).json()['id']
    url = f'/reservas/{id_reserva}/cancelar'
    assert cliente.post(url, headers=base['headers']['ana'],
                        json={'confirmar': False}).status_code == 422
    assert cliente.post(url, headers=base['headers']['ana'],
                        json={'confirmar': True}).status_code == 200
    assert cliente.post(url, headers=base['headers']['ana'],
                        json={'confirmar': True}).status_code == 409


def test_morador_nao_consulta_nem_cancela_reserva_de_outro_apartamento(cliente, base, amanha):
    id_reserva = reservar(cliente, base, amanha).json()['id']
    assert cliente.get(f'/reservas/{id_reserva}',
                       headers=base['headers']['caio']).status_code == 403
    assert cliente.post(f'/reservas/{id_reserva}/cancelar', headers=base['headers']['caio'],
                        json={'confirmar': True}).status_code == 403
    assert cliente.get('/reservas/minhas', headers=base['headers']['caio']).json() == []
    assert dados.obter_reserva(id_reserva)['situacao'] == 'ativa'


def test_consulta_admin_filtra_data_sem_alterar_registros(cliente, base, amanha):
    reserva_ana = reservar(cliente, base, amanha)
    assert reserva_ana.status_code == 201
    assert reservar(cliente, base, amanha, usuario='caio').status_code == 201
    assert cliente.post(f"/reservas/{reserva_ana.json()['id']}/cancelar",
                        headers=base['headers']['ana'], json={'confirmar': True}).status_code == 200
    params = {'data': amanha}
    assert cliente.get('/reservas', params=params, headers=base['headers']['ana']).status_code == 403
    resposta = cliente.get('/reservas', params=params, headers=base['headers']['admin'])
    assert resposta.status_code == 200 and len(resposta.json()) == 2
    apartamentos = {r['apartamento_id']: (r['bloco'], r['numero'], r['situacao'])
                    for r in resposta.json()}
    assert apartamentos == {
        base['apartamentos'][0]['id']: ('A', '101', 'cancelada'),
        base['apartamentos'][1]['id']: ('B', '101', 'ativa'),
    }
    outro_dia = (date.fromisoformat(amanha) + timedelta(days=1)).isoformat()
    assert cliente.get('/reservas', params={'data': outro_dia},
                       headers=base['headers']['admin']).json() == []
    assert len(dados.listar_reservas_data(date.fromisoformat(amanha))) == 2


@pytest.mark.parametrize('usuario,bloco', [('ana', 'A'), ('caio', 'B')])
def test_rf04_email_identifica_bloco_numero_na_criacao_e_cancelamento(
    cliente, base, amanha, usuario, bloco
):
    resposta = reservar(cliente, base, amanha, usuario=usuario)
    assert resposta.status_code == 201
    cancelamento = cliente.post(f"/reservas/{resposta.json()['id']}/cancelar",
                               headers=base['headers'][usuario], json={'confirmar': True})
    assert cancelamento.status_code == 200
    arquivos = list(config.EMAIL_DIR.glob('*.eml'))
    assert len(arquivos) == 2
    situacoes = set()
    for arquivo in arquivos:
        mensagem = BytesParser(policy=policy.default).parsebytes(arquivo.read_bytes())
        conteudo = mensagem.get_content()
        assert mensagem['To'] == base['usuarios'][usuario]['email']
        assert f'Apartamento: Bloco {bloco}, número 101' in conteudo
        assert amanha in conteudo
        assert '10:00:00 às 11:00:00' in conteudo
        situacoes.add(mensagem['Subject'])
    assert situacoes == {'CondoFit - Reserva ativa', 'CondoFit - Reserva cancelada'}


@pytest.mark.parametrize('entrada', [
    {'data': '2000-01-01', 'hora_inicio': '10:00'},
    {'data': '2030-01-20', 'hora_inicio': '23:30'},
    {'data': '2030-01-20', 'hora_inicio': '05:00'},
    {'data': 'data-errada', 'hora_inicio': '10:00'},
    {'data': '2030-01-20', 'hora_inicio': '10:00Z'},
    {'data': '2030-01-20', 'hora_inicio': '10:00', 'hora_fim': '12:00'},
    {'data': '2030-01-20', 'hora_inicio': '10:00', 'apartamento_id': 2},
])
def test_reservas_invalidas_nao_gravam(cliente, base, entrada):
    resposta = cliente.post('/reservas', headers=base['headers']['ana'], json=entrada)
    assert resposta.status_code in (400, 422)
    with dados.conectar() as conexao:
        assert conexao.execute('SELECT count(*) AS total FROM reservas').fetchone()['total'] == 0


def test_bloqueio_de_manutencao_recusa_reserva_mas_permite_limite_sem_sobreposicao(
    cliente, base, amanha,
):
    entrada = {'data': amanha, 'hora_inicio': '10:30', 'hora_fim': '12:00', 'motivo': 'Manutenção'}
    assert cliente.post('/bloqueios', headers=base['headers']['ana'],
                        json=entrada).status_code == 403
    assert cliente.post('/bloqueios', headers=base['headers']['admin'],
                        json=entrada).status_code == 201
    assert reservar(cliente, base, amanha).status_code == 409
    horarios = cliente.get('/horarios', params={'data': amanha}, headers=base['headers']['ana'])
    assert next(h for h in horarios.json() if h['hora_inicio'] == '10:00:00')['motivo'] == 'Manutenção'
    assert reservar(cliente, base, amanha, hora='12:00').status_code == 201


def test_bloqueio_com_reserva_avisa_e_nao_cancela_nada(cliente, base, amanha):
    reserva = reservar(cliente, base, amanha).json()
    entrada = {'data': amanha, 'hora_inicio': '10:30', 'hora_fim': '12:00', 'motivo': 'Manutenção'}
    resposta = cliente.post('/bloqueios', headers=base['headers']['admin'], json=entrada)
    assert resposta.status_code == 409
    assert dados.obter_reserva(reserva['id'])['situacao'] == 'ativa'
    assert dados.listar_bloqueios(date.fromisoformat(amanha)) == []


def test_bloqueio_repetido_e_periodo_invalido(cliente, base, amanha):
    entrada = {'data': amanha, 'hora_inicio': '10:00', 'hora_fim': '12:00', 'motivo': 'Manutenção'}
    assert cliente.post('/bloqueios', headers=base['headers']['admin'],
                        json=entrada).status_code == 201
    assert cliente.post('/bloqueios', headers=base['headers']['admin'],
                        json=entrada).status_code == 409
    entrada['hora_fim'] = '09:00'
    assert cliente.post('/bloqueios', headers=base['headers']['admin'],
                        json=entrada).status_code == 400
    assert len(cliente.get('/bloqueios', params={'data': amanha},
                           headers=base['headers']['ana']).json()) == 1


def test_falha_email_nao_desfaz_reserva_ou_cancelamento(cliente, base, amanha, monkeypatch):
    def falhar(*args):
        raise OSError('Servidor de teste indisponível')
    monkeypatch.setattr(email_adapter, 'enviar_confirmacao', falhar)
    resposta = reservar(cliente, base, amanha)
    assert resposta.status_code == 201 and resposta.json()['notificacao'] == 'falha'
    id_reserva = resposta.json()['id']
    resposta = cliente.post(f'/reservas/{id_reserva}/cancelar', headers=base['headers']['ana'],
                           json={'confirmar': True})
    assert resposta.status_code == 200 and resposta.json()['notificacao'] == 'falha'
    assert dados.obter_reserva(id_reserva)['situacao'] == 'cancelada'


def test_dez_tentativas_concorrentes_resultam_em_uma_reserva(cliente, base, amanha):
    def tentar(i):
        usuario = 'ana' if i % 2 else 'bia'
        return reservar(cliente, base, amanha, usuario, f'{6 + i:02}:00').status_code
    with ThreadPoolExecutor(max_workers=10) as executor:
        resultados = list(executor.map(tentar, range(10)))
    assert resultados.count(201) == 1
    assert resultados.count(409) == 9
    assert len(dados.listar_reservas_data(date.fromisoformat(amanha))) == 1
    assert len(list(config.EMAIL_DIR.glob('*.eml'))) == 1


def test_reserva_concorrente_com_bloqueio_nao_cria_conflito(cliente, base, amanha):
    def reservar_ou_bloquear(tipo):
        if tipo == 'reserva':
            return reservar(cliente, base, amanha).status_code
        return cliente.post('/bloqueios', headers=base['headers']['admin'],
                            json={'data': amanha, 'hora_inicio': '10:00',
                                  'hora_fim': '11:00', 'motivo': 'Manutenção'}).status_code
    with ThreadPoolExecutor(max_workers=2) as executor:
        resultados = list(executor.map(reservar_ou_bloquear, ['reserva', 'bloqueio']))
    assert sorted(resultados) == [201, 409]


def test_postgresql_impede_segunda_reserva_mesmo_sem_passar_pelo_servico(base, amanha):
    usuario = base['usuarios']['ana']
    argumentos = (usuario['id'], usuario['apartamento_id'], amanha, '10:00', '11:00')
    sql = '''INSERT INTO reservas (morador_id, apartamento_id, data, hora_inicio, hora_fim)
             VALUES (%s, %s, %s, %s, %s)'''
    with dados.conectar() as conexao:
        conexao.execute(sql, argumentos)
    with pytest.raises(UniqueViolation):
        with dados.conectar() as conexao:
            conexao.execute(sql, argumentos)
    with pytest.raises(CheckViolation):
        with dados.conectar() as conexao:
            conexao.execute(sql, (*argumentos[:3], '12:00', '14:00'))


def test_login_logout_expiracao_e_cadastro_admin(cliente, base):
    assert cliente.get('/me').status_code == 401
    assert cliente.post('/login', json={'email': 'ana@example.com', 'senha': 'errada'}).status_code == 401
    resposta = cliente.post('/login', json={'email': 'ANA@example.com', 'senha': 'CondoFit-teste-123'})
    assert resposta.status_code == 200
    headers = {'Authorization': 'Bearer ' + resposta.json()['access_token']}
    usuario = cliente.get('/me', headers=headers).json()
    assert usuario['nome'] == 'Ana' and 'senha_hash' not in usuario
    assert cliente.post('/logout', headers=headers).status_code == 204
    assert cliente.get('/me', headers=headers).status_code == 401
    token = seguranca.gerar_token()
    dados.criar_sessao(seguranca.hash_token(token), usuario['id'],
                       datetime.now(timezone.utc) - timedelta(seconds=1))
    assert cliente.get('/me', headers={'Authorization': f'Bearer {token}'}).status_code == 401
    entrada = {'bloco': 'C', 'numero': '202'}
    assert cliente.post('/apartamentos', headers=base['headers']['ana'],
                        json=entrada).status_code == 403
    resposta = cliente.post('/apartamentos', headers=base['headers']['admin'], json=entrada)
    assert resposta.status_code == 201
    apt_id = resposta.json()['id']
    assert cliente.post('/apartamentos', headers=base['headers']['admin'],
                        json=entrada).status_code == 409
    morador = {'nome': 'Dora', 'email': 'dora@example.com', 'senha': 'CondoFit-teste-123',
               'apartamento_id': apt_id}
    resposta = cliente.post('/moradores', headers=base['headers']['admin'], json=morador)
    assert resposta.status_code == 201
    assert resposta.json()['administrador'] is False and 'senha' not in resposta.json()
    morador['administrador'] = True
    assert cliente.post('/moradores', headers=base['headers']['admin'],
                        json=morador).status_code == 422


def test_consulta_de_reservas_anteriores_e_cancelamento_passado(cliente, base):
    ontem = datetime.now(config.FUSO).date() - timedelta(days=1)
    usuario = base['usuarios']['ana']
    reserva = dados.criar_reserva(usuario['id'], usuario['apartamento_id'], ontem, time(10), time(11))
    assert cliente.get('/reservas/minhas', headers=base['headers']['ana']).json()[0]['id'] == reserva['id']
    assert cliente.post(f"/reservas/{reserva['id']}/cancelar", headers=base['headers']['ana'],
                        json={'confirmar': True}).status_code == 409


def test_openapi_e_rotas_invalidas(cliente, base):
    assert cliente.get('/saude').json() == {'status': 'ok'}
    assert cliente.get('/openapi.json').status_code == 200
    assert cliente.get('/horarios', params={'data': 'invalida'},
                       headers=base['headers']['ana']).status_code == 422
    assert cliente.get('/reservas/999', headers=base['headers']['ana']).status_code == 404


def test_latencia_consulta_p95_local(cliente, base, amanha):
    criacoes = []
    for i in range(20):
        dia = (date.fromisoformat(amanha) + timedelta(days=i)).isoformat()
        inicio = perf_counter()
        resposta = reservar(cliente, base, dia)
        criacoes.append(perf_counter() - inicio)
        assert resposta.status_code == 201
    tempos = []
    for _ in range(20):
        inicio = perf_counter()
        resposta = cliente.get('/reservas', params={'data': amanha},
                               headers=base['headers']['admin'])
        tempos.append(perf_counter() - inicio)
        assert resposta.status_code == 200
    p95 = sorted(tempos)[18]
    p95_criacao = sorted(criacoes)[18]
    print(f'p95 local: criacao={p95_criacao:.3f}s; consulta={p95:.3f}s')
    assert p95_criacao < 2, f'p95 local da criação: {p95_criacao:.3f}s'
    assert p95 < 2, f'p95 local: {p95:.3f}s'
