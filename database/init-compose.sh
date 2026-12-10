#!/usr/bin/env bash
set -euo pipefail

psql --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" --no-psqlrc <<'SQL'
\set ON_ERROR_STOP on
\getenv app_password BIZAVALIQ_DB_PASSWORD
CREATE ROLE bizavaliq_app LOGIN PASSWORD :'app_password';
SQL
