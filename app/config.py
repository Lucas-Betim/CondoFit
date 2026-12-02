import os
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / '.env')

DATABASE_URL = os.getenv('DATABASE_URL', '')
FUSO = ZoneInfo(os.getenv('FUSO_HORARIO', 'America/Sao_Paulo'))
HORA_ABERTURA = int(os.getenv('HORA_ABERTURA', '6'))
HORA_FECHAMENTO = int(os.getenv('HORA_FECHAMENTO', '22'))
SESSAO_HORAS = int(os.getenv('SESSAO_HORAS', '8'))
if not 0 <= HORA_ABERTURA < HORA_FECHAMENTO <= 23:
    raise ValueError('Funcionamento deve começar e terminar no mesmo dia, entre 0 e 23 horas')
if not 1 <= SESSAO_HORAS <= 24:
    raise ValueError('SESSAO_HORAS deve ficar entre 1 e 24')

EMAIL_MODO = os.getenv('EMAIL_MODO', 'arquivo')
EMAIL_DIR = Path(os.getenv('EMAIL_DIR', str(RAIZ / 'emails')))
EMAIL_REMETENTE = os.getenv('EMAIL_REMETENTE', 'condofit@example.com')
SMTP_HOST = os.getenv('SMTP_HOST', '')
SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
SMTP_USUARIO = os.getenv('SMTP_USUARIO', '')
SMTP_SENHA = os.getenv('SMTP_SENHA', '')
SMTP_TLS = os.getenv('SMTP_TLS', 'true').lower() == 'true'
SMTP_TIMEOUT = float(os.getenv('SMTP_TIMEOUT', '2'))
