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
> buýruklar kompýuterde, GitHub-da ýa-da Docker daemon-da işledilmeýär. Diňe
> taslamanyň kökünde berlen Docker Compose görkezmeleri hakyky Django
> programmasyny konteýnerde işletmek üçin niýetlenendir.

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
- Docker usuly üçin Docker Desktop ýa-da Docker Engine we Docker Compose v2

Frontend üçin aýratyn Node.js gurnamak talap edilmeýär: JavaScript we CSS
faýllary Django-nyň statik faýllary hökmünde hyzmat edilýär.

## 4. Taslamanyň gurluşy

```text
manage.py                    Django dolandyryş buýruklarynyň giriş faýly
requirements.txt             Python baglylyklary
Dockerfile                   Django programmasy üçin Docker image-iň gurluşy
docker-compose.yml           Web hyzmaty we SQLite volume sazlamasy
.dockerignore                Docker image-e goşulmaly däl faýllar
README.md                    Gysga gurnama we işletme gollanmasy
resminama.md                 Şu giňişleýin taslama resminamasy
config/
  settings.py                Django we daşky gurşaw sazlamalary
  urls.py                    Taslamanyň esasy URL ugrukdyryjysy
  asgi.py                    ASGI programma giriş nokady
  wsgi.py                    WSGI programma giriş nokady
courses/
  data.py                    lesson_data.json maglumatlaryny ýükleýji
  lesson_data.json           Kurslar, sapaklar, mysallar we tabşyryklar
  urls.py                    Okuw programmasynyň URL salgylary
  views.py                   Sahypa maglumatlaryny taýýarlaýan Django view-lary
  tests.py                   Django testleri
  templates/courses/         Baş sahypa, okuw sahypasy we saglyk sahypasy
  static/courses/app.js      Terminal simulýatory we UI hereketleri
  static/courses/styles.css  Sahypalaryň görnüşi we responsive ýerleşişi
scripts/
  run_fullscreen.bat         Windows-da doly ekran skriptiniň gysga ýoly
  run_fullscreen.ps1         Django serwerini we kiosk brauzerini açýar
```

Kurs mazmuny maglumat bazasynda däl-de, JSON faýlynda ýerleşýär. Taslamanyň
SQLite maglumat bazasy Django-nyň öz hyzmatlary üçin ulanylýar; programmada
kurslar ýa-da ulanyjylar üçin aýratyn Django modeli döredilmedik.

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
| `/health/` | Saglyk sahypasy; işleýän kurslaryň sanyny görkezýär |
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

## 10. Docker Compose bilen işletmek

Docker Desktop-y işe giriziň, soňra taslama kökünde:

```sh
docker compose up --build -d
docker compose ps
docker compose logs web
```

Programma `http://localhost:8000/` salgysynda elýeterli bolmaly. Compose
`Dockerfile`-dan `web` image-ni gurýar, port `8000`-i açýar we konteýner
başlanda `python manage.py migrate`-den soň Django development serwerini
`0.0.0.0:8000` salgysynda işe goýýar.

`docker-compose.yml` SQLite maglumat bazasyny `/data/db.sqlite3` ýolunda
saklamak üçin `sqlite_data` atly Docker volume-i ulanýar. `DJANGO_DB_PATH`
daşky gurşaw üýtgeýjisi sazlanmasa, Django maglumat bazasy adaty
`BASE_DIR/db.sqlite3` faýlynda galýar.

Konteýnerleri duruzmak:

```sh
docker compose down
```

Bu buýruk atlandyrylan volume-i galdyrýar. **Seresap boluň:** şu buýruk volume-i
we onuň içindäki maglumat bazasyny hem pozýar:

```sh
docker compose down -v
```

`.dockerignore` Git taryhyny, Python virtual gurşawlaryny, bytecode, SQLite
faýllaryny we ýygnalan statik faýllary image gurluşynyň kontekstine goşmaýar.

## 11. Daşky gurşaw sazlamalary we howpsuzlyk

`config/settings.py` şu sazlamalary daşky gurşaw üýtgeýjilerinden okaýar:

| Üýtgeýji | Adaty baha | Düşündiriş |
|---|---|---|
| `DJANGO_SECRET_KEY` | `local-development-key-change-before-deploy` | Django gizlin açary; önümçilikde hökman gizlin, güýçli baha bilen çalşyryň |
| `DJANGO_DEBUG` | `1` | `1` bolanda debug režimi açyk; önümçilikde `0` ediň |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Rugsat berlen host atlarynyň otur bilen bölünen sanawy |
| `DJANGO_DB_PATH` | Taslamanyň kökündäki `db.sqlite3` | SQLite maglumat bazasynyň faýl ýoly; Docker Compose `/data/db.sqlite3` belleýär |

Häzirki Docker sazlamasy ýerli okuw we synag üçin niýetlenendir: Django-nyň
development `runserver` serwerini ulanýar we `DEBUG` adaty ýagdaýda açykdyr.
Ony önümçilik serweri hökmünde ulanmaň. Önümçilikde aýratyn deployment
sazlamalary, gizlin açarlary, laýyk WSGI/ASGI serweri, statik faýl hyzmaty,
`ALLOWED_HOSTS` we howpsuzlyk çäreleri gerek.

## 12. Barlaglar

Taslama kökünde Django testlerini we konfigurasiýa barlagyny işlediň:

```powershell
py manage.py test
py manage.py check
```

Testler kurs sanawy, okuw we saglyk sahypalary, ähli sapak URL-leriniň
elýeterliligi, nädogry URL-ler, Docker boýunça täze sapak we diplomdaky mysal
buýruklarynyň düşündirişlerini barlaýar.

Docker guruşynyň bardygyny we wersiýalaryny görmek üçin:

```sh
docker --version
docker compose version
```

Docker buýruklary tapylmasa, Docker Desktop/Engine gurulmadyk ýa-da daemon
işlemeýän bolup biler. Docker barlagy Django testleriniň ýerine geçmeýär; ikisi
taslamanyň dürli böleklerini barlaýar.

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
- Django sahypalarynyň garaşylýan netijelerini barlamak: `courses/tests.py`.

Täze terminal buýrugy öwredilende, şol buýrugyň simulýatoryň `run` /
`runGit` / `runGh` / `runDocker` işläp bejerişine hakykatdanam goşulandygyny
barlaň. Mysal ýa-da tabşyryk simulýatorda ýerine ýetirilip bilinmeýän hakyky
operasiýa bolsa, sapagyň tekstinde munuň diňe daşarky terminalda ýa-da degişli
programmada ýerine ýetirilmelidigini anyk düşündiriň.
