\copy resultados FROM '/docker-entrypoint-initdb.d/resultados.csv' WITH (FORMAT csv, HEADER true)
