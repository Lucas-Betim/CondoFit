from datetime import date, time

from app import config, email_adapter


def test_smtp_usa_tls_e_enviador_configurado(monkeypatch):
    chamadas = []

    class SMTPTeste:
        def __init__(self, host, port, timeout):
            chamadas.append((host, port, timeout))

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def starttls(self, context):
            chamadas.append('tls')

        def login(self, usuario, senha):
            assert usuario == 'usuario-teste' and senha == 'senha-teste'
            chamadas.append('login')

        def send_message(self, mensagem):
            assert mensagem['To'] == 'morador@example.com'
            assert mensagem['From'] == config.EMAIL_REMETENTE
            assert '2030-01-20' in mensagem.get_content()
            assert 'cancelada' in mensagem.get_content()
            chamadas.append('enviado')

    monkeypatch.setattr(config, 'EMAIL_MODO', 'smtp')
    monkeypatch.setattr(config, 'SMTP_HOST', 'smtp.exemplo.local')
    monkeypatch.setattr(config, 'SMTP_USUARIO', 'usuario-teste')
    monkeypatch.setattr(config, 'SMTP_SENHA', 'senha-teste')
    monkeypatch.setattr(config, 'SMTP_TLS', True)
    monkeypatch.setattr(email_adapter.smtplib, 'SMTP', SMTPTeste)
    reserva = {'id': 1, 'apartamento_id': 10, 'data': date(2030, 1, 20),
               'hora_inicio': time(10), 'hora_fim': time(11), 'situacao': 'cancelada'}
    assert email_adapter.enviar_confirmacao(reserva, {'email': 'morador@example.com'}) == 'enviado'
    assert chamadas[1:] == ['tls', 'login', 'enviado']


def test_configuracao_smtp_ausente_nao_informa_envio_com_sucesso(monkeypatch):
    monkeypatch.setattr(config, 'EMAIL_MODO', 'smtp')
    monkeypatch.setattr(config, 'SMTP_HOST', '')
    reserva = {'id': 1, 'apartamento_id': 10, 'data': date(2030, 1, 20),
               'hora_inicio': time(10), 'hora_fim': time(11), 'situacao': 'ativa'}
    assert email_adapter.notificar(reserva, {'email': 'morador@example.com'}) == 'falha'
