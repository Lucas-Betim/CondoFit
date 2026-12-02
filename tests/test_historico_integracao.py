from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, time, timedelta, timezone
from time import perf_counter

import pytest
from psycopg import sql

from app import config, dados, email_adapter

pytestmark = pytest.mark.integracao


def test_RF11_HU10_consulta_inicial_do_morador_sem_eventos(cliente, base):
    resposta = cliente.get('/historico', headers=base['headers']['ana'])
    assert resposta.status_code == 200
    assert resposta.json() == []


def reservar(cliente, base, amanha, usuario='ana', hora='10:00'):
    return cliente.post('/reservas', headers=base['headers'][usuario],
                        json={'data': amanha, 'hora_inicio': hora})


def bloquear(cliente, base, amanha, inicio='10:00', fim='12:00'):
    return cliente.post('/bloqueios', headers=base['headers']['admin'],
                        json={'data': amanha, 'hora_inicio': inicio,
                              'hora_fim': fim, 'motivo': 'Preventiva'})


def eventos(cliente, base, usuario='admin', **filtros):
    resposta = cliente.get('/historico', params=filtros, headers=base['headers'][usuario])
    assert resposta.status_code == 200, resposta.text
    return resposta.json()


def test_RF10_CT01_criacao_tem_autor_instante_utc_e_estados(cliente, base, amanha):
    inicio = datetime.now(timezone.utc)
    reserva = reservar(cliente, base, amanha).json()
    fim = datetime.now(timezone.utc)
    lista = eventos(cliente, base, 'ana', entidade='reserva', registro_id=reserva['id'])
    assert len(lista) == 1
    evento = lista[0]
    instante = datetime.fromisoformat(evento['instante'].replace('Z', '+00:00'))
    assert inicio <= instante <= fim and instante.utcoffset() == timedelta(0)
    assert evento['acao'] == 'CRIACAO' and evento['origem'] == 'api'
    assert evento['autor_id'] == base['usuarios']['ana']['id']
    assert evento['anterior'] is None
    assert evento['posterior']['situacao'] == 'ativa'
    assert evento['posterior']['data'] == amanha
    assert evento['posterior']['hora_fim'] == '11:00:00'


def test_RF10_CT03_cancelamento_e_remarcacao_preservam_os_eventos(cliente, base, amanha):
    reserva = reservar(cliente, base, amanha).json()
    assert cliente.post(f"/reservas/{reserva['id']}/cancelar", json={'confirmar': True},
                        headers=base['headers']['bia']).status_code == 200
    nova = reservar(cliente, base, amanha, hora='12:00').json()
    lista = eventos(cliente, base, 'ana')
    assert [e['acao'] for e in lista] == ['CRIACAO', 'EXCLUSAO_LOGICA', 'CRIACAO']
    assert lista[1]['autor_id'] == base['usuarios']['bia']['id']
    assert lista[1]['anterior']['situacao'] == 'ativa'
    assert lista[1]['posterior']['situacao'] == 'cancelada'
    assert lista[2]['registro_id'] == nova['id'] != reserva['id']
    assert dados.obter_reserva(reserva['id'])['situacao'] == 'cancelada'


def test_RF09_CT08_edicao_sem_diferenca_e_encerramento(cliente, base, amanha):
    bloqueio = bloquear(cliente, base, amanha).json()
    url = f"/bloqueios/{bloqueio['id']}"
    assert cliente.patch(url, headers=base['headers']['admin'],
                         json={'motivo': 'Corretiva', 'hora_fim': '11:00'}).status_code == 200
    assert cliente.patch(url, headers=base['headers']['admin'],
                         json={'motivo': 'Corretiva'}).status_code == 200
    assert cliente.post(url + '/encerrar', headers=base['headers']['admin'],
                        json={'confirmar': True}).status_code == 200
    lista = eventos(cliente, base, entidade='bloqueio', registro_id=bloqueio['id'])
    assert [e['acao'] for e in lista] == ['CRIACAO', 'EDICAO', 'EXCLUSAO_LOGICA']
    assert lista[1]['anterior']['motivo'] == 'Preventiva'
    assert lista[1]['posterior']['motivo'] == 'Corretiva'
    assert lista[1]['anterior']['hora_fim'] == '12:00:00'
    assert lista[1]['posterior']['hora_fim'] == '11:00:00'
    assert lista[-1]['posterior']['situacao'] == 'encerrado'
    assert len(cliente.get('/bloqueios', params={'data': amanha},
                           headers=base['headers']['ana']).json()) == 1
    assert reservar(cliente, base, amanha).status_code == 201


@pytest.mark.parametrize('entrada,status', [
    ({'hora_fim': '09:00'}, 400), ({'hora_fim': '10:00'}, 400),
    ({'hora_fim': '13:00'}, 400), ({'motivo': ''}, 422), ({}, 422),
    ({'hora_fim': None}, 422), ({'motivo': None}, 422),
    ({'data': '2030-01-20'}, 422), ({'hora_fim': '11:00Z'}, 422),
    ({'autor_id': 99}, 422),
])
def test_RF09_CT10_edicoes_invalidas_nao_alteram_nem_auditam(cliente, base, amanha, entrada, status):
    bloqueio = bloquear(cliente, base, amanha).json()
    resposta = cliente.patch(f"/bloqueios/{bloqueio['id']}", json=entrada,
                             headers=base['headers']['admin'])
    assert resposta.status_code == status
    assert len(eventos(cliente, base, entidade='bloqueio')) == 1
    assert dados.obter_bloqueio(bloqueio['id'])['hora_fim'] == time(12)


def test_RF09_CT13_edicao_libera_so_intervalos_descobertos(cliente, base, amanha):
    bloqueio = bloquear(cliente, base, amanha).json()
    assert bloquear(cliente, base, amanha, '12:00', '13:00').status_code == 201
    assert cliente.patch(f"/bloqueios/{bloqueio['id']}", json={'hora_fim': '11:00'},
                         headers=base['headers']['admin']).status_code == 200
    assert reservar(cliente, base, amanha, hora='10:00').status_code == 409
    assert reservar(cliente, base, amanha, hora='12:00').status_code == 409
    assert reservar(cliente, base, amanha, hora='11:00').status_code == 201
    assert reservar(cliente, base, amanha, hora='14:00').status_code == 409


def test_RF09_CT10_permissoes_inexistente_encerrado_e_passado(cliente, base, amanha):
    bloqueio = bloquear(cliente, base, amanha).json()
    url = f"/bloqueios/{bloqueio['id']}"
    assert cliente.patch(url, json={'motivo': 'Corretiva'},
                         headers=base['headers']['ana']).status_code == 403
    assert cliente.post(url + '/encerrar', json={'confirmar': False},
                        headers=base['headers']['admin']).status_code == 422
    assert cliente.post(url + '/encerrar', json={'confirmar': True},
                        headers=base['headers']['caio']).status_code == 403
    assert cliente.patch('/bloqueios/99999', json={'motivo': 'Corretiva'},
                         headers=base['headers']['admin']).status_code == 404
    assert cliente.post(url + '/encerrar', json={'confirmar': True},
                        headers=base['headers']['admin']).status_code == 200
    assert cliente.patch(url, json={'motivo': 'Corretiva'},
                         headers=base['headers']['admin']).status_code == 409
    assert cliente.post(url + '/encerrar', json={'confirmar': True},
                        headers=base['headers']['admin']).status_code == 409
    ontem = datetime.now(config.FUSO).date() - timedelta(days=1)
    passado = dados.criar_bloqueio(ontem, time(10), time(12), 'Legado', base['usuarios']['admin']['id'])
    assert cliente.patch(f"/bloqueios/{passado['id']}", json={'motivo': 'Corretiva'},
                         headers=base['headers']['admin']).status_code == 409


@pytest.mark.parametrize('filtros', [
    {'limite': 101}, {'limite': 0}, {'pagina': 0}, {'entidade': 'sessoes'},
    {'acao': 'DELETE'}, {'registro_id': -1}, {'autor_id': 99},
    {'inicio': '2026-12-02T10:00:00'},
    {'inicio': '2026-12-03T10:00:00Z', 'fim': '2026-12-02T10:00:00Z'},
])
def test_RF11_CT06_recusa_filtros_invalidos(cliente, base, filtros):
    assert cliente.get('/historico', params=filtros,
                       headers=base['headers']['admin']).status_code == 422


def test_RF11_CT07_isola_apartamentos_e_eventos_administrativos(cliente, base, amanha):
    reserva = reservar(cliente, base, amanha).json()
    outra = reservar(cliente, base, amanha, usuario='caio').json()
    bloquear(cliente, base, amanha, '14:00', '15:00')
    assert {e['registro_id'] for e in eventos(cliente, base, 'ana')} == {reserva['id']}
    assert {e['registro_id'] for e in eventos(cliente, base, 'caio')} == {outra['id']}
    assert cliente.get('/historico').status_code == 401
    for filtro in ({'apartamento_id': base['apartamentos'][1]['id']},
                   {'entidade': 'usuario'}, {'entidade': 'bloqueio'},
                   {'registro_id': outra['id']}):
        assert cliente.get('/historico', params=filtro,
                           headers=base['headers']['ana']).status_code == 403
    lista = eventos(cliente, base)
    assert {'usuario', 'apartamento', 'reserva', 'bloqueio'} <= {e['entidade'] for e in lista}


def test_RF11_CT06_filtros_paginacao_ordem_e_consulta_sem_mutacao(cliente, base, amanha):
    inicio = datetime.now(timezone.utc).isoformat()
    r = reservar(cliente, base, amanha).json()
    cliente.post(f"/reservas/{r['id']}/cancelar", json={'confirmar': True},
                 headers=base['headers']['ana'])
    reservar(cliente, base, amanha, hora='12:00')
    fim = datetime.now(timezone.utc).isoformat()
    lista = eventos(cliente, base, 'ana')
    for i, esperado in enumerate(lista, 1):
        assert eventos(cliente, base, 'ana', pagina=i, limite=1) == [esperado]
    assert eventos(cliente, base, 'ana', pagina=4, limite=1) == []
    assert lista == sorted(lista, key=lambda e: (e['instante'], e['id']))
    assert eventos(cliente, base, 'ana', inicio=inicio, fim=fim) == lista
    assert len(eventos(cliente, base, 'ana', registro_id=r['id'])) == 2
    assert len(eventos(cliente, base, 'ana', acao='EXCLUSAO_LOGICA')) == 1
    assert eventos(cliente, base, 'ana', inicio='2100-01-01T00:00:00Z') == []
    assert eventos(cliente, base, 'ana') == lista
    assert cliente.patch('/historico/1', headers=base['headers']['admin'], json={}).status_code == 404
    assert cliente.delete('/historico/1', headers=base['headers']['admin']).status_code == 404


def test_RF10_CT14_cadastros_bootstrap_sem_segredos(cliente, base):
    lista = eventos(cliente, base, entidade='usuario')
    primeiro = next(e for e in lista if e['origem'] == 'bootstrap_local')
    assert primeiro['autor_id'] == primeiro['registro_id'] == base['usuarios']['admin']['id']
    assert all(set(e['posterior']) == {'apartamento_id', 'administrador'} for e in lista)
    assert all('senha' not in str(e).lower() and '@' not in str(e) for e in lista)
    resposta = cliente.post('/apartamentos', headers=base['headers']['admin'],
                            json={'bloco': 'C', 'numero': '202'})
    assert resposta.status_code == 201
    morador = cliente.post('/moradores', headers=base['headers']['admin'], json={
        'nome': 'Dora', 'email': 'dora@example.com', 'senha': 'CondoFit-teste-123',
        'apartamento_id': resposta.json()['id'],
    })
    assert morador.status_code == 201
    evento = eventos(cliente, base, entidade='usuario', registro_id=morador.json()['id'])[0]
    assert evento['origem'] == 'api' and evento['autor_id'] == base['usuarios']['admin']['id']
    assert evento['posterior'] == {'administrador': False, 'apartamento_id': resposta.json()['id']}
    assert cliente.post('/apartamentos', headers=base['headers']['admin'],
                        json={'bloco': 'C', 'numero': '202'}).status_code == 409
    assert len(eventos(cliente, base, entidade='apartamento', registro_id=resposta.json()['id'])) == 1


def test_RF10_CT10_recusas_e_autoria_forjada_nao_auditam(cliente, base, amanha):
    entrada = {'data': amanha, 'hora_inicio': '10:00', 'autor_id': 99,
               'instante': '2000-01-01T00:00:00Z'}
    assert cliente.post('/reservas', headers=base['headers']['ana'], json=entrada).status_code == 422
    assert eventos(cliente, base, 'ana') == []
    reserva = reservar(cliente, base, amanha).json()
    assert reservar(cliente, base, amanha).status_code == 409
    url = f"/reservas/{reserva['id']}/cancelar"
    assert cliente.post(url, json={'confirmar': True}, headers=base['headers']['caio']).status_code == 403
    assert cliente.post(url, json={'confirmar': True}, headers=base['headers']['ana']).status_code == 200
    assert cliente.post(url, json={'confirmar': True}, headers=base['headers']['ana']).status_code == 409
    assert len(eventos(cliente, base, 'ana')) == 2


@pytest.mark.parametrize('operacao', ['apartamento', 'usuario', 'reserva', 'cancelar',
                                    'bloqueio', 'editar', 'encerrar'])
def test_RNF05_CT09_falha_real_no_insert_reverte_toda_mutacao(
    cliente, base, amanha, monkeypatch, operacao,
):
    reserva = reservar(cliente, base, amanha).json() if operacao == 'cancelar' else None
    bloqueio = bloquear(cliente, base, amanha).json() if operacao in ('editar', 'encerrar') else None
    tabelas = ('apartamentos', 'usuarios', 'reservas', 'bloqueios', 'historico')

    def estados():
        with dados.conectar() as conexao:
            return {t: conexao.execute(sql.SQL('SELECT * FROM {} ORDER BY id').format(
                sql.Identifier(t))).fetchall() for t in tabelas}

    anterior = estados()
    notificacoes = []
    monkeypatch.setattr(email_adapter, 'notificar', lambda *args: notificacoes.append(args))
    with dados.conectar() as conexao:
        conexao.execute('''CREATE FUNCTION falhar_evento() RETURNS trigger LANGUAGE plpgsql AS $$
                          BEGIN RAISE EXCEPTION 'falha de auditoria para teste'; END; $$''')
        conexao.execute('''CREATE TRIGGER falhar_evento BEFORE INSERT ON historico
                          FOR EACH ROW EXECUTE FUNCTION falhar_evento()''')
    try:
        admin = base['headers']['admin']
        if operacao == 'apartamento':
            resposta = cliente.post('/apartamentos', headers=admin, json={'bloco': 'Z', 'numero': '99'})
        elif operacao == 'usuario':
            resposta = cliente.post('/moradores', headers=admin, json={
                'nome': 'Dora', 'email': 'dora@example.com', 'senha': 'CondoFit-teste-123',
                'apartamento_id': base['apartamentos'][0]['id'],
            })
        elif operacao == 'reserva':
            resposta = reservar(cliente, base, amanha)
        elif operacao == 'cancelar':
            resposta = cliente.post(f"/reservas/{reserva['id']}/cancelar", json={'confirmar': True},
                                    headers=base['headers']['ana'])
        elif operacao == 'bloqueio':
            resposta = bloquear(cliente, base, amanha)
        elif operacao == 'editar':
            resposta = cliente.patch(f"/bloqueios/{bloqueio['id']}", headers=admin,
                                     json={'motivo': 'Corretiva'})
        else:
            resposta = cliente.post(f"/bloqueios/{bloqueio['id']}/encerrar", headers=admin,
                                    json={'confirmar': True})
        assert resposta.status_code == 503
        assert 'falha de auditoria' not in resposta.text
        assert estados() == anterior
        assert notificacoes == []
    finally:
        with dados.conectar() as conexao:
            conexao.execute('DROP TRIGGER falhar_evento ON historico')
            conexao.execute('DROP FUNCTION falhar_evento()')


def test_RF10_CT12_email_falha_mas_reserva_e_eventos_permanecem(cliente, base, amanha, monkeypatch):
    def falhar(*args):
        raise OSError('SMTP simulado')
    monkeypatch.setattr(email_adapter, 'enviar_confirmacao', falhar)
    reserva = reservar(cliente, base, amanha).json()
    assert reserva['notificacao'] == 'falha'
    resposta = cliente.post(f"/reservas/{reserva['id']}/cancelar", json={'confirmar': True},
                            headers=base['headers']['ana'])
    assert resposta.json()['notificacao'] == 'falha'
    assert len(eventos(cliente, base, 'ana')) == 2
    assert dados.obter_reserva(reserva['id'])['situacao'] == 'cancelada'


def test_RNF05_CT11_dez_tentativas_um_evento(cliente, base, amanha):
    with ThreadPoolExecutor(max_workers=10) as executor:
        resultados = list(executor.map(
            lambda n: reservar(cliente, base, amanha, 'ana' if n % 2 else 'bia',
                               f'{6 + n:02}:00').status_code, range(10),
        ))
    assert resultados.count(201) == 1 and resultados.count(409) == 9
    assert len(eventos(cliente, base, 'ana')) == 1
    assert len(dados.listar_reservas_data(date.fromisoformat(amanha))) == 1


def test_RF09_CT13_edicao_concorrente_com_reserva_preserva_estado(cliente, base, amanha):
    bloqueio = bloquear(cliente, base, amanha).json()

    def tentar(tipo):
        if tipo == 'editar':
            return cliente.patch(f"/bloqueios/{bloqueio['id']}", json={'hora_fim': '11:00'},
                                 headers=base['headers']['admin']).status_code
        return reservar(cliente, base, amanha, hora='11:00').status_code

    with ThreadPoolExecutor(max_workers=2) as executor:
        resultados = list(executor.map(tentar, ['editar', 'reserva']))
    assert resultados[0] == 200 and resultados[1] in (201, 409)
    assert dados.obter_bloqueio(bloqueio['id'])['hora_fim'] == time(11)
    assert len(eventos(cliente, base, entidade='bloqueio')) == 2
    assert len(eventos(cliente, base, 'ana')) == (1 if resultados[1] == 201 else 0)


def test_RF09_CT13_edicao_concorrente_com_novo_bloqueio(cliente, base, amanha):
    bloqueio = bloquear(cliente, base, amanha).json()

    def tentar(tipo):
        if tipo == 'editar':
            return cliente.patch(f"/bloqueios/{bloqueio['id']}", json={'hora_fim': '11:00'},
                                 headers=base['headers']['admin']).status_code
        return bloquear(cliente, base, amanha, '11:00', '12:00').status_code

    with ThreadPoolExecutor(max_workers=2) as executor:
        resultados = list(executor.map(tentar, ['editar', 'novo']))
    assert resultados[0] == 200 and resultados[1] in (201, 409)
    periodos = dados.listar_bloqueios(date.fromisoformat(amanha), somente_ativos=True)
    assert all(a['hora_fim'] <= b['hora_inicio'] for a, b in zip(periodos, periodos[1:]))
    assert len(eventos(cliente, base, entidade='bloqueio')) == (3 if resultados[1] == 201 else 2)


def test_RF10_CT14_script_cria_admin_com_evento_de_bootstrap(base, monkeypatch, capsys):
    from app import criar_admin

    respostas = iter(['Administrador local', 'local@example.com'])
    monkeypatch.setattr('builtins.input', lambda *args: next(respostas))
    monkeypatch.setattr(criar_admin, 'getpass', lambda *args: 'CondoFit-teste-123')
    criar_admin.main()
    assert 'Administrador criado:' in capsys.readouterr().out
    with dados.conectar() as conexao:
        conta = conexao.execute("SELECT id FROM usuarios WHERE email = 'local@example.com'").fetchone()
        evento = conexao.execute('SELECT * FROM historico WHERE entidade = %s AND registro_id = %s',
                                 ('usuario', conta['id'])).fetchone()
    assert evento['origem'] == 'bootstrap_local'
    assert evento['autor_id'] == conta['id']
    assert evento['posterior'] == {'apartamento_id': None, 'administrador': True}


def test_RNF06_CT16_p95_historico_com_dez_mil_eventos(cliente, base, amanha, record_property):
    reserva = reservar(cliente, base, amanha).json()
    with dados.conectar() as conexao:
        conexao.execute('''INSERT INTO historico
            (entidade, registro_id, apartamento_id, autor_id, acao, origem, anterior, posterior)
            SELECT 'reserva', %s, %s, %s, 'EDICAO', 'api', NULL, '{"situacao":"ativa"}'::jsonb
            FROM generate_series(1, 9999)''',
            (reserva['id'], base['apartamentos'][0]['id'], base['usuarios']['ana']['id']))
    tempos = []
    params = {'entidade': 'reserva', 'inicio': '2000-01-01T00:00:00Z',
              'fim': '2100-01-01T00:00:00Z', 'limite': 20}
    for _ in range(100):
        inicio = perf_counter()
        resposta = cliente.get('/historico', params=params, headers=base['headers']['ana'])
        tempos.append(perf_counter() - inicio)
        assert resposta.status_code == 200 and len(resposta.json()) == 20
    p95 = sorted(tempos)[94]
    record_property('RF11_RNF06_eventos', 10000)
    record_property('RF11_RNF06_requisicoes', 100)
    record_property('RF11_RNF06_p95_ms', round(p95 * 1000, 3))
    assert p95 < 2, f'p95 de histórico: {p95:.3f}s'


def test_RF10_CT15_migracao_preserva_base_antiga_sem_inventar_auditoria(base, monkeypatch):
    from uuid import uuid4

    from psycopg.conninfo import conninfo_to_dict, make_conninfo

    schema = 'migracao_' + uuid4().hex
    anterior_dsn = config.DATABASE_URL
    with dados.conectar() as conexao:
        conexao.execute(sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(schema)))
    try:
        opcoes = conninfo_to_dict(anterior_dsn)
        monkeypatch.setattr(config, 'DATABASE_URL', make_conninfo(
            anterior_dsn, options=f'-c search_path={schema}',
        ))
        assert opcoes['dbname'].endswith(('_teste', '_test'))
        # A base real anterior à mudança, sem tabela de histórico ou situação de bloqueio.
        esquema = (config.RAIZ / 'tabelas.sql').read_text(encoding='utf-8')
        esquema = esquema.replace(
            "    situacao varchar(10) NOT NULL DEFAULT 'ativo' CHECK (situacao IN ('ativo', 'encerrado')),\n",
            '',
        )
        with dados.conectar() as conexao:
            conexao.execute(esquema)
            conexao.execute("INSERT INTO apartamentos (bloco, numero) VALUES ('A', '1')")
            conexao.execute('''INSERT INTO usuarios (nome, email, senha_hash, administrador)
                              VALUES ('Legado', 'legado@example.com', 'hash-teste', true)''')
            conexao.execute('''INSERT INTO reservas
                (morador_id, apartamento_id, data, hora_inicio, hora_fim, situacao)
                VALUES (1, 1, '2020-01-01', '10:00', '11:00', 'cancelada')''')
            conexao.execute('''INSERT INTO bloqueios
                (data, hora_inicio, hora_fim, motivo, criado_por)
                VALUES ('2020-01-01', '12:00', '13:00', 'Legado', 1)''')
        dados.iniciar_banco()
        dados.iniciar_banco()  # Reexecutar a migração é seguro e não duplica eventos.
        with dados.conectar() as conexao:
            assert conexao.execute('SELECT count(*) AS n FROM historico').fetchone()['n'] == 0
            assert conexao.execute('SELECT situacao FROM reservas').fetchone()['situacao'] == 'cancelada'
            assert conexao.execute('SELECT motivo, situacao FROM bloqueios').fetchone() == {
                'motivo': 'Legado', 'situacao': 'ativo',
            }
        dados.criar_apartamento('B', '2', 1)
        with dados.conectar() as conexao:
            assert conexao.execute('SELECT count(*) AS n FROM historico').fetchone()['n'] == 1
    finally:
        monkeypatch.setattr(config, 'DATABASE_URL', anterior_dsn)
        with dados.conectar() as conexao:
            conexao.execute(sql.SQL('DROP SCHEMA {} CASCADE').format(sql.Identifier(schema)))
