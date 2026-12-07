"""Modelo de risco: carrega o pipeline treinado e calcula a probabilidade.

ModeloPreditivo é a interface mínima que o restante da aplicação usa.
Qualquer objeto com esse método pode substituir o modelo real, o que
facilita os testes e futuras trocas de modelo (princípios ISP e DIP).
"""
from typing import Protocol

import joblib
import pandas as pd

from validacao import FEATURES


class ModeloPreditivo(Protocol):
    def probabilidade_mau_pagador(self, entrada: dict) -> float: ...


class ModeloRisco:
    """Pipeline treinado no Colab, salvo com joblib."""

    def __init__(self, caminho_arquivo: str):
        self._pipeline = joblib.load(caminho_arquivo)

    def probabilidade_mau_pagador(self, entrada: dict) -> float:
        registro = pd.DataFrame([entrada], columns=FEATURES)
        return float(self._pipeline.predict_proba(registro)[0, 1])
