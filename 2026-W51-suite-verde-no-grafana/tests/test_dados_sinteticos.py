from pathlib import Path

from classificacao import INSTAVEL, PASSOU, VERDE_COM_REPETICAO, classificar_execucao
from dados_sinteticos import MAX_TENTATIVAS, gerar, para_sql

PASTA = Path(__file__).resolve().parents[1]


def test_arquivo_de_carga_e_o_que_o_gerador_produz():
    """Quem mexer no gerador precisa gerar o SQL de novo (ver README)."""
    gravado = (PASTA / "banco" / "02-dados.sql").read_text(encoding="utf-8")
    assert gravado == para_sql(gerar())


def test_gerador_e_reproduzivel():
    assert gerar() == gerar()


def test_situacao_de_cada_execucao_vem_da_classificacao_dos_testes():
    for execucao in gerar():
        classes = [r.classificacao for r in execucao.resultados]
        assert execucao.situacao == classificar_execucao(classes)


def test_tentativas_respeitam_o_limite_e_o_tempo_repetido_so_existe_com_repeticao():
    for execucao in gerar():
        for r in execucao.resultados:
            assert 1 <= r.tentativas <= MAX_TENTATIVAS
            assert (r.duracao_repeticoes_s > 0) == (r.tentativas > 1)
            if r.classificacao == PASSOU:
                assert r.tentativas == 1


def test_historico_tem_verde_que_so_veio_com_repeticao():
    """Sem esse caso no exemplo, o painel não teria o que mostrar."""
    execucoes = gerar()
    assert any(e.situacao == VERDE_COM_REPETICAO for e in execucoes)
    assert any(r.classificacao == INSTAVEL for e in execucoes for r in e.resultados)
