# Taslamanyň önümçilige taýýarlyk auditi

Soňky barlag: 2026-12-22.

## Gysgaça netije

Taslama Django-nyň önümçilikde ulanylyşyna taýýarlamak üçin sazlandy: aýratyn
önümçilik konfigurasiýasy, HTTPS howpsuzlyk sazlamalary, Gunicorn/WhiteNoise
arkaly göni işletmek görkezmeleri, persistent SQLite maglumat bazasy, rate
limit, barlanan backup we dikeltme gurallary goşuldy. Ulanyjynyň haýyşy boýunça
Docker/Compose ýerleşdiriş gurallary we CI build ädimi aýryldy; Docker okuw
mazmuny üýtgedilmedi. Hakyky serwerde açmazdan öň domen/TLS, admin parollary we
dikeltme synagy serwer gurşawynda ýerine ýetirilmelidir.

## Barlanan ugurlar we edilen işler

| Ugur | Netije |
|---|---|
| Django sazlamalary | `config.settings_production` DEBUG-i öçürýär, 50 belgiden gysga SECRET_KEY-i ýa-da wildcard/boş ALLOWED_HOSTS-i kabul etmeýär; session/CSRF cookies Secure edýär. |
| HTTPS we ters proksi | HTTPS redirect we HSTS sazlamalary daşky gurşaw bilen dolandyrylýar. `X-Forwarded-Proto` diňe aýratyn açar açylanda ynanylýar. HSTS-i domen, HTTPS we degişli subdomenler tassyklanýança öçük saklaň. |
| Giriş we ygtyýar | Django parol validatorlary, CSRF, POST logout, talyp üçin öz synag netijeleri, `teacher` topary üçin mugallym sahypalary bar. |
| Testler | Dogry jogaplar start jogabyna çykarylmaýar; server snapshot esasynda bal hasaplaýar. Tamamlanan synag üýtgedilmeýär. Retake rugsady bir gezeklik; quiz lifecycle transaction bilen goralan. |
| Rate limit | Giriş, hasaba alyş, test start/submit SQLite-da çäklendirilýär. Rate-limit açarlary HMAC-SHA256 bilen hash edilýär. Bu çözgüt bir host/SQLite işçi arhitekturasy üçin niýetlenen. |
| Maglumat we migrasiýa | Test synaglary SQLite modellerinde saklanýar. JSON sync maglumatlary tassyklap, JSON-da ýok bolan DB kurslaryny pozmaýar. Täze seed edilen hasaplaryň ulanyjy paroly ýok; bar bolan parollar üýtgedilmeýär. |
| Backup/restore | SQLite backup API bilen bitewi snapshot, `integrity_check`, retention arassalamasy, dikeltmede wagtlaýyn faýl we atomiki çalyşma bar. Restore üçin hyzmaty öňünden duruzmaly. |
| Ýerleşdiriş | Gunicorn/systemd/Nginx arkaly göni işletmek resminamalaşdyryldy; Gunicorn diňe `127.0.0.1:8000`-de diňleýär. SQLite sebäpli bir worker ulanmaly. Docker/Compose deployment faýllary taslamada ýok. |
| Dokumentasiýa/CI | README, deployment, security, backup/restore, önümçilik checklist-i we GitHub Actions workflow goşuldy/täzelendi. |

## Barlag netijeleri

Barlaglar Windows ösüş gurşawynda Python 3.15 we Django 5.2.20 bilen geçirildi:

- `manage.py check` — üstünlikli.
- `makemigrations --check --dry-run` — `No changes detected`.
- `manage.py check --deploy --settings=config.settings_production` — nusga
  host, wagtlaýyn gizlin açar we HSTS sazlamalary bilen üstünlikli.
- `manage.py test` — 34 test üstünlikli.
- Coverage — 82%; CI-de iň pes 80% görkeziji talap edilýär.
- Docker Compose ýerleşdiriş konfigurasiýasy aýryldy; CI indi Docker gurmagyny
  talap etmeýär. Docker okuw mazmuny şol öňki görnüşinde saklandy.

## Önümçilige çykmazdan öň hökmany işler

1. Hakyky domen, DNS, TLS sertifikaty, Nginx ters proksi we firewall düzgünlerini
   serwerde sazlap barlaň; `.env.example`-i göni önümçilik `.env` hökmünde
   ulanmaň.
2. Gizlin `DJANGO_SECRET_KEY` döredip, `.env`/secret manager-de saklaň.
   `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS` we proxy SSL header-i
   hakyky topologiýa bilen deňeşdiriň.
3. Admin we öňden bar bolan hasaplar üçin özboluşly, güýçli parol goýuň.
   Öň ulanylan umumy parollar bar bolsa, täsirlenen hasaplaryň parolyny
   täzeläň. MFA bu taslamada durmuşa geçirilmedi.
4. Domeniň we ähli subdomenleriň HTTPS-i doly tassyklanýança HSTS
   `includeSubDomains` ýa-da `preload` açmaň.
5. systemd, Nginx we Gunicorn sazlamalaryny önümçilik Linux hostunda barlaň.
   SQLite maglumat bazasyny bir worker bilen ulanyň; ulanyjy trafigi
   başlamazdan öň backup alyň.
6. Staging gurşawynda backup-dan restore, login, quiz submit we talyp netijesi
   akymlaryny synap görüň. Backup-y serwerden başga ýere hem şifrlenen ýagdaýda
   göçüriň.

## Üýtgedilen esasy komponentler

`config/settings.py`, `config/settings_production.py`, `courses/` içindäki
rate-limit/model/view/command/test faýllary, `gunicorn.conf.py`, `scripts/`,
`deploy/`, GitHub Actions workflow we deployment/security/backup resminamalary.
Dockerfile, Compose, Docker ignore we entrypoint faýllary aýryldy.

Maglumat bazasy täzeden döredilmedi. Gatylaşdyrmadan öň bar bolan SQLite
maglumat bazasynyň barlanan göçürmesi ulanyldy; migrasiýa üýtgeşmeleri
maglumatlary pozmak üçin niýetlenmedi.
