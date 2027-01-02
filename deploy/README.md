# sashadith.com auf dem VPS

- Seite: Ordner `site/` (statisch, kein Build)
- Server: `/var/www/sashadith.com` ist ein Klon dieses Repositorys, nginx liefert `site/` aus
- nginx: `deploy/nginx-sashadith.com.conf` als `/etc/nginx/sites-available/sashadith.com`
- Neue Version einspielen: `git -C /var/www/sashadith.com pull --ff-only`
- Zertifikat: Let's Encrypt, Webroot `/var/www/certbot-sashadith`, erneuert sich ueber certbot.timer

Frueherer Stand (Vercel), falls zurueck noetig: A `@` 216.198.79.1, CNAME `www` 8f388c2117f32943.vercel-dns-017.com
