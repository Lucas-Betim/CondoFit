import os
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg.conninfo import conninfo_to_dict, make_conninfo

from app import config, dados, seguranca
from app.main import app


@pytest.fixture(scope='session')
def banco_teste():
    dsn = os.getenv('TEST_DATABASE_URL', '')
    if not dsn:
        pytest.skip('Defina TEST_DATABASE_URL para executar a integração com PostgreSQL')
    nome_banco = conninfo_to_dict(dsn).get('dbname', '')
    if not nome_banco.endswith(('_teste', '_test')) or dsn == config.DATABASE_URL:
        pytest.fail('Use um banco terminado em _teste ou _test, diferente de DATABASE_URL')
    schema = 'condofit_' + uuid4().hex
    with psycopg.connect(dsn) as conexao:
        conexao.execute(f'CREATE SCHEMA {schema}')
    anterior = config.DATABASE_URL
    config.DATABASE_URL = make_conninfo(dsn, options=f'-c search_path={schema}')
    dados.iniciar_banco()
    yield schema
    config.DATABASE_URL = anterior
    with psycopg.connect(dsn) as conexao:
        # O nome vem exclusivamente do UUID gerado acima, nunca de entrada do usuário.
        conexao.execute(f'DROP SCHEMA {schema} CASCADE')


@pytest.fixture(scope='session')
def senha_hash_teste():
    return seguranca.gerar_hash_senha('CondoFit-teste-123')


@pytest.fixture
def base(banco_teste, senha_hash_teste, monkeypatch, tmp_path):
    with dados.conectar() as conexao:
        conexao.execute(
            '''TRUNCATE historico, sessoes, reservas, bloqueios, usuarios, apartamentos
               RESTART IDENTITY CASCADE'''
        )
    monkeypatch.setattr(config, 'EMAIL_MODO', 'arquivo')
    monkeypatch.setattr(config, 'EMAIL_DIR', tmp_path / 'emails')
    admin = dados.criar_usuario('Administrador', 'admin@example.com', senha_hash_teste,
                                administrador=True, origem='bootstrap_local')
    apt1 = dados.criar_apartamento('A', '101', admin['id'])
    apt2 = dados.criar_apartamento('B', '101', admin['id'])
    ana = dados.criar_usuario('Ana', 'ana@example.com', senha_hash_teste, apt1['id'],
                             autor_id=admin['id'])
    bia = dados.criar_usuario('Bia', 'bia@example.com', senha_hash_teste, apt1['id'],
                             autor_id=admin['id'])
    caio = dados.criar_usuario('Caio', 'caio@example.com', senha_hash_teste, apt2['id'],
                              autor_id=admin['id'])
    usuarios = {'admin': admin, 'ana': ana, 'bia': bia, 'caio': caio}
    headers = {}
    for nome, usuario in usuarios.items():
        token = seguranca.gerar_token()
        dados.criar_sessao(seguranca.hash_token(token), usuario['id'],
                           datetime.now(timezone.utc) + timedelta(hours=1))
        headers[nome] = {'Authorization': f'Bearer {token}'}
    return {'usuarios': usuarios, 'headers': headers, 'apartamentos': [apt1, apt2]}


@pytest.fixture
def cliente(base):
    with TestClient(app) as cliente:
        yield cliente


@pytest.fixture
def amanha():
    return (datetime.now(config.FUSO) + timedelta(days=1)).date().isoformat()
