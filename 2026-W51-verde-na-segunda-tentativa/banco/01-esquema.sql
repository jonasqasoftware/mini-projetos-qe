-- Histórico sintético de execuções da suíte (gerado por src/gerar_dados.py).
-- Uma linha por teste em cada execução.
CREATE TABLE resultados (
    execucao_id integer     NOT NULL,
    inicio      timestamptz NOT NULL,
    dia         timestamptz NOT NULL,
    teste       text        NOT NULL,
    tentativas  integer     NOT NULL CHECK (tentativas >= 1),
    passou      boolean     NOT NULL,
    duracao_ms  integer     NOT NULL CHECK (duracao_ms > 0),
    PRIMARY KEY (execucao_id, teste)
);

-- Usuário só de leitura para o Grafana.
CREATE ROLE grafana_leitura LOGIN PASSWORD 'grafana_leitura';
GRANT SELECT ON resultados TO grafana_leitura;
