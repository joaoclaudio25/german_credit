"""Regras de negócio: o que é uma predição e o que é uma simulação salva.

Os serviços recebem o modelo e o repositório por construtor (injeção de
dependência). Assim, eles não criam conexões nem carregam arquivos por conta própria.
"""
from dataclasses import dataclass
from datetime import datetime

from base_historica import BaseHistorica
from modelo import ModeloPreditivo


class ServicoPredicao:
    def __init__(self, modelo: ModeloPreditivo, limite: float):
        self._modelo = modelo
        self._limite = limite

    def calcular(self, entrada: dict) -> dict:
        probabilidade = self._modelo.probabilidade_mau_pagador(entrada)
        return {
            "probabilidade_mau_pagador": round(probabilidade, 4),
            "mau_pagador": probabilidade >= self._limite,
        }


class ServicoSimulacoes:
    def __init__(self, repositorio, predicao: ServicoPredicao):
        self._repositorio = repositorio
        self._predicao = predicao

    def salvar(self, entrada: dict) -> dict:
        resultado = self._predicao.calcular(entrada)
        criado_em = datetime.now().isoformat(timespec="seconds")
        novo_id = self._repositorio.salvar(
            entrada, criado_em,
            resultado["probabilidade_mau_pagador"], resultado["mau_pagador"])
        return {"id": novo_id, "criado_em": criado_em, **resultado}

    def listar(self, limite: int) -> list[dict]:
        return self._repositorio.listar(limite)

    def buscar(self, sim_id: int) -> dict | None:
        return self._repositorio.buscar(sim_id)


@dataclass
class Servicos:
    predicao: ServicoPredicao
    simulacoes: ServicoSimulacoes
    base: BaseHistorica
