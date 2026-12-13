"""Classificação do resultado de cada teste e de cada execução da suíte.

A CI repete um teste que falhou até ele passar ou acabarem as tentativas.
Cada teste chega aqui como a lista de resultados das tentativas, em ordem.
"""

PASSOU = "passou"
FALHOU = "falhou"

VERDE = "verde"
VERMELHA = "vermelha"


def classificar_teste(tentativas: list[bool]) -> str:
    """Classifica um teste pela lista de tentativas (True = passou)."""
    if not tentativas:
        raise ValueError("um teste precisa de pelo menos uma tentativa")
    return PASSOU if tentativas[-1] else FALHOU


def classificar_execucao(classificacoes: list[str]) -> str:
    """Classifica uma execução da suíte pelas classificações dos seus testes."""
    if FALHOU in classificacoes:
        return VERMELHA
    return VERDE
