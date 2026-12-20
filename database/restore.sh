
#!/bin/bash
set -e

pg_restore \
  --username "$POSTGRES_USER" \
  --dbname "$POSTGRES_DB" \
  --no-owner \
  --no-acl \
  /docker-entrypoint-initdb.d/nfl_stats.dump
