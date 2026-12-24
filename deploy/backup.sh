#!/usr/bin/env bash
set -euo pipefail
umask 077

set -a
source "$HOME/.config/habitd-backup/restic.env"
set +a

VOLUME=$(podman volume inspect habitd-data --format '{{.Mountpoint}}')
DB="$VOLUME/habitd.db"
STAGING="$HOME/.local/state/habitd-backup"
COPY="$STAGING/habitd.db"

mkdir -p "$STAGING"
rm -f "$COPY"
sqlite3 -readonly "$DB" ".backup '$COPY'"

integrity=$(sqlite3 "$COPY" 'PRAGMA integrity_check;')
meals=$(sqlite3 "$COPY" 'SELECT count(*) FROM meals;')
if [[ "$integrity" != "ok" || "$meals" -eq 0 ]]; then
  echo "Backup aborted: integrity=$integrity meals=$meals" >&2
  exit 1
fi

restic backup --tag habitd "$COPY"
restic forget --tag habitd --keep-daily 7 --keep-weekly 4 --keep-monthly 12 --prune
