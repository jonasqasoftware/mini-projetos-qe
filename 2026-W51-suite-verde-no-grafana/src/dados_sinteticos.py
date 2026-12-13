"""Gera um histórico SINTÉTICO de execuções da suíte e escreve o SQL de carga.

Nenhum número daqui vem de um sistema real. O gerador usa semente fixa para
que o mesmo comando produza sempre o mesmo arquivo.

Uso: python src/dados_sinteticos.py > banco/02-dados.sql
"""

import random
import sys
from dataclasses import dataclass

from classificacao import classificar_execucao, classificar_teste

SEMENTE = 51
DIAS = 30
HORAS_DAS_EXECUCOES = (9, 11, 13, 15, 17, 19)
MAX_TENTATIVAS = 3

# Chance de um teste falhar por motivo alheio ao código (rede, ordem, relógio).
CHANCE_BASE = 0.002
TESTES = (
    "test_login_com_senha_valida",
    "test_login_bloqueia_apos_tentativas",
    "test_cadastro_valida_email",
    "test_carrinho_soma_itens",
    "test_carrinho_aplica_cupom",
    "test_carrinho_remove_item",
    "test_frete_por_cep",
    "test_pagamento_confirma_pedido",
    "test_pagamento_recusa_cartao_vencido",
    "test_estoque_reserva_item",
    "test_busca_ordena_por_preco",
    "test_busca_filtra_categoria",
    "test_relatorio_exporta_csv",
    "test_relatorio_fecha_mes",
    "test_notificacao_envia_email",
    "test_api_pedidos_pagina_resultados",
)


@dataclass(frozen=True)
class Resultado:
    teste: str
    tentativas: int
    classificacao: str
    duracao_s: float
    duracao_repeticoes_s: float


@dataclass(frozen=True)
class Execucao:
    id: int
    minutos_atras: int
    versao: str
    situacao: str
    resultados: tuple[Resultado, ...]

    @property
    def duracao_s(self) -> float:
        return round(sum(r.duracao_s for r in self.resultados), 1)


def chance_de_falha_alheia(teste: str, dia: int) -> float:
    """Cenário do exemplo: um teste piora aos poucos, dois oscilam sempre."""
    if teste == "test_pagamento_confirma_pedido":
        return 0.02 + 0.25 * dia / (DIAS - 1)
    if teste == "test_busca_ordena_por_preco":
        return 0.06
    if teste == "test_relatorio_exporta_csv":
        return 0.04
    return CHANCE_BASE


def falha_de_verdade(teste: str, dia: int) -> bool:
    """Cenário do exemplo: uma regressão real que durou dois dias."""
    return teste == "test_carrinho_aplica_cupom" and dia in (12, 13)


def gerar(semente: int = SEMENTE) -> list[Execucao]:
    rng = random.Random(semente)
    duracao_base = {t: rng.uniform(1.0, 9.0) for t in TESTES}
    execucoes = []
    for dia in range(DIAS):
        for hora in HORAS_DAS_EXECUCOES:
            resultados = []
            for teste in TESTES:
                tentativas: list[bool] = []
                while len(tentativas) < MAX_TENTATIVAS:
                    passou = not falha_de_verdade(teste, dia) and (
                        rng.random() >= chance_de_falha_alheia(teste, dia)
                    )
                    tentativas.append(passou)
                    if passou:
                        break
                cada = [duracao_base[teste] * rng.uniform(0.9, 1.2) for _ in tentativas]
                resultados.append(
                    Resultado(
                        teste=teste,
                        tentativas=len(tentativas),
                        classificacao=classificar_teste(tentativas),
                        duracao_s=round(sum(cada), 1),
                        duracao_repeticoes_s=round(sum(cada[1:]), 1),
                    )
                )
            execucoes.append(
                Execucao(
                    id=len(execucoes) + 1,
                    minutos_atras=(DIAS - 1 - dia) * 1440 + (20 - hora) * 60,
                    versao=f"{rng.getrandbits(28):07x}",
                    situacao=classificar_execucao([r.classificacao for r in resultados]),
                    resultados=tuple(resultados),
                )
            )
    return execucoes


def para_sql(execucoes: list[Execucao]) -> str:
    linhas = [
        "-- Dados SINTÉTICOS gerados por src/dados_sinteticos.py. Não edite à mão.",
        "-- As datas são relativas ao momento em que o banco é criado.",
        "INSERT INTO execucoes (id, inicio, versao, situacao, duracao_s) VALUES",
    ]
    linhas.append(
        ",\n".join(
            f"({e.id}, date_trunc('hour', now()) - interval '{e.minutos_atras} minutes', "
            f"'{e.versao}', '{e.situacao}', {e.duracao_s})"
            for e in execucoes
        )
        + ";"
    )
    linhas.append(
        "INSERT INTO resultados "
        "(execucao_id, teste, tentativas, classificacao, duracao_s, duracao_repeticoes_s) VALUES"
    )
    linhas.append(
        ",\n".join(
            f"({e.id}, '{r.teste}', {r.tentativas}, '{r.classificacao}', "
            f"{r.duracao_s}, {r.duracao_repeticoes_s})"
            for e in execucoes
            for r in e.resultados
        )
        + ";"
    )
    return "\n".join(linhas) + "\n"


if __name__ == "__main__":
    sys.stdout.write(para_sql(gerar()))
