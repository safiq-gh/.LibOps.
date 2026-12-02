#!/bin/sh
set -e

SONAR_USER="${SONAR_JDBC_USERNAME:-sonarqube}"
SONAR_PASS="${SONAR_JDBC_PASSWORD:-sonar123}"

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    DO \$\$
    BEGIN
        IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = '${SONAR_USER}') THEN
            CREATE ROLE "${SONAR_USER}" WITH LOGIN PASSWORD '${SONAR_PASS}';
        END IF;
    END
    \$\$;
    SELECT 'CREATE DATABASE sonarqube OWNER "${SONAR_USER}"'
    WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'sonarqube')\gexec
EOSQL
