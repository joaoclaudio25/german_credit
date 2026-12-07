"""Erros que a API devolve ao cliente, com status HTTP e corpo JSON."""


class ErroRequisicao(Exception):
    def __init__(self, corpo, status=400):
        super().__init__(corpo.get("erro", ""))
        self.corpo = corpo
        self.status = status
