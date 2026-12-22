# Ädimme-ädim okuw programmasy — taslama resminamasy

## 1. Maksady we ulanylyş çägi

Bu taslama türkmen dilinde Git, GitHub, Docker we Django boýunça öwrediji
web-programmadyr. Ulanyjylar kursy saýlap, sapaklary yzygiderli okap, mysal
buýruklaryny öwrenip we tabşyryklary brauzerdäki simulýatorda synap bilerler.
Maksat buýruk setiriniň esasy düşünjelerini howpsuz, ädimme-ädim okuw görnüşinde
öwretmekdir.

Programma iki bölekden durýar:

1. **Django web-serweri** kurs mazmunyny HTML sahypalaryna öwürýär we URL
   salgylaryny hyzmat edýär.
2. **Brauzer tarapyndaky okuw interfeýsi** sapak nawigasiýasyny, simulýator
   terminalyny, buýruk mysallaryny we okuw progressini dolandyrýar.

> **Möhüm:** brauzerdäki terminal hakyky ulgam terminaly däldir. `git`, `gh` we
> `docker` buýruklarynyň netijeleri JavaScript simulýatory tarapyndan döredilýär;
> buýruklar kompýuterde, GitHub-da ýa-da Docker daemon-da işledilmeýär. Taslama
> Docker/Compose ýerleşdiriş gurallaryny öz içine almaýar; web programmasy
> Python/Django gurşawynda gönüden-göni işletmek üçin niýetlenýär.

## 2. Kurslaryň mazmuny

Sapaklar `courses/lesson_data.json` faýlynda saklanýar. Häzirki wagtda dört kurs
we jemi 98 sapak bar:

| Kurs ID-si | Kurs | Sapak sany | Mazmuny |
|---|---|---:|---|
| `git` | Git | 24 | Ýerli repozitoriýa, faýllar, commit, taryh we şahalar |
| `github` | GitHub | 37 | Git buýruklary, remote, GitHub bilen iş akymy |
| `docker` | Docker | 23 | Image, konteýner, port, volume, network, Swarm we Django taslamasyny Compose bilen işletmek |
| `django-git-diploma` | Django Git/GitHub diplomy | 14 | Django okuw taslamasy esasynda gurnama, Git/GitHub iş akymy, PR, CI we jemleýji tapgyrlar |
|  | **Jemi** | **98** |  |

Her sapakda düşündiriş, terminal mysallary, ýerine ýetirilmeli tabşyryk we
tabşyrygyň buýrugyny barlaýan `check` nusgasy bolýar. Käbir sapaklarda
`command_notes` arkaly buýruk setirleriniň goşmaça düşündirişleri berilýär.

## 3. Tehnologiýalar we talaplar

- Python 3.10 ýa-da has täze wersiýa
- Django 5.2 (`requirements.txt` faýlynda `Django>=5.2,<6.0`)
- Döwrebap web-brauzer: JavaScript, `localStorage` we `<dialog>` goldawy bolan
  brauzer
- Docker kursundaky hakyky maşyn mysallary üçin Docker Desktop ýa-da Docker
  Engine we Docker Compose v2

Frontend üçin aýratyn Node.js gurnamak talap edilmeýär: JavaScript we CSS
faýllary Django-nyň statik faýllary hökmünde hyzmat edilýär.

## 4. Taslamanyň gurluşy

```text
manage.py                    Django dolandyryş buýruklarynyň giriş faýly
requirements.txt             Python baglylyklary
requirements-dev.txt         Coverage bilen ösüş/test baglylyklary
.env.example                 Önümçilik daşky gurşaw üýtgeýjileriniň nusgasy
README.md                    Gysga gurnama we işletme gollanmasy
resminama.md                 Şu giňişleýin taslama resminamasy
config/
  settings.py                Lokal ösüş sazlamalary
  settings_production.py     Gizlin açar/HTTPS talaply önümçilik sazlamalary
  logging.py                 JSON konsol log formatter-i
  urls.py                    Taslamanyň esasy URL ugrukdyryjysy
  asgi.py                    ASGI programma giriş nokady
  wsgi.py                    WSGI programma giriş nokady
courses/
  data.py                    lesson_data.json maglumatlaryny ýükleýji
  lesson_data.json           Kurslar, sapaklar, mysallar we tabşyryklar
  quiz_data.json             Git, GitHub we Docker test mazmuny
  models.py                  Kurs, sapak, quiz attempt, retake we rate-limit modelleri
  urls.py                    Okuw programmasynyň URL salgylary
  views.py                   Okuw, auth, quiz, health we talyp netijeleri
  teacher_views.py           Mugallym paneli/hasabat view-lary
  management/commands/       JSON sync, seed we SQLite backup buýruklary
  tests.py                   Django testleri
  templates/courses/         Okuw, netijeler, admin däl mugallym we säwlik sahypalary
  static/courses/app.js      Terminal simulýatory we UI hereketleri
  static/courses/styles.css  Sahypalaryň görnüşi we responsive ýerleşişi
scripts/
  run_fullscreen.bat         Windows-da doly ekran skriptiniň gysga ýoly
  run_fullscreen.ps1         Django serwerini we kiosk brauzerini açýar
  restore_sqlite_backup.py   Barlanan SQLite backup-y tassyklap dikeltmek
deploy/
  nginx.conf.example         HTTPS reverse-proxy başlangyç nusgasy
  learning-app.service.example systemd hyzmatynyň nusgasy
gunicorn.conf.py             Bir worker bilen önümçilik WSGI serwer sazlamasy
.github/workflows/ci.yml     Test, coverage we production check
```

Kurs/sapaklaryň çeşme mazmuny JSON faýllarynda; sinhronlamak olary `Course`/
`Lesson` modellerine idempotent görnüşde geçirýär. Ulanyjylar Django auth
modelinde, test taryhy `QuizAttempt` içinde, gaýtadan tabşyrma rugsady we
rate-limit hasaplaýjylary hem SQLite-da saklanýar. JSON-daky soraglar test
başlananda snapshot edilýär, soňra mazmun üýtgese-de öňki synag taryhy galýar.

## 5. Programmanyň işleýiş akymy

1. `manage.py` `config.settings` sazlamalary bilen Django dolandyryş
   buýruklaryny işe girizýär.
2. `config/urls.py` `/admin/` salgysyny Django adminine, galan okuw
   salgylaryny `courses.urls` modulyna geçirýär.
3. `courses.data.get_courses()` JSON faýlyny UTF-8 görnüşinde okaýar we
   `lru_cache` arkaly şol prosesde netijäni ýatda saklaýar.
4. `courses.views.index` kurs sanawyny baş sahypa berýär. `learn` saýlanan
   kursy we sapagy tapýar, mysallary setirlere bölýär, düşündirişleri goşýar
   hem-de nädogry kurs ýa-da sapak belgisi üçin 404 jogabyny berýär.
5. `learn.html` kurs maglumatlaryny, häzirki sapagy, tabşyrygy we
   simulýatoryň başlangyç gurluşyny HTML görnüşinde görkezýär. Sapak maglumatlary
   JavaScript-e Django-nyň `json_script` filtiri arkaly howpsuz geçirilýär.
6. `app.js` terminal buýruklaryny brauzerde simulýasiýa edýär we progress hem-de
   simulýator ýagdaýyny `localStorage`-a ýazýar.

## 6. Sahypalar we URL salgylary

| URL | Netije |
|---|---|
| `/` | Ähli kurslaryň sanawy |
| `/health/` | SQLite bilen kurs tablisasy bar bolsa JSON `status: ok`; näsazlykda 503 |
| `/accounts/login/`, `/accounts/register/` | Giriş we hasaba alyş |
| `/results/` | Diňe giriş eden talybyň netijeleri |
| `/quiz/<git|github|docker>/` | Wagt çäkli test |
| `/teacher/` | `teacher` toparyna degişli mugallym paneli |
| `/learn/<kurs-id>/` | Kursuň ilkinji sapagy |
| `/learn/<kurs-id>/<sapak-belgisi>/` | Belgili sapak; sanamak 0-dan başlanýar |
| `/admin/` | Django admin sahypasy |

Mysal: `/learn/docker/22/` Docker kursunyň 23-nji sapagyny açýar. Ulanyjy
tarapyndan görkezilýän sapak belgisi 1-den başlanýar, URL-däki indeks bolsa
0-dan başlanýar.

Okuw sahypasy kurs saýlaýjyny, sapak sanawyny, sapak düşündirişini, basyp
işledilýän buýruk mysallaryny, tabşyrygy we terminal simulýatoryny görkezýär.
Ekranyň giňligine görä bu bölekler bir ýa-da birnäçe sütünde ýerleşýär.

## 7. Okuw simulýatory

### Terminaly ulanmak

- Terminala buýruk ýazyp, `Enter` basyp bolýar.
- Mysal bölümindäki buýruk setirine basmak şol buýrugy simulýatorda ýerine
  ýetirýär.
- `help` simulýator tarapyndan goldanylýan esasy buýruk maşgalalaryny görkezýär.
- `Tab` käbir ilkinji buýruklary awtomatik doldurýar; `Arrow Up` we
  `Arrow Down` häzirki sahypa açyk wagty buýruk taryhynda hereket edýär.
- `clear`, `cls` ýa-da `Ctrl+L` diňe terminal çykyşyny arassalaýar.
- “Täzeden başlamak” häzirki kursuň terminal ýagdaýyny başlangyç ýagdaýa
  getirýär; ol okuw progressini arassalamaýar.
- Sapagyň `check` regex nusgasyna gabat gelýän we simulýatorda ýalňyş diýip
  tanalmadyk buýruk tabşyrygy ýerine ýetirildi diýip belläp biler.

### Saklanýan maglumatlar

`app.js` kurs ID-sini açar hökmünde ulanyp, her kurs üçin aýratyn ýagdaý saklaýar:

- `okuw-simulator:<kurs-id>` — häzirki papka, simulýator faýllary,
  simulirlenen Git sazlamalary/şahalary/commitleri, remotelar we Docker
  konteýner/image sanawy.
- `okuw-progress:<kurs-id>` — şol kursda ýerine ýetirildi diýlip bellenen
  sapaklaryň indeksleri.

Bu maglumatlar şol brauzeriň şol web sahypasyndaky `localStorage`-ynda
saklanýar; serwere iberilmeýär. Brauzer maglumatlaryny arassalamak progressi
hem-de simulýator ýagdaýyny pozar. Terminalyň buýruk taryhy diňe sahypa açyk
duran wagty saklanýar.

### Simulýatoryň çäkleri

Simulýator okuw maksatly ýeňilleşdirilen modeldir. Ol hakyky Git, GitHub ýa-da
Docker hyzmatlaryna birikmeýär, her buýrugyň ähli opsiýalaryny goldamaýar we
käbir buýruklar üçin diňe öňünden kesgitlenen jogap berýär. Mysal üçin,
`docker compose` buýrugy terminal simulýatorynda hakyky konteýner döretmeýär.
Hakyky işleýşi barlamak üçin taslamanyň kökünde terminal açyp, Docker
Compose buýruklaryny ýerine ýetirmeli.

10 sekuntlyk görkezme buýrugyň harp-harp ýazylyşyny görkezýär. Netije takmynan
4,6 sekuntdan soň simulýatoryň häzirki ýagdaýynyň wagtlaýyn göçürmesinde
hasaplanýar; görkezmäniň özi okuwçynyň esasy terminal ýagdaýyny üýtgetmeýär.

## 8. Täze kurs ýa-da sapak goşmak

1. `courses/lesson_data.json` faýlyny UTF-8 görnüşinde açyň.
2. Täze kurs goşulsa, aşakdaky gurluşa laýyklykda kurs obýektini esasy
   JSON sanawyna goşuň:

   ```json
   {
     "id": "mysal-kurs",
     "title": "Mysal kurs",
     "intro": "Kurs barada gysgaça maglumat.",
     "steps": []
   }
   ```

3. Kursuň `steps` sanawyna sapak obýektini goşuň. Sapaklar üçin şu meýdanlar
   ulanylýar:

   ```json
   {
     "slug": "1-ilkinji-sapak",
     "title": "1. Ilkinji sapak",
     "text": "Düşündiriş. Täze abzas üçin iki sany \n ulanyň.",
     "example": "# Mysal düşündirişi\nhelp",
     "task": "help buýrugyny synap görüň.",
     "hint": "help",
     "check": "^help$",
     "command_notes": {
       "help": "Simulýatoryň kömek habaryny görkezýär."
     }
   }
   ```

   `title`, `text`, `example` we `task` sahypany görkezmek üçin ulanylýar.
   `check` tabşyrygyň buýrugyny barlaýan regex nusgasydyr. `slug`, `hint` we
   `command_notes` sapak maglumatlarynda ulanylyp bilýän goşmaça meýdanlardyr;
   häzirki URL ugrukdyrylyşy sapak indeksine esaslanýar. `command_notes`
   mysaldaky ýerine ýetirip bolýan setirleri düşündirýär.
4. `example` içindäki `#` bilen başlanýan setirler düşündiriş hökmünde
   görkezilýär; beýleki setirler basyp simulýatorda synalyp bilner.
5. `check` JavaScript `RegExp` hökmünde ulanylýar. Backslash belgilerini JSON
   içinde iki gezek ýazmaly: meselem, `\\.`.
6. Täze kurs goşulanda, onuň `id` bahasynyň URL üçin laýykdygyny, sahypadaky
   sapak sanawynyň dogry çykýandygyny we degişli testleriň täzelenendigini
   barlaň.
7. JSON sintaksisini barlaň:

   ```powershell
   py -m json.tool courses/lesson_data.json
   ```

   Soňra Django testlerini işlediň.

## 9. Lokal gurnama we işletme

Taslama kökünde Python 3.10+ bolmaly. Windows PowerShell üçin:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
py manage.py migrate
py manage.py runserver
```

Serwer adaty ýagdaýda `http://127.0.0.1:8000/` salgysynda açylýar. Serweri
mekdep ýa-da ýerli toruň beýleki enjamlaryndan görmek üçin:

```powershell
py manage.py runserver 0.0.0.0:8000
```

Linux/macOS ulgamlarynda virtual gurşawy işjeňleşdirmek we Python buýrugyny
ulanmak görnüşi:

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Windows-da Chrome ýa-da Edge bilen Django Git/GitHub diplomy sahypasyny kiosk
görnüşinde açmak üçin:

```powershell
scripts\run_fullscreen.bat
```

## 10. Önümçilige ýerleşdirmek

Taslama Docker/Compose ýerleşdiriş gurallaryny öz içine almaýar. Linux
serwerinde Gunicorn-y systemd hyzmaty, Nginx-i HTTPS ters proksi hökmünde
ulanyp göni işletmek barada görkezmeler [DEPLOYMENT.md](./DEPLOYMENT.md)-da.
Önümçilikde `config.settings_production`, aýratyn gizlin açar, HTTPS,
`ALLOWED_HOSTS` we bir Gunicorn worker gerek. SQLite maglumat bazasyny
serweriň persistent bukjasynda saklap, backup alyň; Docker okuw sapaklarynda
görkezilen Compose buýruklary diňe okuw mysalydyr.

## 11. Daşky gurşaw sazlamalary we howpsuzlyk

Ähli daşky gurşaw üýtgeýjileriniň sanawy, default-lary we ulanylyşy
`README.md` hem-de `.env.example` içinde. Önümçilikde
`DJANGO_SETTINGS_MODULE=config.settings_production` ulanylýar; sekret,
explicit `ALLOWED_HOSTS`, Secure session/CSRF cookies, HTTPS redirect we
JSON loglar talap edilýär. `DEBUG` önümçilik konfigurasiýasynda hemişe öçük.
Rate limitler SQLite-da HMAC bilen hash edilen key-lere saklanýar. Login,
registrasiýa, quiz start we submit limitleri `.env`-den sazlanýar.

Önümçilikde ulanyjy tarapyndan media upload edilmeýär. `MEDIA_ROOT` bukjasy
diňe geljekde goşuljak mümkinçilikler üçin taýýarlanyldy; statik faýllary
WhiteNoise hyzmat edýär.

## 12. Barlaglar

Taslama kökünde Django testlerini we konfigurasiýa barlagyny işlediň:

```powershell
py manage.py test
py manage.py check
py manage.py check --deploy --settings=config.settings_production
coverage run --rcfile=.coveragerc manage.py test
coverage report --rcfile=.coveragerc
```

Testler kurs/sapak, hasaba alyş/CSRF, rate limit, Git/GitHub/Docker test,
SQLite backup, JSON sync, student maglumatlarynyň gizlinligi, mugallym
analitikasy we migrasiýa barlaglaryny öz içine alýar.

Linux önümçilik hyzmatynyň ýagdaýyny we loglaryny görmek üçin:

```sh
sudo systemctl status learning-app
sudo journalctl -u learning-app -n 100 --no-pager
```

## 13. Tejribe akymy we giňeltmek

- Sapak mazmunyny üýtgetmek: `courses/lesson_data.json`.
- Sahypalaryň maglumatlaryny geçirmek: `courses/views.py`.
- URL salgylaryny goşmak: `courses/urls.py` we zerur bolsa `config/urls.py`.
- Sapak HTML gurluşyny üýtgetmek: `courses/templates/courses/`.
- Terminalyň buýruk modelini, tabşyryk barlagyny ýa-da görkezme wagtyny
  üýtgetmek: `courses/static/courses/app.js`.
- Reňkleri, ýerleşişi we kiçi ekran düzgünlerini üýtgetmek:
  `courses/static/courses/styles.css`.
- Django sazlamalaryny üýtgetmek: `config/settings.py`.
- Önümçilik sazlamalary: `config/settings_production.py`.
- Django sahypalarynyň garaşylýan netijelerini barlamak: `courses/tests.py`.
- Maglumat bazasyna backup almak: `python manage.py backup_database`.

Täze terminal buýrugy öwredilende, şol buýrugyň simulýatoryň `run` /
`runGit` / `runGh` / `runDocker` işläp bejerişine hakykatdanam goşulandygyny
barlaň. Mysal ýa-da tabşyryk simulýatorda ýerine ýetirilip bilinmeýän hakyky
operasiýa bolsa, sapagyň tekstinde munuň diňe daşarky terminalda ýa-da degişli
programmada ýerine ýetirilmelidigini anyk düşündiriň.
