import os
import shutil
import subprocess
import sys
from datetime import datetime

import audit
from config import BACKUP_DIR, BASE_DIR, DB_CONFIG, DB_NAME, MYSQLDUMP_PATH


def main() -> int:
    if not os.path.exists(MYSQLDUMP_PATH):
        print(f"[!] mysqldump not found at {MYSQLDUMP_PATH}. Set MYSQLDUMP_PATH in .env")
        return 1
    BACKUP_DIR.mkdir(exist_ok=True)
    out_file = BACKUP_DIR / f"{DB_NAME}_{datetime.now():%Y%m%d_%H%M%S}.sql"
    cmd = [
        MYSQLDUMP_PATH, f"--host={DB_CONFIG['host']}", f"--port={DB_CONFIG['port']}",
        f"--user={DB_CONFIG['user']}", "--single-transaction", "--routines", "--triggers",
        "--set-gtid-purged=OFF", "--databases", DB_NAME,
    ]
    env = {**os.environ, "MYSQL_PWD": DB_CONFIG["password"]}
    try:
        with out_file.open("wb") as fh:
            subprocess.run(cmd, stdout=fh, stderr=subprocess.PIPE, env=env, check=True)
    except subprocess.CalledProcessError as exc:
        out_file.unlink(missing_ok=True)
        print(f"[!] mysqldump failed: {exc.stderr.decode(errors='replace').strip()}")
        return 1

    submission_copy = BASE_DIR / "database" / f"{DB_NAME}.sql"
    submission_copy.parent.mkdir(exist_ok=True)
    shutil.copyfile(out_file, submission_copy)
    audit.log_action(None, "system", "backup", f"mysqldump written to {out_file.name}")
    print(f"[+] Backup written to {out_file}")
    print(f"[+] Submission copy: {submission_copy}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
