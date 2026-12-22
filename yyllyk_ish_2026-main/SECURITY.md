# Howpsuzlyk bellikleri

## Gizlin açarlar we konfigurasiýa

- Önümçilik üçin diňe `config.settings_production` ulanyň. Ol açar 50
  belgiden gysga bolsa, DEBUG hemişe öçük, host sanawy boş ýa-da `*` bolsa
  işe başlamaz.
- Hakyky `DJANGO_SECRET_KEY`-i secret manager/serwer gurşawynda saklaň;
  `.env`, log, ekran suratlary we ZIP paýlamasyna goşmaň.
- `ALLOWED_HOSTS`, CSRF trusted origins we reverse-proxy başlyklaryny diňe
  hakyky konfigurasiýa bilen sazlaň. SSL proxy başlygyny diňe ygtybarly,
  internetden göni elýeterli bolmadyk upstream üçin ynanyň.
- HTTPS taýýar bolýança HSTS-i açmaň. `includeSubDomains` we `preload`
  ulanylanda dikeltmek kyn bolup biler.

## Hasaplar we rugsatlar

- Django-nyň CSRF middleware-i, HTML autoescape-i we ORM ulanylýar; logout
  diňe POST arkaly.
- Parol syýasaty Django registrasiýa we parol formalaryna ulanylýar:
  iň az 12 belgi, umumy/san-only parollar ret edilýär.
- Student attempt-lary ulanyjy bilen baglanýar; özge talybyň netijesi
  API-den hem 404 bolýar. Mugallym sahypalary serverde `teacher` topary
  bilen barlanýar; admin aýratyn Django admin rugsadyny ulanýar.
- Login, hasaba alyş, test başlatma we tabşyrma SQLite-da atomik ýazylýan
  çäk bilen throttling edilýär. Limitler `.env.example`-de üýtgedilýär.
  Çäkden geçen quiz soragy 429 jogap berýär.
- Täze seed edilen 222201–222216 hasaplar ulanmaýan parol bilen döredilýär.
  Seed buýrugy bar bolan parollary üýtgetmeýär. Admin her hasaba özboluşly
  güýçli parol bellemeli. Öňki wersiýada ulanylýan umumy parollaryň
  bardygyny çaklaň we täsirlenen hasaplaryň parolyny el bilen täzeläň.

## Quiz goragy

Dogry jogaplar start maglumatynda ýok; backend snapshot esasynda bal
hasaplaýar. Tamamlanan attempt gaýtadan iberilse öňki netije gaýtarylýar,
täze jogaplar kabul edilmeýär. Nädogry sorag/jogap ID-leri ret edilýär.
Wagt serweriň `started_at` we `duration_seconds` bahalary bilen barlanýar.
Test başlatmagyň rugsady we attempt döretmek bir database transaction-da
ýerine ýetýär; dowam edýän synag sahypa täzeden açylanda gaýtadan berilýär.

## Loglar we şahsy maglumatlar

Loglar JSON formatda stdout/stderr-e ýazylýar; Linux-da systemd journal üçin
rotasiýa düzgünlerini serwerde sazlaň. Login şowsuzlygy, mugallym rugsady ret
edilmegi, rate-limit we runtime säwlikleri ýazylýar. Parol, session açary we
request body loglanmaýar. Rate-limit açarlary HMAC-SHA256 bilen hash edilýär.

SQLite ätiýaçlyklary ulanyjy maglumatlaryny öz içine alyp biler: faýl
rugsatlaryny çäklendiriň, göçürmäni şifrlenen/ygtybarly ýerde saklaň we
retention düzgünini berjaý ediň. Backup ZIP paýlamasyna goşulmaýar.

## Häzirki çäkler

- E-poçta arkaly parol dikeltmek, MFA we e-poçta barlagy durmuşa geçirilmedi.
- SQLite bir host/ýeke web worker üçin niýetlenýär; köp serwer/worker
  gurşawynda rate-limit we SQLite ýazgylary üçin bu konfigurasiýany göni
  ulanmaly däl.
- Rate limit sabit wagt penjirelerinde işleýär; penjire serhedinde gysga
  wagtlaýyn iki penjiräniň çägi jemlenip biler.
- Media upload endpoint-i ýok; upload howpsuzlygy häzirki scope-da däl.
- Hakyky DNS, TLS sertifikaty we hosting infrastruktura bu repoda ýok.
