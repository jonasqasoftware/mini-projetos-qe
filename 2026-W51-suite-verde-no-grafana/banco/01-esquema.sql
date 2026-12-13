CREATE TABLE execucoes (
    id         integer PRIMARY KEY,
    inicio     timestamptz NOT NULL,
    versao     text NOT NULL,
    situacao   text NOT NULL
               CHECK (situacao IN ('verde_de_primeira', 'verde_com_repeticao', 'vermelha')),
    duracao_s  numeric NOT NULL
);

CREATE TABLE resultados (
    execucao_id           integer NOT NULL REFERENCES execucoes (id),
    teste                 text NOT NULL,
    tentativas            integer NOT NULL CHECK (tentativas >= 1),
    classificacao         text NOT NULL CHECK (classificacao IN ('passou', 'instavel', 'falhou')),
    duracao_s             numeric NOT NULL,
    duracao_repeticoes_s  numeric NOT NULL,
    PRIMARY KEY (execucao_id, teste)
);

-- O Grafana entra com um usuário que só lê.
CREATE ROLE painel LOGIN PASSWORD 'painel';
GRANT SELECT ON execucoes, resultados TO painel;
