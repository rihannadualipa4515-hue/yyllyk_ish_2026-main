import argparse
import os
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(
        description="Restore a verified SQLite backup after stopping the application."
    )
    parser.add_argument("--backup", required=True, type=Path)
    parser.add_argument(
        "--database",
        type=Path,
        default=Path(os.environ.get("DJANGO_DB_PATH", "db.sqlite3")),
    )
    parser.add_argument(
        "--confirm-overwrite",
        action="store_true",
        help="Required because restore replaces the selected database file.",
    )
    args = parser.parse_args()

    backup_path = args.backup.resolve()
    database_path = args.database.resolve()
    if not args.confirm_overwrite:
        parser.error("Pass --confirm-overwrite after stopping the application.")
    if not backup_path.is_file():
        parser.error("The selected backup file does not exist.")
    if backup_path == database_path:
        parser.error("The backup and destination database must be different files.")
    database_path.parent.mkdir(parents=True, exist_ok=True)

    with closing(sqlite3.connect(backup_path)) as source:
        integrity = source.execute("PRAGMA integrity_check").fetchone()
        if not integrity or integrity[0] != "ok":
            parser.error("The selected backup failed its SQLite integrity check.")

        temporary_path = None
        try:
            with tempfile.NamedTemporaryFile(
                prefix=f".{database_path.name}.restore-",
                suffix=".sqlite3",
                dir=database_path.parent,
                delete=False,
            ) as temporary:
                temporary_path = Path(temporary.name)
            with closing(sqlite3.connect(temporary_path)) as target:
                source.backup(target)
                restored_integrity = target.execute(
                    "PRAGMA integrity_check"
                ).fetchone()
                if not restored_integrity or restored_integrity[0] != "ok":
                    raise sqlite3.DatabaseError(
                        "Restored database failed its integrity check."
                    )
            os.replace(temporary_path, database_path)
        finally:
            if temporary_path and temporary_path.exists():
                temporary_path.unlink()

    print(f"Verified backup restored to {database_path}")


if __name__ == "__main__":
    main()
