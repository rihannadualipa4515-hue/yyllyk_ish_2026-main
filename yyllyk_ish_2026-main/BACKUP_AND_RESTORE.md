# SQLite ätiýaçlyk we dikeltme

## Ätiýaçlyk döretmek

Buýruk `sqlite3`-iň backup API-sini ulanýar we işleýän SQLite maglumat
bazasyndan bitewi snapshot alýar. Snapshot `DJANGO_BACKUP_DIR` ýoluna ýazylýar,
köne backup-lar retention möhletine görä arassalanýar we `integrity_check`
bilen barlanýar.

Önümçilik systemd hyzmatynyň daşky gurşawyny ulanyp işlediň:

```sh
sudo -u learning-app bash -lc 'set -a; . /etc/learning-app.env; set +a; export DJANGO_SETTINGS_MODULE=config.settings_production; cd /opt/learning-app; .venv/bin/python manage.py backup_database'
```

`.env.example` boýunça backup bukjasy `/var/lib/learning-app/backups`.
Backup-da ulanyjy maglumatlary bolup biler: bukja rugsatlaryny çäklendiriň we
şifrlenen, serwerden aýratyn ýere hem göçürme alyň. Serweriň şol bir diskinde
saklanýan ýeke-täk göçürme ýeterlik däl.

## Backup barlagy

```sh
python3 -c "import sqlite3,sys; c=sqlite3.connect(sys.argv[1]); print(c.execute('PRAGMA integrity_check').fetchone()[0]); c.close()" /var/lib/learning-app/backups/db-backup-....sqlite3
```

Netije `ok` bolmaly. Aýratyn dikeldiş synagyny staging gurşawynda wagtal-wagtal
geçiriň.

## Dikeltmek

**Ilki web hyzmatyny duruzyň.** Dikeltme skripti snapshot-y barlaýar,
wagtlaýyn faýla ýazýar, soňra maglumat bazasyny atomiki çalyşýar. Backup
ýoly we `--confirm-overwrite` tassyklamasy hökmany.

Linux önümçilik serwerinde:

```sh
sudo systemctl stop learning-app
sudo -u learning-app /opt/learning-app/.venv/bin/python /opt/learning-app/scripts/restore_sqlite_backup.py --backup /var/lib/learning-app/backups/db-backup-YYYYMMDDTHHMMSS.ffffffZ.sqlite3 --database /var/lib/learning-app/db.sqlite3 --confirm-overwrite
sudo systemctl start learning-app
sudo systemctl status learning-app
```

Ýerli Windows Python gurşawynda:

```powershell
py scripts\restore_sqlite_backup.py --backup C:\safe-backup\db-backup-file.sqlite3 --database .\db.sqlite3 --confirm-overwrite
py manage.py check
py manage.py migrate
```

Restore-dan öň häzirki bazany başga at bilen gorap alyň. Backup bilen target
bir faýl bolmaly däl. Windows-da açyk SQLite faýlyny `os.replace` bilen
çalşyp bolmaýandygy sebäpli Django prosesi duruzylmaly. Dikeldenden soň
`PRAGMA integrity_check`, migrasiýa, giriş, quiz tabşyrma we netijeleri barlaň.

## Näsaz ýerleşdirişden soň

1. Hyzmaty duruzyň we web trafigini aýryň.
2. Backup wagtyny we `integrity_check` netijesini tassyklaň.
3. Ýokardaky restore buýrugyny doly faýl ýoly bilen işlediň.
4. `migrate` we `check` ýerine ýetiriň; `/health/` hem-de esasy ulanyjy
   akymlaryny barlaň.
5. Loglary gözden geçirip, öňki release-e dolanyň; maglumat ýitirilen bolsa
   recovery wagtyny dokumentleşdiriň.

Programma başlangyçda maglumat bazasyny awtomatik pozmaýar ýa-da backup-dan
restore etmeýär.
