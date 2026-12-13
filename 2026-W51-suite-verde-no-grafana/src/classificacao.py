"""Classificação do resultado de cada teste e de cada execução da suíte.

A CI repete um teste que falhou até ele passar ou acabarem as tentativas.
Cada teste chega aqui como a lista de resultados das tentativas, em ordem.
"""

PASSOU = "passou"
INSTAVEL = "instavel"
FALHOU = "falhou"

VERDE_DE_PRIMEIRA = "verde_de_primeira"
VERDE_COM_REPETICAO = "verde_com_repeticao"
VERMELHA = "vermelha"


def classificar_teste(tentativas: list[bool]) -> str:
    """Classifica um teste pela lista de tentativas (True = passou).

    Passou de primeira: passou. Falhou e depois passou: instável.
    Terminou falhando: falhou.
    """
    if not tentativas:
        raise ValueError("um teste precisa de pelo menos uma tentativa")
    if not tentativas[-1]:
        return FALHOU
    if len(tentativas) > 1:
        return INSTAVEL
    return PASSOU


def classificar_execucao(classificacoes: list[str]) -> str:
    """Classifica uma execução da suíte pelas classificações dos seus testes."""
    if FALHOU in classificacoes:
        return VERMELHA
    if INSTAVEL in classificacoes:
        return VERDE_COM_REPETICAO
    return VERDE_DE_PRIMEIRA
