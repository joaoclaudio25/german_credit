"""Validação da entrada de uma simulação de risco.

Única responsabilidade: garantir que os dados recebidos têm o formato
e os códigos aceitos pelo modelo. Não sabe nada de HTTP nem de banco.
"""
from erros import ErroRequisicao

FEATURES_CAT = ["status_checking_account", "credit_history", "purpose",
                "savings_account", "employment_since"]
FEATURES_NUM = ["duration_months", "credit_amount", "age"]
FEATURES = FEATURES_CAT + FEATURES_NUM

# Códigos aceitos para cada categórica (códigos do dataset German Credit).
CATEGORIAS_VALIDAS = {
    "status_checking_account": {"A11", "A12", "A13", "A14"},
    "credit_history": {"A30", "A31", "A32", "A33", "A34"},
    "purpose": {"A40", "A41", "A410", "A42", "A43", "A44", "A45", "A46", "A48", "A49"},
    "savings_account": {"A61", "A62", "A63", "A64", "A65"},
    "employment_since": {"A71", "A72", "A73", "A74", "A75"},
}


def validar_entrada(dados):
    """Devolve um dicionário limpo com as 8 features, ou levanta ErroRequisicao."""
    if not isinstance(dados, dict):
        raise ErroRequisicao({"erro": "Envie um JSON com as 8 features."}, 400)

    faltando = [campo for campo in FEATURES if campo not in dados]
    if faltando:
        raise ErroRequisicao({"erro": "Campos faltando.", "campos": faltando}, 400)

    entrada = {}
    for campo in FEATURES_NUM:
        try:
            entrada[campo] = float(dados[campo])
        except (TypeError, ValueError):
            raise ErroRequisicao(
                {"erro": f"O campo '{campo}' precisa ser numérico."}, 400)

    for campo in FEATURES_CAT:
        valor = dados[campo]
        if not isinstance(valor, str) or valor not in CATEGORIAS_VALIDAS[campo]:
            raise ErroRequisicao({
                "erro": f"Valor inválido para '{campo}'.",
                "aceitos": sorted(CATEGORIAS_VALIDAS[campo]),
            }, 400)
        entrada[campo] = valor

    return entrada
