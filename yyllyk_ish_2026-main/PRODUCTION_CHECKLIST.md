# Önümçilige çykarmagyň barlag sanawy

## Release öňi

- [ ] Degişli commit/release çeşmesini synagdan geçiriň; `python manage.py test`.
- [ ] `makemigrations --check --dry-run` we migration planyny barlaň.
- [ ] Ätiýaçlyk alyň, `PRAGMA integrity_check` netijesi `ok` bolsun.
- [ ] `.env` diňe serwerde saklansyn; açar tötänleýin we azyndan 50 belgili bolsun.
- [ ] `config.settings_production` ulanylsyn; `DEBUG=False`.
- [ ] `DJANGO_ALLOWED_HOSTS` we `DJANGO_CSRF_TRUSTED_ORIGINS` hakyky domenler.
- [ ] TLS sertifikaty we HTTPS reverse proxy taýýar.
- [ ] `DJANGO_TRUST_PROXY_SSL_HEADER=1` diňe Nginx ýaly ynamdar proksi
  upstream başlygyny üýtgedýän bolsa.
- [ ] `DJANGO_SECURE_SSL_REDIRECT=1`; `check --deploy` duýduryşlaryny düşündiriň.
- [ ] HSTS-i diňe HTTPS barlanylandan soň açyň; subdomain/preload töwekgelçiligini
  bahalandyryň.
- [ ] Gunicorn kök däl systemd hyzmat ulanyjysy bilen işleýär; migrasiýa we
  collectstatic release öňünden ýerine ýetirilýär.
- [ ] SQLite-a bir Gunicorn worker ýazýar; umumy network filesystem ulanylmaýar.
- [ ] systemd restart, journal log saklanyşy we backup retention sazlanan.

## Deployment soňy

- [ ] `systemctl status learning-app` hyzmatyň işleýändigini görkezýär.
- [ ] `/health/` DB baglanyşygyny barlaýar we 200/`status: ok` berýär.
- [ ] Static CSS/JS, giriş, parol validator, student netijesi we quiz submit
  işleýär.
- [ ] Talyp özge talybyň attempt/details maglumatyny alyp bilmeýär.
- [ ] Teacher endpoint-leri diňe teacher toparyna açyk.
- [ ] Admin-den test retake rugsady berilýär, sarp edilenden soň ýapylýar.
- [ ] Admin hasaby üçin aýratyn güýçli parol we iň az zerur ygtyýary goý;
  MFA ýok bolsa, admin girişi ters proksi/VPN bilen çäklendir.
- [ ] `backup_database` işe girizildi we snapshot `integrity_check` bilen
  barlandy.
- [ ] Staging-de restore/rollback prosedurasy synaldy.
- [ ] Loglarda secret, parol ýa-da request body ýok.

## Töwekgelçilik/elle edilmeli işler

- Hakyky domain, DNS, sertifikat we hosting bu repo-da döredilmeýär.
- HSTS preload/includeSubDomains diňe infrastruktura degişli subdomainler
  tassyklandan soň açylýar.
- Öňden bar bolan hasaplar üçin umumy/gaýtadan ulanylan parol bar bolsa,
  täsirlenen ulanyjylaryň parolyny admin el bilen täzelemeli.
