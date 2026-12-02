import hashlib
import hmac
import secrets


def gerar_hash_senha(senha):
    sal = secrets.token_hex(16)
    repeticoes = 600_000
    resultado = hashlib.pbkdf2_hmac('sha256', senha.encode(), bytes.fromhex(sal), repeticoes)
    return f'pbkdf2_sha256${repeticoes}${sal}${resultado.hex()}'


def conferir_senha(senha, hash_salvo):
    try:
        algoritmo, repeticoes, sal, esperado = hash_salvo.split('$')
        if algoritmo != 'pbkdf2_sha256':
            return False
        resultado = hashlib.pbkdf2_hmac(
            'sha256', senha.encode(), bytes.fromhex(sal), int(repeticoes)
        )
        return hmac.compare_digest(resultado.hex(), esperado)
    except (ValueError, TypeError):
        return False


def gerar_token():
    return secrets.token_urlsafe(32)


def hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()
