# Git, GitHub we Docker — Django okuw ulgamy

Git, GitHub we Docker-i öwrenmek üçin interaktiw okuw sahypasy. Django kurs sahypalaryny we sapak maglumatlaryny hyzmat edýär; terminal brauzeriň içinde simulýasiýa edilýär, hakyky ulgam buýruklary işledilmeýär.

## Mümkinçilikler

- 4 kurs we 98 türkmençe sapak
- Her sapakda düşündiriş, mysallar we ýerine ýetirilmeli tabşyryk
- Brauzer terminaly, buýruk taryhy, Tab bilen awtomatik doldurma we 10 sekuntlyk görkezme
- Okuw progressi we simulýator ýagdaýy brauzeriň `localStorage`-ynda saklanýar

## Gurnamak we işletmek

Python 3.10+ gerek.

```sh
py -m venv .venv
```

Windows:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
py manage.py migrate
py manage.py runserver
```

Linux/macOS:

```sh
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Soňra `http://127.0.0.1:8000/` salgysyny açyň. Mekdep torunda elýeterli etmek üçin:

```sh
py manage.py runserver 0.0.0.0:8000
```

## Docker bilen işletmek

Docker Desktop-y açyň we taslama kökünde şu buýrugy ýerine ýetiriň:

```sh
docker compose up --build -d
```

Sahypany `http://localhost:8000/` salgysynda açyň. Serwer loglaryny görmek üçin
`docker compose logs web`, konteýnerleri duruzmak üçin `docker compose down`
ulanyň. SQLite maglumat bazasy atlandyrylan Docker volume-de saklanýar;
`docker compose down -v` şol maglumatlary hem pozýar. Bu konfigurasiýa ýerli
okuw we synag üçin niýetlenen Django development serwerini ulanýar.

## Windows-da doly ekranda açmak

Chrome ýa-da Edge bilen app-only doly ekran görnüşini açmak üçin:

```powershell
scripts\run_fullscreen.bat
```

Şu skript Django serwerini işletýär we
`http://127.0.0.1:8000/learn/django-git-diploma/` sahypasyny kiosk/full-screen
brauzer penjiresinde açýar.

## Barlaglar

```sh
py manage.py test
py manage.py check
```

## Taslama gurluşy

- `config/` — Django sazlamalary, URL-ler we ASGI/WSGI giriş nokatlary
- `courses/lesson_data.json` — kurslaryň we sapaklaryň mazmuny
- `courses/templates/` — Django sahypa şablonlary
- `courses/static/courses/` — okuw interfeýsiniň CSS/JavaScript faýllary
- `courses/views.py` — baş sahypa, kurs/sapak sahypalary

## Quiz ulgamy

Git, GitHub we Docker sapaklarynyň ahyrynda özbaşdak wagt çäkli testler bar. Teste
gatnaşmak we şahsy netijeleri görmek üçin hasap dörediň ýa-da hasaba giriň.
Jogaplar serwerde barlanýar; synag taryhy diňe degişli ulanyja görkezilýär.
`courses/quiz_data.json` soraglary we düşündirişleri saklaýar, synag
maglumatlary bolsa SQLite maglumat bazasynda saklanýar. `My Results` sahypasynda
iň soňky bal, ortaça netije, synag taryhy we jogaplary gözden geçirmek bolýar.

Geçiş balyny we her soraga berilýän wagty `config/settings.py` içindäki
`QUIZ_PASSING_SCORE` we `QUIZ_SECONDS_PER_QUESTION` sazlamalary bilen üýtgediň.
Adaty bahalar degişlilikde 50% we 30 sekuntdyr.

Test synaglarynyň netijeleri `courses_quizattempt` SQLite tablisasynda saklanýar.
Talyplaryň tamamlan test ballary mugallym panelinde awtomatik görünýär.
Gaýtadan tabşyrmak üçin `/admin/` sahypasynda `Quiz retake permissions`
bölüminden talypyň degişli testine bir gezeklik rugsat beriň.

## Kurs maglumatlarynyň SQLite baza maglumatlary

`courses/lesson_data.json` faýlyndaky 4 kurs we 98 sapak migrasiýa arkaly
SQLite-a geçirilýär. Baza maglumatlaryny JSON faýly bilen täzeden sinhronlamak üçin:

```sh
py manage.py sync_lesson_data
```

## Mugallym paneli

Mugallym paneli ähli okuwçylaryň Git, GitHub we Docker test netijelerini, synag
taryhyny we jogap synlaryny görkezýär. Panel diňe Django-daky `teacher`
toparyna goşulan ulanyjylara elýeterlidir. `py manage.py migrate` bu topary
awtomatik döredýär. Mugallym hasabyny bellemek üçin `py manage.py createsuperuser`
bilen administrator dörediň, `/admin/` sahypasynda şol administrator bilen
giriň we ulanyjyny `teacher` toparyna goşuň.

## Daşky gurşaw sazlamalary

Önümçilikde `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0` we `DJANGO_ALLOWED_HOSTS` üýtgeýjilerini sazlaň. Adaty sazlamalar diňe ýerli işläp düzmek üçindir.
