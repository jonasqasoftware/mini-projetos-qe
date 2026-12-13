import pytest
from classificacao import (
    FALHOU,
    PASSOU,
    VERDE,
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
    assert classificar_execucao([PASSOU, PASSOU]) == VERDE
