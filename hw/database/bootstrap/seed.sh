#!/usr/bin/env bash
set -e

for sql_file in \
  "/sql/init/task1ddl (1).sql" \
  "/sql/init/1task (1).sql" \
  "/sql/init/task2ddl (1).sql" \
  "/sql/init/2task (1).sql" \
  "/sql/init/task3ddl (1).sql" \
  "/sql/init/task3 (1).sql" \
  "/sql/init/tak4ddl (1).sql" \
  "/sql/init/task4 (1).sql" \
  "/sql/init/oil_station (1).sql"
do
  echo "running ${sql_file}"
  psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" -f "$sql_file"
done
