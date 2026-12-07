"""Rotas da base histórica. Leem parâmetros da URL e delegam ao BaseHistorica."""
from flask import Blueprint, jsonify, request

from rotas_comum import limitar, obter_servicos

bp_base = Blueprint("base", __name__, url_prefix="/api/base")


@bp_base.get("/resumo")
def resumo_base():
    return jsonify(obter_servicos().base.resumo())


@bp_base.get("/taxas")
def taxas_por_categoria():
    campo = request.args.get("campo", "")
    return jsonify(obter_servicos().base.taxas(campo))


@bp_base.get("/distribuicao")
def distribuicao():
    campo = request.args.get("campo", "")
    faixas = limitar(request.args.get("faixas", default=10, type=int), 3, 30)
    return jsonify(obter_servicos().base.distribuicao(campo, faixas))


@bp_base.get("/registros")
def registros():
    pagina = max(1, request.args.get("pagina", default=1, type=int))
    tamanho = limitar(request.args.get("tamanho", default=50, type=int), 1, 200)
    return jsonify(obter_servicos().base.registros(
        risco=request.args.get("risco", type=int),
        finalidade=request.args.get("finalidade"),
        idade_min=request.args.get("idade_min", type=float),
        idade_max=request.args.get("idade_max", type=float),
        valor_min=request.args.get("valor_min", type=float),
        valor_max=request.args.get("valor_max", type=float),
        pagina=pagina,
        tamanho=tamanho,
    ))
