"""Conferências do painel que não precisam do Grafana no ar."""

import json
import re
from pathlib import Path

PASTA = Path(__file__).resolve().parents[1]
PAINEL = json.loads((PASTA / "grafana" / "dashboards" / "suite-verde.json").read_text("utf-8"))
FONTE = (PASTA / "grafana" / "provisioning" / "datasources" / "qualidade.yaml").read_text("utf-8")
ESQUEMA = (PASTA / "banco" / "01-esquema.sql").read_text("utf-8")

TABELAS = set(re.findall(r"CREATE TABLE (\w+)", ESQUEMA))


def consultas():
    for painel in PAINEL["panels"]:
        for alvo in painel.get("targets", []):
            yield painel["title"], alvo


def test_todo_painel_com_consulta_usa_a_fonte_provisionada():
    uid = re.search(r"uid: (\S+)", FONTE).group(1)
    for titulo, alvo in consultas():
        assert alvo["datasource"]["uid"] == uid, titulo


def test_consultas_so_leem_tabelas_que_existem():
    for titulo, alvo in consultas():
        sql = alvo["rawSql"]
        usadas = set(re.findall(r"(?:FROM|JOIN)\s+(\w+)", sql, re.IGNORECASE))
        assert usadas - {"pior"} <= TABELAS, titulo


def test_consultas_respeitam_o_periodo_escolhido_no_painel():
    for titulo, alvo in consultas():
        assert "$__timeFilter(" in alvo["rawSql"], titulo


def test_painel_avisa_que_os_dados_sao_sinteticos():
    textos = [p["options"]["content"] for p in PAINEL["panels"] if p["type"] == "text"]
    assert any("sintéticos" in t.lower() for t in textos)
