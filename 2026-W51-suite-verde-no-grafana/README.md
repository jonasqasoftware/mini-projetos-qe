# A suíte ficou verde de primeira?

Um painel no Grafana que separa a execução que passou de primeira daquela que só ficou verde porque a CI repetiu um teste.

Os dados são sintéticos, gerados por `src/dados_sinteticos.py` com semente fixa. Nenhum número daqui vem de um sistema real.

![Painel no Grafana com os dados sintéticos](painel.png)

## O problema

Muitas CIs repetem automaticamente um teste que falhou. Se ele passa na segunda tentativa, a execução aparece verde. O selo verde é o mesmo para a suíte que passou limpa e para a suíte que escondeu uma falha intermitente.

## O risco

A taxa de execuções verdes continua alta enquanto um teste fica cada vez mais instável. O sinal se perde até o dia em que a repetição também falha, ou até a falha intermitente ser um defeito real de concorrência, ordem ou tempo que chega à produção.

## O que o painel mostra

- Execuções verdes na CI e verdes de primeira, lado a lado, no total e por dia.
- Quantas execuções só ficaram verdes depois de repetir.
- Quanto tempo a CI gastou repetindo testes.
- Os testes que mais precisaram de repetição e os que falharam em todas as tentativas.
- A evolução diária do teste mais instável do período.

No histórico sintético, um teste piora aos poucos ao longo de 30 dias, dois oscilam sempre no mesmo nível e uma regressão real dura dois dias.

## O teste que protege a classificação

`src/classificacao.py` decide como cada teste e cada execução são contados:

| Tentativas do teste | Classificação |
|---|---|
| passou na primeira | passou |
| falhou e depois passou | instável |
| falhou em todas | falhou |

Uma execução com algum teste que falhou é vermelha. Sem falha, mas com algum teste instável, é verde com repetição. As demais são verdes de primeira.

O histórico de commits conta a história em passos pequenos:

1. a classificação entra olhando só o resultado final, como a CI mostra;
2. o teste `test_teste_que_so_passou_ao_repetir_e_instavel` entra e falha;
3. a correção separa verde de primeira, verde com repetição e vermelha;
4. os dados sintéticos e o painel passam a usar essa classificação.

## Como rodar

Precisa de Docker com o Compose.

```bash
cd 2026-W51-suite-verde-no-grafana
docker compose up -d --wait
python verificar_painel.py
```

Abra http://localhost:3000. O painel já é a página inicial e abre sem login, só para leitura. Para editar, entre com `admin` / `admin` (senha padrão do Grafana, só para uso local).

Para desligar e apagar o banco: `docker compose down -v`.

Os testes de classificação, dos dados e do arquivo do painel rodam sem Docker:

```bash
pip install pytest
python -m pytest
```

Se mudar o gerador, gere o arquivo de carga de novo: `python src/dados_sinteticos.py > banco/02-dados.sql`.

## O que tem aqui

- `compose.yaml`: PostgreSQL com o histórico e Grafana 12 com fonte de dados e painel provisionados por arquivo.
- `banco/`: esquema e carga. As datas são relativas ao momento em que o banco é criado, então o painel sempre mostra os últimos 30 dias.
- `grafana/`: fonte de dados (usuário que só lê) e o painel em JSON.
- `verificar_painel.py`: com o laboratório no ar, roda a consulta de cada painel pela API do Grafana e falha se algum vier vazio. A CI faz isso a cada mudança nesta pasta.

## Que evidência isso gera

- Uma execução que só ficou verde por repetição não é contada como verde de primeira.
- O arquivo de carga é exatamente o que o gerador produz.
- Cada consulta do painel usa a fonte provisionada, lê só tabelas que existem e respeita o período escolhido.
- Com o laboratório no ar, todos os painéis devolvem dados.

## O que isso não prova

- Os números do painel descrevem só o histórico sintético. Não dizem qual taxa de repetição é aceitável no seu projeto.
- Passar ao repetir é um sinal de instabilidade, não um diagnóstico. A causa pode estar no teste, no ambiente ou no código.
- O painel não lê relatórios de uma CI real. Para isso, falta um coletor que leia, por exemplo, os relatórios JUnit de cada execução e grave nas mesmas tabelas.
- As senhas fixas do `compose.yaml` servem só para estudo local.

## Fontes

- Google Testing Blog, Flaky Tests at Google and How We Mitigate Them: https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html
- Grafana, provisionamento de fontes de dados e painéis: https://grafana.com/docs/grafana/latest/administration/provisioning/
- Grafana, fonte de dados PostgreSQL: https://grafana.com/docs/grafana/latest/datasources/postgres/
