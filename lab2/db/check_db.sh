#!/bin/sh
set -eu
export PGPASSWORD="${POSTGRES_PASSWORD:?}"
export PGCONNECT_TIMEOUT=2
export PGOPTIONS='-c statement_timeout=2000'
exec psql --no-password --set=ON_ERROR_STOP=1 \
    --host=127.0.0.1 --port=5432 \
    --username="${POSTGRES_USER:?}" --dbname="${POSTGRES_DB:?}" \
    --tuples-only --no-align --command='SELECT 1'
