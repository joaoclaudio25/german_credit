"""Persistência das simulações salvas, em SQLite.

RepositorioSimulacoes define o contrato. RepositorioSqlite é uma implementação.
Para trocar de banco, basta criar outra classe com os mesmos métodos.
"""
import json
import os
import sqlite3
from contextlib import closing
from typing import Protocol


class RepositorioSimulacoes(Protocol):
    def salvar(self, entrada: dict, criado_em: str, probabilidade: float, mau_pagador: bool) -> int: ...
    def listar(self, limite: int) -> list[dict]: ...
    def buscar(self, sim_id: int) -> dict | None: ...


class RepositorioSqlite:
    def __init__(self, caminho_banco: str):
        self._caminho = caminho_banco
        self._criar_tabela()

    def _conectar(self):
        os.makedirs(os.path.dirname(self._caminho), exist_ok=True)
        conexao = sqlite3.connect(self._caminho)
        conexao.row_factory = sqlite3.Row
        return conexao

    def _criar_tabela(self):
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute(
                """
                CREATE TABLE IF NOT EXISTS simulacoes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    criado_em TEXT NOT NULL,
                    entrada TEXT NOT NULL,
                    probabilidade REAL NOT NULL,
                    mau_pagador INTEGER NOT NULL
                )
                """
            )

    @staticmethod
    def _serializar(linha) -> dict:
        return {
            "id": linha["id"],
            "criado_em": linha["criado_em"],
            "entrada": json.loads(linha["entrada"]),
            "probabilidade_mau_pagador": linha["probabilidade"],
            "mau_pagador": bool(linha["mau_pagador"]),
        }

    def salvar(self, entrada, criado_em, probabilidade, mau_pagador) -> int:
        # Valores sempre como parâmetros (?), nunca concatenados ao SQL.
        with closing(self._conectar()) as conexao, conexao:
            cursor = conexao.execute(
                "INSERT INTO simulacoes (criado_em, entrada, probabilidade, mau_pagador) "
                "VALUES (?, ?, ?, ?)",
                (criado_em, json.dumps(entrada, ensure_ascii=False), probabilidade, int(mau_pagador)),
            )
            return cursor.lastrowid

    def listar(self, limite):
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute(
                "SELECT * FROM simulacoes ORDER BY id DESC LIMIT ?", (limite,)
            ).fetchall()
        return [self._serializar(linha) for linha in linhas]

    def buscar(self, sim_id):
        with closing(self._conectar()) as conexao:
            linha = conexao.execute(
                "SELECT * FROM simulacoes WHERE id = ?", (sim_id,)
            ).fetchone()
        return self._serializar(linha) if linha is not None else None
