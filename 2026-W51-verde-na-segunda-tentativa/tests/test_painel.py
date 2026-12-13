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


def test_painel_separa_o_verde_que_precisou_de_nova_tentativa(banco, painel, execucoes):
    verdes = [e for e in execucoes if e["falhas"] == 0]
    com_nova_tentativa = [e for e in verdes if e["novas_tentativas"] > 0]

    sql = consulta_do_painel(painel, "Verdes que precisaram de nova tentativa")
    [(valor,)] = executar(banco, sql)

    assert valor == porcentagem(len(com_nova_tentativa), len(verdes))


def test_verde_de_primeira_mais_verde_com_nova_tentativa_somam_as_verdes(banco, painel):
    linhas = executar(banco, consulta_do_painel(painel, "Execuções por dia"))
    verde_de_primeira = sum(linha[1] for linha in linhas)
    verde_com_nova_tentativa = sum(linha[2] for linha in linhas)
    vermelhas = sum(linha[3] for linha in linhas)

    [(verdes,)] = executar(banco, consulta_do_painel(painel, "Execuções verdes"))
    total = verde_de_primeira + verde_com_nova_tentativa + vermelhas

    assert len(linhas) == 30
    assert verdes == porcentagem(verde_de_primeira + verde_com_nova_tentativa, total)


def test_tabela_aponta_os_testes_que_mais_dependem_de_nova_tentativa(banco, painel):
    titulo = "Testes que mais precisaram de nova tentativa"
    linhas = executar(banco, consulta_do_painel(painel, titulo))
    assert linhas[0][0] == "test_checkout_aplica_cupom"
    contagens = [linha[1] for linha in linhas]
    assert contagens == sorted(contagens, reverse=True)
