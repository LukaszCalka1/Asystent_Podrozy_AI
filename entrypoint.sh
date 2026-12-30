#!/bin/sh
set -e
DB_FILE="${DB_FILE:-/app/db/app.db}"
if [ ! -f "$DB_FILE" ]; then
  echo "Brak pliku bazy ($DB_FILE) — uruchamiam seed..."
  python -m app.seed
fi
exec "$@"
