"""Roda as consultas do painel do Grafana sobre o CSV, sem Grafana e sem PostgreSQL.

As consultas do painel usam SQL comum aos dois bancos. Aqui elas rodam num
SQLite em memória, para que os testes confiram o que cada painel mostra.
"""

from __future__ import annotations

import csv
import json
import re
import sqlite3
from pathlib import Path

PASTA = Path(__file__).resolve().parents[1]
CSV_PADRAO = PASTA / "banco" / "resultados.csv"
PAINEL_PADRAO = PASTA / "grafana" / "dashboards" / "saude-da-suite.json"

_FILTRO_DE_TEMPO = re.compile(r"\$__timeFilter\(\s*\w+\s*\)")


def carregar_banco(caminho_csv: Path = CSV_PADRAO) -> sqlite3.Connection:
    banco = sqlite3.connect(":memory:")
    banco.execute(
        "CREATE TABLE resultados (execucao_id INTEGER, inicio TEXT, dia TEXT, teste TEXT,"
        " tentativas INTEGER, passou INTEGER, duracao_ms INTEGER)"
    )
    with caminho_csv.open(encoding="utf-8", newline="") as arquivo:
        linhas = [
            (
                int(linha["execucao_id"]),
                linha["inicio"],
                linha["dia"],
                linha["teste"],
                int(linha["tentativas"]),
                1 if linha["passou"] == "true" else 0,
                int(linha["duracao_ms"]),
            )
            for linha in csv.DictReader(arquivo)
        ]
    banco.executemany("INSERT INTO resultados VALUES (?, ?, ?, ?, ?, ?, ?)", linhas)
    return banco


def carregar_painel(caminho: Path = PAINEL_PADRAO) -> dict:
    return json.loads(caminho.read_text(encoding="utf-8"))


def consulta_do_painel(painel: dict, titulo: str) -> str:
    """Devolve o SQL do painel com esse título, ou falha se o painel não existir."""
    for item in painel["panels"]:
        if item["title"] == titulo:
            return item["targets"][0]["rawSql"]
    titulos = [item["title"] for item in painel["panels"]]
    raise LookupError(f"o painel não tem o quadro {titulo!r}; quadros existentes: {titulos}")


def executar(banco: sqlite3.Connection, sql: str) -> list[tuple]:
    """Executa a consulta trocando o filtro de tempo do Grafana por 'sem filtro'."""
    return banco.execute(_FILTRO_DE_TEMPO.sub("1 = 1", sql)).fetchall()
