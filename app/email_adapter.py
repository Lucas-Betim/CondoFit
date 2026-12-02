import logging
import smtplib
import ssl
from email.message import EmailMessage
from uuid import uuid4

from app import config

logger = logging.getLogger(__name__)


def enviar_confirmacao(reserva, usuario, apartamento):
    mensagem = EmailMessage()
    mensagem['From'] = config.EMAIL_REMETENTE
    mensagem['To'] = usuario['email']
    mensagem['Subject'] = f"CondoFit - Reserva {reserva['situacao']}"
    mensagem.set_content(
        f"Reserva: {reserva['id']}\n"
        f"Apartamento: Bloco {apartamento['bloco']}, número {apartamento['numero']}\n"
        f"Data: {reserva['data']}\nHorário: {reserva['hora_inicio']} às {reserva['hora_fim']}\n"
        f"Situação: {reserva['situacao']}\n"
    )
    if config.EMAIL_MODO == 'arquivo':
        config.EMAIL_DIR.mkdir(parents=True, exist_ok=True)
        (config.EMAIL_DIR / f'{uuid4().hex}.eml').write_bytes(mensagem.as_bytes())
        return 'registrado_em_arquivo'
    if config.EMAIL_MODO != 'smtp' or not config.SMTP_HOST:
        raise ValueError('Configure EMAIL_MODO e SMTP_HOST para envio real')
    with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=config.SMTP_TIMEOUT) as smtp:
        if config.SMTP_TLS:
            smtp.starttls(context=ssl.create_default_context())
        if config.SMTP_USUARIO:
            smtp.login(config.SMTP_USUARIO, config.SMTP_SENHA)
        smtp.send_message(mensagem)
    return 'enviado'


def notificar(reserva, usuario, apartamento):
    try:
        return enviar_confirmacao(reserva, usuario, apartamento)
    except (OSError, smtplib.SMTPException, ValueError):
        logger.warning('Falha na notificação da reserva %s', reserva['id'])
        return 'falha'
