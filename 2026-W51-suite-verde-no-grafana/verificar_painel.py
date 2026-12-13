"""Confere, com o laboratório no ar, que cada painel do Grafana devolve dados.

Uso (depois de `docker compose up -d`): python verificar_painel.py
Sai com código 1 se a fonte de dados não responder ou se algum painel vier vazio.
"""

import json
import sys
import time
import urllib.error
import urllib.request

GRAFANA = "http://127.0.0.1:3000"
PAINEL = "suite-verde"


def pedir(caminho: str, corpo: dict | None = None) -> dict:
    dados = json.dumps(corpo).encode() if corpo is not None else None
    pedido = urllib.request.Request(
        GRAFANA + caminho, data=dados, headers={"Content-Type": "application/json"}
    )
    pedido.add_header("Authorization", "Basic YWRtaW46YWRtaW4=")  # admin:admin, só local
    with urllib.request.urlopen(pedido, timeout=10) as resposta:
        return json.load(resposta)


def esperar_grafana(segundos: int = 60) -> None:
    limite = time.monotonic() + segundos
    while True:
        try:
            if pedir("/api/health").get("database") == "ok":
                return
        except (urllib.error.URLError, ConnectionError):
            pass
        if time.monotonic() > limite:
            sys.exit("Grafana não respondeu em http://127.0.0.1:3000")
        time.sleep(2)


def linhas(resposta: dict) -> int:
    total = 0
    for resultado in resposta["results"].values():
        if resultado.get("error"):
            raise RuntimeError(resultado["error"])
        for quadro in resultado.get("frames", []):
            valores = quadro["data"]["values"]
            total += len(valores[0]) if valores else 0
    return total


def main() -> int:
    esperar_grafana()
    saude = pedir("/api/datasources/uid/qualidade/health")
    print(f"fonte de dados: {saude['status']} ({saude['message']})")
    painel = pedir(f"/api/dashboards/uid/{PAINEL}")["dashboard"]
    falhas = 0
    for p in painel["panels"]:
        if not p.get("targets"):
            continue
        consulta = {"from": "now-30d", "to": "now", "queries": p["targets"]}
        try:
            n = linhas(pedir("/api/ds/query", consulta))
        except (urllib.error.HTTPError, RuntimeError) as erro:
            print(f"ERRO  {p['title']}: {erro}")
            falhas += 1
            continue
        situacao = "ok  " if n else "VAZIO"
        falhas += 0 if n else 1
        print(f"{situacao}  {p['title']}: {n} linha(s)")
    return 1 if falhas or saude["status"] != "OK" else 0


if __name__ == "__main__":
    sys.exit(main())
