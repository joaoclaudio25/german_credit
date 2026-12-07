"""Utilitários compartilhados pelas rotas."""
from flask import current_app

from servicos import Servicos


def obter_servicos() -> Servicos:
    return current_app.extensions["risco"]


def limitar(valor: int, minimo: int, maximo: int) -> int:
    """Mantém um parâmetro de consulta dentro de limites seguros."""
    return max(minimo, min(valor, maximo))
