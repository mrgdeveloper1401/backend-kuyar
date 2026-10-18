#!/bin/bash

set -eu

DB_NAME="${POSTGRES_DB}"
DB_USER="${POSTGRES_USER}"
DB_HOST="${POSTGRES_HOST:postgres}"
BACKUP_DIR="/backups/db"
DATE="$(date +%Y-%m-%d_%H-%M-%S)"
BACKUP_FILE="${BACKUP_DIR}/backup_${DATE}.dump"

mkdir -p "$BACKUP_DIR"

echo "[$(date)] Starting database backup..."

export PGPASSWORD="${POSTGRES_PASSWORD}"

pg_dump \
  -U "$DB_USER" \
  -h "$DB_HOST" \
  -d "$DB_NAME" \
  -Fc \
  -f "$BACKUP_FILE"

find "$BACKUP_DIR" \
  -type f \
  -name "*.dump" \
  -mtime +7 \
  -delete

echo "[$(date)] Backup completed: $BACKUP_FILE"
