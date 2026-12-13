from collections import Counter

import gerar_dados
from painel import CSV_PADRAO


def test_csv_do_repositorio_e_o_que_o_gerador_produz(tmp_path):
    destino = tmp_path / "resultados.csv"
    gerar_dados.escrever_csv(gerar_dados.gerar(), destino)
    assert destino.read_text(encoding="utf-8") == CSV_PADRAO.read_text(encoding="utf-8")


def test_cada_execucao_tem_todos_os_testes():
    resultados = gerar_dados.gerar()
    por_execucao = Counter(r.execucao_id for r in resultados)
    assert len(por_execucao) == gerar_dados.DIAS * gerar_dados.EXECUCOES_POR_DIA
    assert set(por_execucao.values()) == {len(gerar_dados.nomes_dos_testes())}


def test_falha_final_so_depois_de_esgotar_as_tentativas():
    for resultado in gerar_dados.gerar():
        assert 1 <= resultado.tentativas <= gerar_dados.MAX_TENTATIVAS
        if not resultado.passou:
            assert resultado.tentativas == gerar_dados.MAX_TENTATIVAS
