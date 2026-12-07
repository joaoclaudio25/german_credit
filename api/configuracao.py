"""Configuração da aplicação: caminhos e parâmetros de negócio, em um lugar só."""
import os
from dataclasses import dataclass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


@dataclass(frozen=True)
class Configuracao:
    caminho_modelo: str = os.path.join(BASE_DIR, "model", "modelo_risco_credito.joblib")
    caminho_csv: str = os.path.join(BASE_DIR, "..", "MachineLearning", "data", "german_credit.csv")
    caminho_banco: str = os.path.join(BASE_DIR, "data", "simulacoes.db")
    caminho_front: str = os.path.join(BASE_DIR, "..", "front")
    # Probabilidade acima deste valor é classificada como mau pagador.
    limite_risco: float = 0.5

    @classmethod
    def padrao(cls):
        """Configuração de execução. A variável SIMULACOES_DB, se existir, troca o banco."""
        banco = os.environ.get("SIMULACOES_DB")
        return cls(caminho_banco=banco) if banco else cls()
