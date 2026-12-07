"""Rotas do histórico de simulações salvas."""
from flask import Blueprint, jsonify, request

from rotas_comum import limitar, obter_servicos
from validacao import validar_entrada

bp_simulacoes = Blueprint("simulacoes", __name__, url_prefix="/api")


@bp_simulacoes.post("/simulacoes")
def salvar_simulacao():
    entrada = validar_entrada(request.get_json(silent=True))
    return jsonify(obter_servicos().simulacoes.salvar(entrada)), 201


@bp_simulacoes.get("/simulacoes")
def listar_simulacoes():
    limite = limitar(request.args.get("limite", default=50, type=int), 1, 500)
    return jsonify(obter_servicos().simulacoes.listar(limite))


@bp_simulacoes.get("/simulacoes/<int:sim_id>")
def detalhar_simulacao(sim_id):
    simulacao = obter_servicos().simulacoes.buscar(sim_id)
    if simulacao is None:
        return jsonify(erro="Simulação não encontrada."), 404
    return jsonify(simulacao)
