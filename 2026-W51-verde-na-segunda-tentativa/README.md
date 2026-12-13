# Verde na segunda tentativa

Um painel do Grafana que separa a execução que passou de primeira da execução que só ficou verde porque algum teste foi repetido.

**Todos os dados desta pasta são sintéticos**, gerados por `src/gerar_dados.py` com semente fixa. Não vêm de nenhum sistema, empresa ou suíte real.

![Painel com os dados sintéticos](docs/painel.png)

## O problema

Muitas esteiras repetem automaticamente um teste que falhou. Se ele passa na nova tentativa, a execução fica verde. O painel mais comum mostra só a taxa de execuções verdes, e nessa conta um verde de primeira e um verde que precisou de nova tentativa valem a mesma coisa.

## O risco

O teste instável fica escondido atrás do verde. A repetição automática mascara falhas intermitentes, que podem ser problema do teste ou um defeito real que só aparece às vezes (concorrência, tempo, ordem de execução). Quem olha só a taxa de verdes não vê o sinal.

## O que o painel mostra

| Quadro | Pergunta |
|---|---|
| Execuções verdes | Quantas execuções terminaram verdes, contando as novas tentativas? |
| Verdes de primeira | Quantas passaram sem nenhuma nova tentativa? |
| Verdes que precisaram de nova tentativa | Entre as verdes, quantas dependeram de repetir algum teste? |
| Execuções por dia | Como as três situações se distribuem ao longo do tempo? |
| Testes que mais precisaram de nova tentativa | Quais testes puxam esse número? |
| Duração da suíte | Quanto tempo cada execução levou, incluindo as repetições? |

Com os dados sintéticos desta pasta, 86,7% das execuções terminam verdes, mas 28,8% dessas verdes só chegaram lá depois de repetir algum teste. Os números existem para o painel ter o que mostrar; mude a semente ou as chances em `gerar_dados.py` e eles mudam.

## Como rodar

Precisa de Docker com o Compose.

```bash
cd 2026-W51-verde-na-segunda-tentativa
docker compose up -d
```

Abra http://localhost:3000. O painel abre direto, sem login (acesso só de leitura). Para editar, entre com `admin` / `laboratorio`. As senhas do `docker-compose.yml` são de exemplo e o Grafana só escuta em `127.0.0.1`.

Para desligar e apagar tudo:

```bash
docker compose down -v
```

Versões usadas: Grafana OSS 13.0.2 e PostgreSQL 17.12.

## Como está montado

- `src/gerar_dados.py` gera `banco/resultados.csv`: 30 dias, 4 execuções por dia, 39 testes, uma linha por teste em cada execução, com o número de tentativas e se passou no fim.
- `banco/` cria a tabela e carrega o CSV quando o PostgreSQL sobe pela primeira vez. O Grafana entra com um usuário só de leitura.
- `grafana/provisioning/` registra a fonte de dados e o painel por arquivo. Nada é configurado à mão na interface.
- `grafana/dashboards/saude-da-suite.json` é o painel, com o período fixo nos 30 dias dos dados.

## Que evidência isso gera

Os testes rodam sem Docker:

```bash
pip install pytest
python -m pytest
```

- O CSV do repositório é exatamente o que o gerador produz (nada foi editado à mão).
- O SQL de cada quadro roda sobre o mesmo CSV num SQLite em memória, e o resultado bate com a conta feita direto em Python. Assim o teste confere o que o painel mostra, não só se o arquivo existe.
- O teste `test_painel_separa_o_verde_que_precisou_de_nova_tentativa` exige o quadro que separa os dois tipos de verde. O histórico de commits mostra o painel inicial, só com a taxa de verdes, falhando nesse teste antes da correção.

## O que isso não prova

- Os dados são sintéticos. O painel não diz nada sobre a taxa de testes instáveis de nenhuma suíte real.
- Os testes rodam o SQL no SQLite, não no PostgreSQL. A conferência no PostgreSQL e no Grafana foi feita subindo o `docker compose` e consultando a API do Grafana, fora do CI.
- O painel mostra que um teste precisou de nova tentativa, não o motivo. Separar defeito real de teste mal escrito continua sendo investigação.
- Para usar com uma suíte real, é preciso exportar o número de tentativas por teste. Muitas ferramentas de repetição automática não guardam essa informação por padrão.

## Fontes

- Grafana, provisionamento de fontes de dados e painéis por arquivo: https://grafana.com/docs/grafana/latest/administration/provisioning/
- Grafana, fonte de dados PostgreSQL: https://grafana.com/docs/grafana/latest/datasources/postgres/configure/
- Google Testing Blog, Flaky Tests at Google and How We Mitigate Them: https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html
- Martin Fowler, Eradicating Non-Determinism in Tests: https://martinfowler.com/articles/nonDeterminism.html
