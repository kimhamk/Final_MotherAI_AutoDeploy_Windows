
# Backup and Rollback

- Uses restic for encrypted snapshot backups.  
- Keep last 7 snapshots, prune older.  
- Restore via: restic restore <snapshot-id> --target /restore/path
