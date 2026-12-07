"""Rota de predição: POST /api/predict. Não salva nada."""
from flask import Blueprint, jsonify, request

from rotas_comum import obter_servicos
from validacao import validar_entrada

bp_predicao = Blueprint("predicao", __name__, url_prefix="/api")


@bp_predicao.post("/predict")
def predict():
    entrada = validar_entrada(request.get_json(silent=True))
    return jsonify(obter_servicos().predicao.calcular(entrada))
