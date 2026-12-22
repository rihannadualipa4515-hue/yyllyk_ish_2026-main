# Git, GitHub we Docker okuwy

Django bilen taýýarlanan türkmençe okuw platformasy. Git, GitHub, Docker we
Django/Git diplom kurslarynda jemi 98 sapak, brauzerde işleýän terminal
simulýatory, wagt çäkli testler, talyp netijeleri we mugallym paneli bar.

> Okuw sahypasyndaky terminal diňe simulýatordyr; hakyky ulgam buýruklaryny
> işletmeýär. Web programmasy Python/Django arkaly gönüden-göni işletmek üçin
> niýetlenen; Docker diňe okuw mazmunynyň bir bölegidir.

## Mümkinçilikler we taslama gurluşy

- 4 kurs, 98 sapak; mazmun `courses/lesson_data.json` içinde.
- Git, GitHub we Docker testleri; soraglar `courses/quiz_data.json` içinde.
- Jogaplar serwerde barlanýar; test synaglary we taryhy SQLite-da saklanýar.
- Talyp diňe öz netijelerini görýär; mugallym paneli `teacher` topary bilen
  çäklendirilýär.
- Admin her talyp/bölüm üçin gaýtadan tabşyrmaga bir gezeklik rugsat berip
  bilýär.
- JavaScript/CSS `courses/static/courses/`, sahypalar
  `courses/templates/courses/`, Django sazlamalary `config/` içinde.

## Lokal gurnama (Windows)

Python 3.10+ ulanyň. Taslama kökünde PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python manage.py migrate
python manage.py runserver
```

Soňra `http://127.0.0.1:8000/` salgysyny açyň. Linux/macOS-da
`python -m venv .venv`, `source .venv/bin/activate` we `python -m pip install -r requirements-dev.txt`
buýrugyny ulanyň. Soň şol bir `manage.py`
buýruklaryny ulanyň. Ösüş sazlamalary `config.settings`-den ulanylýar; açar
daşky gurşawdan berilmese diňe lokal ösüş üçin wagtlaýyn tötänleýin açar
döredilýär.

## Önümçilige ýerleşdirmek

Taslama Docker/Compose arkaly ýerleşdiriş konfigurasiýasyny öz içine almaýar.
Linux serwerinde Gunicorn, systemd we Nginx bilen göni işletmek boýunça
görkezmeler [DEPLOYMENT.md](./DEPLOYMENT.md)-da. `.env.example`-i serweriň
daşky gurşaw faýly üçin nusga hökmünde ulanyň; hakyky açary Git-e goşmaň.

## Daşky gurşaw üýtgeýjileri

| Üýtgeýji | Maksady |
|---|---|
| `DJANGO_SECRET_KEY` | Önümçilikde azyndan 50 belgili, gizlin Django açary |
| `DJANGO_DEBUG` | Lokalda debug; önümçilik sazlamasynda elmydama `False` |
| `DJANGO_ALLOWED_HOSTS` | Rugsat berlen host atlary, otur bilen bölünýär |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | HTTPS görnüşindäki ygtybarly origin-ler |
| `DJANGO_DB_PATH` | SQLite maglumat bazasynyň faýly |
| `DJANGO_MEDIA_ROOT` | Upload ulanylmasa-da taýýarlanan media ýoly |
| `DJANGO_SECURE_SSL_REDIRECT` | HTTPS ugrukdyrmasy; önümçilikde açyk bolmaly |
| `DJANGO_TRUST_PROXY_SSL_HEADER` | Diňe ygtybarly ters proksi bar bolsa `1` |
| `DJANGO_HSTS_SECONDS` | HSTS; domen/HTTPS barlanandan soň sazlaň |
| `DJANGO_HSTS_INCLUDE_SUBDOMAINS` | Diňe ähli subdomenler HTTPS bolsa açyň |
| `DJANGO_HSTS_PRELOAD` | Diňe preload talaplaryna laýyk gelýän bolsa açyň |
| `DJANGO_SQLITE_TIMEOUT` | SQLite ýazgy garaşma wagty, sekuntda |
| `DJANGO_LOGIN_RATE_LIMIT` | IP boýunça login çägi, meselem `10/m` |
| `DJANGO_REGISTRATION_RATE_LIMIT` | IP boýunça hasaba alyş çägi, meselem `5/h` |
| `DJANGO_QUIZ_START_RATE_LIMIT` | Talyp boýunça test başlatma çägi |
| `DJANGO_QUIZ_SUBMIT_RATE_LIMIT` | Talyp boýunça test tabşyrma çägi |
| `DJANGO_LOG_LEVEL` | Konsola JSON görnüşinde ýazylýan log derejesi |
| `DJANGO_BACKUP_DIR` | SQLite ätiýaçlyk bukjasy |
| `DJANGO_BACKUP_RETENTION_DAYS` | Awtomatik arassalanýan köne ätiýaçlyklaryň saklanyş möhleti |
Rate-limit belgisi `10/m`, `5/h`, `2/s` ýa-da `100/d` görnüşinde berilýär.

## Maglumat bazasy, admin we netijeler

Migrasiýalar bar bolan ýazgylary pozmaýar. SQLite-nyň bitewüligini barlaň:

```sh
python manage.py migrate
python manage.py check
python manage.py createsuperuser
```

Mugallym ulanyjyny `/admin/` sahypasynda `teacher` toparyna goşuň. Täze
222201–222216 hasaplaryny döretmek üçin
`python manage.py seed_student_accounts` ulanyň. Bu buýruk bar bolan parollary
üýtgetmeýär; täze hasaplar üçin admin parol belleýänçä ulanyjy ulgama girip
bilmeýär. Admin her hasap üçin aýratyn we güýçli parol bellemeli.

Sapak JSON maglumatlaryny gaýtadan sinhronlamak:

```sh
python manage.py sync_lesson_data
```

Buýruk JSON maglumatlaryny ilki barlaýar we diňe şol maglumatdaky
kurslary/sapaklary täzeleýär; JSON-da ýok bolan baza ýazgylaryny pozmaýar.
SQLite faýlynyň ýerleşýän ýeri, ätiýaçlyk we dikeltmek boýunça görkezmeler
[BACKUP_AND_RESTORE.md](./BACKUP_AND_RESTORE.md)-da.

## Testler we barlaglar

```sh
python manage.py check
python manage.py test
coverage run --source=courses,config manage.py test
coverage report -m
```

Önümçilik konfigurasiýasyny hakyky HTTPS domeni/proksi sazlamalary bilen
barlaň:

```sh
python manage.py check --deploy --settings=config.settings_production
```

GitHub Actions testleri, migration barlagyny we coverage hasabatyny ýerine
ýetirýär.

## Önümçilige ýerleşdirmek we howpsuzlyk

Gysga ädimler: daşky gurşaw faýly dörediň, `DJANGO_ALLOWED_HOSTS` we
`DJANGO_CSRF_TRUSTED_ORIGINS` sazlaň, sertifikatly Nginx/ters proksi bilen
HTTPS-i işe goýberiň, `DJANGO_TRUST_PROXY_SSL_HEADER=1` goýuň, soňra systemd
hyzmatyny açyň. HSTS-i diňe HTTPS we ähli degişli subdomenler barlanandan soň
işjeňleşdiriň. Nginx başlangyç konfigurasiýasy
`deploy/nginx.conf.example` içinde.

Giňişleýin görkezmeler:

- [DEPLOYMENT.md](./DEPLOYMENT.md) — Linux, Gunicorn, systemd we HTTPS önümçilik ýerleşdirmesi.
- [SECURITY.md](./SECURITY.md) — açarlar, ygtyýarlyklar, throttling we howpsuzlyk çäkleri.
- [BACKUP_AND_RESTORE.md](./BACKUP_AND_RESTORE.md) — SQLite backup/restore.
- [PROJECT_AUDIT.md](./PROJECT_AUDIT.md) — tapylan meseleler we olaryň ýagdaýy.
- [PRODUCTION_CHECKLIST.md](./PRODUCTION_CHECKLIST.md) — önümçilikden öňki barlag sanawy.

Hakyky ulanyjy/parol maglumatlary ýa-da SQLite bazasy ZIP paýlamasyna goşulmaýar.
Bu taslamada ulanyjy tarapyndan ýüklenýän media faýllary ýok; media bukjasy
diňe geljekde goşuljak funksiýalar üçin taýýarlanyldy.
