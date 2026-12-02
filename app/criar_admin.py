from getpass import getpass

from pydantic import TypeAdapter
from pydantic.networks import EmailStr

from app import dados, seguranca


def main():
    nome = input('Nome do administrador: ').strip()
    email = str(TypeAdapter(EmailStr).validate_python(input('E-mail: ').strip())).lower()
    senha = getpass('Senha (8 a 128 caracteres): ')
    if len(nome) < 2 or not 8 <= len(senha) <= 128:
        raise SystemExit('Informe nome com pelo menos 2 caracteres e senha com 8 a 128 caracteres')
    if senha != getpass('Confirme a senha: '):
        raise SystemExit('Senhas diferentes')
    usuario = dados.criar_usuario(nome, email, seguranca.gerar_hash_senha(senha),
                                  administrador=True, origem='bootstrap_local')
    print(f"Administrador criado: {usuario['id']}. Use /login para obter seu token.")


if __name__ == '__main__':
    main()
