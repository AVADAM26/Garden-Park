#!/usr/bin/env python3
"""Baut das Live-Paket für www.garden-park.co.uk aus dem Entwurf.

Der Entwurf auf GitHub Pages bleibt für Google gesperrt (noindex, robots.txt).
Dieses Skript kopiert nur, was auf den Server gehört, nimmt die Sperre heraus,
schreibt robots.txt und sitemap.xml und legt alles als ZIP ab.

Aufruf:  python3 tools/make-live.py   ->  ../garden-park-live/ und ../garden-park-live.zip
"""
import os, re, shutil, datetime, zipfile

SITE = 'https://www.garden-park.co.uk'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.path.dirname(ROOT), 'garden-park-live')
KEEP = ['index.html', 'favicon.ico', 'assets', 'img', 'de', 'de-ch', 'it', 'nl', 'fr', 'grantown-map', 'history', 'faq']
LANGS = ['', 'de/', 'de-ch/', 'it/', 'nl/', 'fr/']
# Cookie-Banner (Usercentrics/Termageddon) und Google Analytics wie auf der alten Seite.
# linker: Besuch geht beim Buchen auf portal.freetobook.com weiter, ohne dass Google Ads die Herkunft verliert (18.12.2026).
# Nur im Live-Paket, damit Testbesuche auf dem Entwurf nicht mitgezählt werden.
TRACKING = '''<!-- Usercentrics CMP (Consent Mode) - must load before Google tag -->
<link rel="preconnect" href="https://privacy-proxy.usercentrics.eu">
<link rel="preload" href="https://privacy-proxy.usercentrics.eu/latest/uc-block.bundle.js" as="script">
<script type="application/javascript" src="https://privacy-proxy.usercentrics.eu/latest/uc-block.bundle.js"></script>
<script id="usercentrics-cmp" src="https://app.usercentrics.eu/browser-ui/latest/loader.js" data-settings-id="GwVDhIbOF6zxi-" async></script>
<script>uc.setCustomTranslations('https://termageddon.ams3.cdn.digitaloceanspaces.com/translations/');</script>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-SYRPMSJ6TX"></script>
<script>window.dataLayer = window.dataLayer || []; function gtag(){dataLayer.push(arguments);} gtag('js', new Date()); gtag('config', 'G-SYRPMSJ6TX', {'linker': {'domains': ['garden-park.co.uk', 'portal.freetobook.com']}});</script>
'''

if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)
for k in KEEP:
    src = os.path.join(ROOT, k)
    dst = os.path.join(OUT, k)
    (shutil.copytree if os.path.isdir(src) else shutil.copy2)(src, dst)

n = 0
for dp, _, files in os.walk(OUT):
    for f in files:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        s = open(p, encoding='utf-8').read()
        s2 = re.sub(r'\s*<meta name="robots" content="noindex[^"]*">', '', s)
        # gelbes Band „Draft 2027“ nur im Entwurf
        s2 = re.sub(r'<div class="draft-note"[^>]*>.*?</div>\s*', '', s2)
        # Altes Foto (Geschichte) noch nicht freigegeben: Platzhalter und Hinweis im Text weglassen, solange er im Entwurf steht
        if 'photo-missing' in s2:
            s2 = re.sub(r'\s*<figure class="old-photo"><div class="photo-missing">.*?</figure>', '', s2, flags=re.S)
            for a in (', just as it does in the old photograph', ' genau so da wie auf dem alten Foto', ', proprio come nella vecchia fotografia',
                      ', precies zoals op de oude foto', ', exactement comme sur l’ancienne photo'):
                s2 = s2.replace(a, '')
        # Vorschaubild für Facebook/WhatsApp braucht die volle Adresse
        rel = os.path.relpath(dp, OUT).replace(os.sep, '/')
        prefix = '' if rel == '.' else rel + '/'
        s2 = re.sub(r'(<meta property="og:image" content=")(?:\.\./)*(img/[^"]+")',
                    lambda m: m.group(1) + SITE + '/' + m.group(2), s2)
        if '<meta property="og:url"' not in s2 and '<meta property="og:type"' in s2:
            s2 = s2.replace('<meta property="og:type"', '<meta property="og:url" content="%s/%s">\n<meta property="og:type"' % (SITE, prefix), 1)
        if 'G-SYRPMSJ6TX' not in s2:
            s2 = s2.replace('</head>', TRACKING + '</head>', 1)
        if s2 != s:
            open(p, 'w', encoding='utf-8').write(s2)
            n += 1

shutil.copy2(os.path.join(ROOT, 'tools', 'llms.txt'), os.path.join(OUT, 'llms.txt'))  # Kurzfassung für KI-Suchen
open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n' % SITE)
today = datetime.date.today().isoformat()
urls = [SITE + '/' + l + p for p in ('', 'history/', 'faq/') for l in LANGS] + [SITE + '/grantown-map/', SITE + '/privacy-policy/', SITE + '/cookie-policy/']
sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in urls:
    sm.append('  <url><loc>%s</loc><lastmod>%s</lastmod></url>' % (u, today))
sm.append('</urlset>')
open(os.path.join(OUT, 'sitemap.xml'), 'w').write('\n'.join(sm) + '\n')

# Kontrolle: nirgends darf noch noindex stehen
left = [os.path.join(dp, f) for dp, _, fs in os.walk(OUT) for f in fs
        if f.endswith('.html') and 'noindex' in open(os.path.join(dp, f), encoding='utf-8').read()]
# Platzhalter für das alte Foto (Geschichte) darf nicht live gehen
offen = [os.path.join(dp, f) for dp, _, fs in os.walk(OUT) for f in fs
         if f.endswith('.html') and 'photo-missing' in open(os.path.join(dp, f), encoding='utf-8').read()]
# Blog liegt nur auf Butterfly: in der Karte darf kein Blog-Link ohne volle Adresse stehen (Fehler vom 30.12.2026)
blog = len(re.findall(r'href=\\?["\']blog/', open(os.path.join(OUT, 'grantown-map', 'index.html'), encoding='utf-8').read()))
zp = OUT + '.zip'
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for dp, _, fs in os.walk(OUT):
        for f in fs:
            full = os.path.join(dp, f)
            z.write(full, os.path.relpath(full, OUT))
print('Live-Paket:', OUT, '| HTML angepasst:', n, '| noch noindex:', left or 'keine', '| ZIP:', zp)
if offen:
    print('ACHTUNG, noch Platzhalter, nicht hochladen:', offen)
if blog:
    print('ACHTUNG, Karte hat', blog, 'Blog-Links ohne volle Adresse, nicht hochladen')
