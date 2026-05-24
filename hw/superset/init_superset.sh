#!/usr/bin/env bash
set -e

superset db upgrade
superset fab create-admin \
  --username admin \
  --firstname Admin \
  --lastname Admin \
  --email admin@example.com \
  --password admin || true
superset init

superset import-datasources -p /app/bootstrap/postgres_datasource.yaml || true

exec superset run -h 0.0.0.0 -p 8088 --with-threads --reload --debugger
