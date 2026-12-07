"""Ponto de entrada da API Flask.

create_app monta a aplicação: lê a configuração, cria as dependências
(modelo, repositório, base) e registra as rotas. Os testes chamam
create_app com outra configuração, sem tocar nos arquivos reais.
"""
import os

from flask import Flask, jsonify

from base_historica import BaseHistorica, CampoInvalido
from configuracao import Configuracao
from erros import ErroRequisicao
from modelo import ModeloPreditivo, ModeloRisco
from repositorio import RepositorioSqlite
from rotas_base import bp_base
from rotas_predicao import bp_predicao
from rotas_simulacoes import bp_simulacoes
from servicos import Servicos, ServicoPredicao, ServicoSimulacoes


def create_app(config: Configuracao | None = None,
               modelo: ModeloPreditivo | None = None) -> Flask:
    config = config or Configuracao.padrao()
    if modelo is None:
        modelo = ModeloRisco(config.caminho_modelo)

    app = Flask(__name__, static_folder=config.caminho_front, static_url_path="")

    predicao = ServicoPredicao(modelo, config.limite_risco)
    app.extensions["risco"] = Servicos(
        predicao=predicao,
        simulacoes=ServicoSimulacoes(RepositorioSqlite(config.caminho_banco), predicao),
        base=BaseHistorica(config.caminho_csv),
    )

    app.register_blueprint(bp_predicao)
    app.register_blueprint(bp_simulacoes)
    app.register_blueprint(bp_base)

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    # Um único ponto converte erros de domínio em respostas HTTP.
    @app.errorhandler(ErroRequisicao)
    def erro_requisicao(erro):
        return jsonify(erro.corpo), erro.status

    @app.errorhandler(CampoInvalido)
    def campo_invalido(erro):
        return jsonify(erro=erro.mensagem, aceitos=erro.aceitos), 400

    return app


if __name__ == "__main__":
    # O modo de depuração do Flask fica desligado por padrão.
    # Para ligar localmente: FLASK_DEBUG=1 python api/app.py
    create_app().run(debug=os.environ.get("FLASK_DEBUG") == "1")
