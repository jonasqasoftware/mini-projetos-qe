import pytest
from classificacao import (
    FALHOU,
    INSTAVEL,
    PASSOU,
    VERDE_COM_REPETICAO,
    VERDE_DE_PRIMEIRA,
    VERMELHA,
    classificar_execucao,
    classificar_teste,
)


def test_passou_na_primeira_tentativa():
    assert classificar_teste([True]) == PASSOU


def test_falhou_em_todas_as_tentativas():
    assert classificar_teste([False, False, False]) == FALHOU


def test_teste_sem_tentativa_e_recusado():
    with pytest.raises(ValueError):
        classificar_teste([])


def test_execucao_com_falha_e_vermelha():
    assert classificar_execucao([PASSOU, FALHOU]) == VERMELHA


def test_execucao_so_com_testes_aprovados_e_verde():
    assert classificar_execucao([PASSOU, PASSOU]) == VERDE_DE_PRIMEIRA


def test_teste_que_so_passou_ao_repetir_e_instavel():
    assert classificar_teste([False, True]) == INSTAVEL


def test_execucao_verde_so_por_repeticao_nao_conta_como_verde_de_primeira():
    assert classificar_execucao([PASSOU, INSTAVEL]) == VERDE_COM_REPETICAO


def test_falha_pesa_mais_que_instabilidade():
    assert classificar_execucao([INSTAVEL, FALHOU]) == VERMELHA
