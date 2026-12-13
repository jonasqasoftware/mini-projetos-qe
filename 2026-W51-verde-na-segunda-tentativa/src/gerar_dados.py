"""Gera o histórico SINTÉTICO de execuções da suíte usado pelo painel.

Nenhum dado aqui vem de um sistema real. A semente é fixa, então o mesmo
comando sempre gera o mesmo arquivo, e os testes conferem isso.

Uso:
    python src/gerar_dados.py banco/resultados.csv
"""

from __future__ import annotations

import csv
import random
import sys
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

SEMENTE = 51
INICIO = datetime(2026, 11, 9, tzinfo=UTC)
DIAS = 30
EXECUCOES_POR_DIA = 4
TESTES_ESTAVEIS = 36
MAX_TENTATIVAS = 3

# Testes que às vezes falham na primeira tentativa e passam na seguinte.
# O número é a chance de falhar em cada tentativa.
TESTES_INSTAVEIS = {
    "test_checkout_aplica_cupom": 0.18,
    "test_login_expira_sessao": 0.10,
    "test_relatorio_exporta_pdf": 0.06,
}

# Chance de uma falha que nenhuma nova tentativa resolve (um defeito real).
CHANCE_FALHA_REAL = 0.004

COLUNAS = ["execucao_id", "inicio", "dia", "teste", "tentativas", "passou", "duracao_ms"]


@dataclass(frozen=True)
class Resultado:
    execucao_id: int
    inicio: datetime
    teste: str
    tentativas: int
    passou: bool
    duracao_ms: int

    def linha(self) -> list[str]:
        dia = self.inicio.replace(hour=0, minute=0, second=0, microsecond=0)
        return [
            str(self.execucao_id),
            self.inicio.strftime("%Y-%m-%dT%H:%M:%SZ"),
            dia.strftime("%Y-%m-%dT%H:%M:%SZ"),
            self.teste,
            str(self.tentativas),
            "true" if self.passou else "false",
            str(self.duracao_ms),
        ]


def nomes_dos_testes() -> list[str]:
    estaveis = [f"test_estavel_{n:02d}" for n in range(1, TESTES_ESTAVEIS + 1)]
    return estaveis + list(TESTES_INSTAVEIS)


def executar_teste(rng: random.Random, teste: str) -> tuple[int, bool, int]:
    """Devolve (tentativas, passou no fim, duração somada das tentativas em ms)."""
    chance_instavel = TESTES_INSTAVEIS.get(teste, 0.0)
    falha_real = rng.random() < CHANCE_FALHA_REAL
    duracao_base = rng.randint(800, 4000)
    duracao = 0
    for tentativa in range(1, MAX_TENTATIVAS + 1):
        duracao += duracao_base + rng.randint(0, 300)
        if falha_real:
            continue
        if rng.random() >= chance_instavel:
            return tentativa, True, duracao
    return MAX_TENTATIVAS, False, duracao


def gerar() -> list[Resultado]:
    rng = random.Random(SEMENTE)
    resultados: list[Resultado] = []
    execucao_id = 0
    for dia in range(DIAS):
        for n in range(EXECUCOES_POR_DIA):
            execucao_id += 1
            inicio = INICIO + timedelta(days=dia, hours=9 + 3 * n, minutes=rng.randint(0, 59))
            for teste in nomes_dos_testes():
                tentativas, passou, duracao = executar_teste(rng, teste)
                resultados.append(
                    Resultado(execucao_id, inicio, teste, tentativas, passou, duracao)
                )
    return resultados


def escrever_csv(resultados: list[Resultado], destino: Path) -> None:
    with destino.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo, lineterminator="\n")
        escritor.writerow(COLUNAS)
        for resultado in resultados:
            escritor.writerow(resultado.linha())


if __name__ == "__main__":
    destino = Path(sys.argv[1] if len(sys.argv) > 1 else "banco/resultados.csv")
    escrever_csv(gerar(), destino)
    print(f"{destino}: {DIAS * EXECUCOES_POR_DIA} execuções sintéticas gravadas")
