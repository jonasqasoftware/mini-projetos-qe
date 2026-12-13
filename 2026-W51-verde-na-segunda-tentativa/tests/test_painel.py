"""Confere, contra o CSV, o que cada quadro do painel mostra."""

import csv
from collections import defaultdict

import pytest
from painel import CSV_PADRAO, carregar_banco, carregar_painel, consulta_do_painel, executar


@pytest.fixture(scope="module")
def banco():
    return carregar_banco()


@pytest.fixture(scope="module")
def painel():
    return carregar_painel()


@pytest.fixture(scope="module")
def execucoes():
    """Resumo por execução calculado direto do CSV, sem passar pelo SQL do painel."""
    resumo = defaultdict(lambda: {"falhas": 0, "novas_tentativas": 0})
    with CSV_PADRAO.open(encoding="utf-8", newline="") as arquivo:
        for linha in csv.DictReader(arquivo):
            execucao = resumo[linha["execucao_id"]]
            execucao["falhas"] += linha["passou"] == "false"
            execucao["novas_tentativas"] += int(linha["tentativas"]) > 1
    return list(resumo.values())


def porcentagem(parte, total):
    return round(100 * parte / total, 1)


def test_todos_os_quadros_usam_a_fonte_provisionada(painel):
    for quadro in painel["panels"]:
        assert quadro["datasource"]["uid"] == "historico-suite", quadro["title"]


def test_todas_as_consultas_rodam_e_devolvem_linhas(banco, painel):
    for quadro in painel["panels"]:
        assert executar(banco, quadro["targets"][0]["rawSql"]), quadro["title"]


def test_execucoes_verdes(banco, painel, execucoes):
    verdes = [e for e in execucoes if e["falhas"] == 0]
    [(valor,)] = executar(banco, consulta_do_painel(painel, "Execuções verdes"))
    assert valor == porcentagem(len(verdes), len(execucoes))
