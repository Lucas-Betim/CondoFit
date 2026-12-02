class ErroNegocio(Exception):
    def __init__(self, status, mensagem):
        self.status = status
        self.mensagem = mensagem
        super().__init__(mensagem)
