#!/bin/sh
set -eu
: "${PGHOST:?}" "${PGPORT:?}" "${PGDATABASE:?}" "${PGUSER:?}" "${PGPASSWORD:?}"
: "${INIT_APP_USER:?}" "${INIT_APP_PASSWORD:?}"
export PGCONNECT_TIMEOUT=5
exec psql --no-password --set=ON_ERROR_STOP=1 --single-transaction \
    --file=/init/001_schema.sql
