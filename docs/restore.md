# Restore the database

## When to use this

Use this guide when the database is corrupted, deleted, or lost, and you need to restore it. The backup runs every day at 4:00 AM, so you can lose up to one day of data.

## What you need

1. A Linux server with Podman, restic, and sqlite3 installed.
2. The habitd container image, built from this repo.
3. The restic repository address and the B2 key. On the server, they are stored in `~/.config/habitd-backup/restic.env`.
4. The restic repository password. On the server, it is stored in `~/.config/habitd-backup/password`.

If the server is lost, get the credentials from the password manager.

## Restore the snapshot

1. Load the credentials and list the snapshots.
2. Choose the latest one. If the database is corrupted, choose one from before the damage.
3. Restore it to a separate folder, never over the live database.

```bash
set -a; source ~/.config/habitd-backup/restic.env; set +a
restic snapshots --tag habitd

ID=<snapshot-id>
RESTORE="$HOME/habitd-restore"
mkdir -m 700 "$RESTORE"
restic restore "$ID" --target "$RESTORE"

COPY=$(find "$RESTORE" -name habitd.db)
sqlite3 -readonly "$COPY" "PRAGMA integrity_check; SELECT count(*), max(created_at) FROM meals;"
```

## Put the database in place

1. Stop the app before copying the database.
2. Keep the old database under another name.
3. Copy the restored database into the volume, and fix its owner and permissions.
4. Start the app again.

Without `chmod 644`, the next backup fails because the script cannot read the database.

```bash
systemctl --user stop habitd

VOL=$(podman volume inspect habitd-data --format '{{.Mountpoint}}')
podman unshare mv "$VOL/habitd.db" "$VOL/habitd.db.old"   # skip if it was deleted
podman unshare rm -f "$VOL/habitd.db-journal"

podman unshare cp "$COPY" "$VOL/habitd.db"
podman unshare chown -R 1001:0 "$VOL"
podman unshare chmod 644 "$VOL/habitd.db"

systemctl --user start habitd
```

## Verify

1. Check that the app responds.
2. Compare the number of meals with the restored copy. They must match.
3. Run the backup once and check that a new snapshot appears.
4. If everything is OK, delete the temporary folder.

```bash
curl -s http://127.0.0.1:8080/healthz

LIVE="$VOL/habitd.db"
sqlite3 -readonly "$LIVE" "SELECT count(*) FROM meals;"
sqlite3 -readonly "$COPY" "SELECT count(*) FROM meals;"

systemctl --user start habitd-backup.service
restic snapshots --tag habitd

rm -r "$RESTORE"
```

## Last test

- I tested this procedure on December 27, 2026, and it took 9 minutes.
- I restored an automatic snapshot on the same server, and its contents matched the live database.
- The app opened the restored copy and saved one meal.
- I have not tested a recovery on a new server or replacing the live database yet.
