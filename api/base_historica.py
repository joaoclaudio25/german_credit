"""Consultas sobre a base histórica (German Credit).

Responsabilidade única: calcular resumos, taxas, distribuições e filtros
sobre o CSV. Não conhece HTTP: quando um campo é inválido, levanta
CampoInvalido, e quem traduz isso em resposta é a camada de rotas.
"""
import json

import pandas as pd


class CampoInvalido(Exception):
    def __init__(self, mensagem, aceitos):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.aceitos = aceitos


class BaseHistorica:
    def __init__(self, caminho_csv: str):
        self._base = pd.read_csv(caminho_csv)
        self.campos_categoricos = [c for c in self._base.columns
                                   if not pd.api.types.is_numeric_dtype(self._base[c])]
        self.campos_numericos = [c for c in self._base.select_dtypes(include="number").columns
                                 if c != "credit_risk"]

    def resumo(self) -> dict:
        total = len(self._base)
        maus = int(self._base["credit_risk"].sum())
        return {"total": total, "bons": total - maus, "maus": maus,
                "taxa_mau": round(maus / total, 4)}

    def taxas(self, campo: str) -> dict:
        if campo not in self.campos_categoricos:
            raise CampoInvalido("Campo categórico inválido.", self.campos_categoricos)
        agrupado = self._base.groupby(campo)["credit_risk"].agg(["count", "mean"])
        itens = [
            {"categoria": categoria, "quantidade": int(linha["count"]),
             "taxa_mau": round(float(linha["mean"]), 4)}
            for categoria, linha in agrupado.iterrows()
        ]
        return {"campo": campo, "itens": itens}

    def distribuicao(self, campo: str, faixas: int) -> dict:
        if campo not in self.campos_numericos:
            raise CampoInvalido("Campo numérico inválido.", self.campos_numericos)
        cortes = pd.cut(self._base[campo], bins=faixas, include_lowest=True)
        tabela = pd.crosstab(cortes, self._base["credit_risk"])
        itens = [
            {"faixa": str(faixa), "bons": int(linha.get(0, 0)), "maus": int(linha.get(1, 0))}
            for faixa, linha in tabela.iterrows()
        ]
        return {"campo": campo, "itens": itens}

    def registros(self, risco=None, finalidade=None, idade_min=None, idade_max=None,
                  valor_min=None, valor_max=None, pagina=1, tamanho=50) -> dict:
        df = self._base
        if risco in (0, 1):
            df = df[df["credit_risk"] == risco]
        if finalidade:
            df = df[df["purpose"] == finalidade]
        if idade_min is not None:
            df = df[df["age"] >= idade_min]
        if idade_max is not None:
            df = df[df["age"] <= idade_max]
        if valor_min is not None:
            df = df[df["credit_amount"] >= valor_min]
        if valor_max is not None:
            df = df[df["credit_amount"] <= valor_max]

        inicio = (pagina - 1) * tamanho
        trecho = df.iloc[inicio:inicio + tamanho]
        return {
            "total": len(df), "pagina": pagina, "tamanho": tamanho,
            "itens": json.loads(trecho.to_json(orient="records")),
        }
