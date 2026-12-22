# Önümçilige ýerleşdirmek

Taslama Docker/Compose ýerleşdiriş gurallaryny öz içine almaýar. Bu görkezme
Linux serwerinde Gunicorn-y systemd hyzmaty, Nginx-i HTTPS ters proksi hökmünde
ulanyp gönüden-göni işletmek üçin niýetlenýär.

## Zerur zatlar

- Python 3.10 ýa-da täze wersiýa we Linux host.
- DNS arkaly serwere ugrukdyrylýan domen we HTTPS sertifikaty.
- Nginx ýa-da başga bir ygtybarly HTTPS ters proksi.
- `learning-app` ýaly aýratyn, kök däl hyzmat ulanyjysy.
- SQLite faýly we backup üçin persistent ýer; şol SQLite-a diňe bir Gunicorn
  worker ýazmaly.

## Gurnama

1. Taslama çeşmesini `/opt/learning-app` ýaly bukja ýerleşdiriň. Programma
   ulanyjysynyň çeşmeleri okap, `staticfiles/` bukjasyna ýazyp bilýändigini
   tassyklaň.
2. Wirtual gurşawy we baglylyklary dörediň:

   ```sh
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```

3. `.env.example` faýlyny `/etc/learning-app.env` diýip göçürip, hakyky domen,
   azyndan 50 belgili tötänleýin `DJANGO_SECRET_KEY`, maglumat bazasynyň we
   backup bukjalarynyň ýoluny giriziň. Faýly diňe root we hyzmat ulanyjysy
   okap bilýän rugsat bilen saklaň; Git-e goşmaň.
4. Hyzmat ulanyjysynyň `/var/lib/learning-app/` bukjasyna ýazyp bilýändigini
   tassyklaň. `.env.example`-den alnan `/etc/learning-app.env` daşky gurşaw
   faýlyny çeşmäni dolandyrýan prosesden başga hiç kim okap bilmez ýaly
   gorap, önümçilik barlaglaryny şol gurşawda ýerine ýetiriň:

   ```sh
   sudo -u learning-app bash -lc 'set -a; . /etc/learning-app.env; set +a; export DJANGO_SETTINGS_MODULE=config.settings_production; cd /opt/learning-app; .venv/bin/python manage.py check --deploy'
   ```

5. `deploy/learning-app.service.example` faýlyny `/etc/systemd/system/` içine
   `learning-app.service` ady bilen göçüriň. Bu hyzmat daşky gurşawy okaýar,
   migrasiýalary/`collectstatic`-i ýerine ýetirýär we Gunicorn-y açýar.
   `.env.example`-de görkezilen `DJANGO_DB_PATH`, `DJANGO_BACKUP_DIR` we
   `DJANGO_MEDIA_ROOT` bukjalary öňünden döredilip, hyzmat ulanyjysyna degişli
   edilmelidir. Soňra:

   ```sh
   sudo systemctl daemon-reload
   sudo systemctl enable --now learning-app
   sudo systemctl status learning-app
   ```

6. `deploy/nginx.conf.example` içinde domeni we TLS sertifikat ýollaryny
   çalşyň. Nginx `Host`, `X-Real-IP` we `X-Forwarded-Proto` başlyklaryny özi
   kesgitläp geçirmeli; Gunicorn diňe `127.0.0.1:8000` salgysynda diňlemeli.
7. `DJANGO_TRUST_PROXY_SSL_HEADER=1` diňe Nginx-e ygtybarly upstream-den
   gelýän trafigi kabul edip, `X-Forwarded-Proto`-ny özi täzeden belleýän
   bolsa ulanyň. `/health/` JSON jogabynyň `status: ok` görkezýändigini barlaň.
8. Admin döredip, `teacher` toparyny we degişli mugallymlary belläň:

   ```sh
   sudo -u learning-app bash -lc 'set -a; . /etc/learning-app.env; set +a; export DJANGO_SETTINGS_MODULE=config.settings_production; cd /opt/learning-app; .venv/bin/python manage.py createsuperuser'
   ```

9. HSTS-i diňe domen, HTTPS we degişli ähli subdomenler barlanandan soň açyň.
   `includeSubDomains` ýa-da `preload`-y infrastruktura doly laýyk gelmese
   açmaň.

## SQLite çägi

`gunicorn.conf.py` bir process/worker ulanýar. Bir SQLite faýlyna ýazýan köp
process, serwer ýa-da umumy network filesystem ulanmaň. Ulanyjy sany ýa-da
ýazgy ýükü artanda, SQLite bilen bir worker çägini göz öňünde tutuň; başga
maglumat bazasyna geçmek aýratyn üýtgeşme talap edýär.

Static faýllar önümçilik sazlamasynda WhiteNoise arkaly berilýär. Programma
häzirki wagtda ulanyjy media upload etmeýär. Nginx TLS terminasiýasyny,
HTTPS ugrukdyrmasyny we request ölçeg çägini dolandyrýar.

## Işletmek we täzeläp ýerleşdirmek

systemd hyzmatynyň ýagdaýy we loglary:

```sh
sudo systemctl status learning-app
sudo journalctl -u learning-app -n 100 --no-pager
```

Her täze wersiýadan öň ätiýaçlyk alyň, soňra hyzmaty duruzyp çeşmäni
täzeläň we baglylyklary täzeden guruň. Hyzmat täzeden açylanda systemd
migrasiýalary/statik faýllary taýýarlaýar. Täzelenmeden soň `/health/`,
giriş we test netijeleri akymlaryny barlaň. Backup/restore görkezmeleri
[BACKUP_AND_RESTORE.md](./BACKUP_AND_RESTORE.md)-da.

## Lokal ösüş

Windows, Linux ýa-da macOS-da `.venv` dörediň, `requirements-dev.txt` guruň,
`python manage.py migrate` we `python manage.py runserver` işlediň. Lokal
`runserver`-i internetde elýeterli etmäň.
