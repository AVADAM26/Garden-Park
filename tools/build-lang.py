#!/usr/bin/env python3
"""Baut die Sprachseiten de/, it/, nl/, fr/ aus index.html (Englisch ist die Quelle).

Aufruf im Repo-Ordner:
    python3 tools/build-lang.py          baut alle Sprachen
    python3 tools/build-lang.py --keys   schreibt nur i18n/_en.json (alle Texte)

Texte stehen in i18n/<sprache>.json als {"englischer Text": "Übersetzung"}.
Namen und Ausdrücke, die in jeder Sprache gleich bleiben, stehen in i18n/_keep.json.
Fehlt ein Text (z. B. weil Sarah einen englischen Satz geändert hat), meldet das
Skript ihn und lässt auf der Sprachseite vorerst das Englisch stehen.
Kundenbewertungen (blockquote) werden nie übersetzt.

Unterseiten (seit 28.12.2026): Inhalt liegt in pages/<name>.html, Kopf, Menü, Kontakt und
Fusszeile kommen aus index.html. Gebaut werden /<name>/ und /<sprache>/<name>/.
Pfade in pages/ immer wie auf der Startseite schreiben (img/…, grantown-map/…), Sprünge zur
Startseite als ../#anker. Fragen in pages/faq.html mit data-home erscheinen auch auf der Startseite.
"""
import json, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'index.html'
I18N = ROOT / 'i18n'
SITE = 'https://www.garden-park.co.uk/'
PAGES = ['history', 'faq']
LANGS = {  # code: (html lang, Name in der eigenen Sprache, og:locale)
    'en': ('en-GB', 'English', 'en_GB'),
    'de': ('de-DE', 'Deutsch', 'de_DE'),             # Deutschland und Österreich, mit ß
    'de-ch': ('de-CH', 'Deutsch (Schweiz)', 'de_CH'),  # Schweiz, mit ss
    'it': ('it', 'Italiano', 'it_IT'),
    'nl': ('nl', 'Nederlands', 'nl_NL'),
    'fr': ('fr', 'Français', 'fr_FR'),
}
SOURCE = {'de': 'de', 'de-ch': 'de'}  # beide deutschen Seiten aus i18n/de.json
HREFLANG = {'en': 'en', 'de': 'de', 'de-ch': 'de-CH', 'it': 'it', 'nl': 'nl', 'fr': 'fr'}
ESZETT = json.loads((pathlib.Path(__file__).resolve().parent.parent / 'i18n' / 'de-eszett.json').read_text(encoding='utf-8'))
SS_WORD = re.compile(r"[A-Za-zÄÖÜäöü]*ss[A-Za-zÄÖÜäöü]*")
unknown_ss = set()


def to_eszett(s):
    def rep(m):
        w = m.group(0)
        if w in ESZETT['ss_zu_sz']:
            return ESZETT['ss_zu_sz'][w]
        if w not in ESZETT['bleibt']:
            unknown_ss.add(w)
        return w
    s = SS_WORD.sub(rep, s)
    for a, b in ESZETT.get('nur_de', {}).items():  # Wendungen nur für DE/AT, z. B. Ferien -> Urlaub
        if not a.startswith('_'):
            s = s.replace(a, b)
    return s


ATTRS = ('alt', 'aria-label', 'title', 'data-label-open', 'data-label-close', 'data-title')
META_CONTENT = re.compile(r'<meta (?:name="description"|property="og:(?:title|description)")')
SKIP_OPEN = re.compile(r'<(script|style|svg|blockquote|address)\b', re.I)
SKIP_CLOSE = re.compile(r'</(script|style|svg|blockquote|address)>', re.I)


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def translatable(s):
    s = norm(s)
    return bool(s) and re.search(r'[A-Za-zÀ-ÿ]', s) is not None


FLAGS = {  # kleine SVG-Fahnen (Emoji-Fahnen zeigt Windows nicht an)
    'en': '<svg class="flag" viewBox="0 0 60 30" aria-hidden="true"><path d="M0 0h60v30H0z" fill="#012169"/><path d="M0 0l60 30M60 0L0 30" stroke="#fff" stroke-width="6"/><path d="M0 0l60 30M60 0L0 30" stroke="#C8102E" stroke-width="2"/><path d="M30 0v30M0 15h60" stroke="#fff" stroke-width="10"/><path d="M30 0v30M0 15h60" stroke="#C8102E" stroke-width="6"/></svg>',
    'de': '<svg class="flag" viewBox="0 0 5 3" aria-hidden="true"><path d="M0 0h5v1H0z" fill="#000"/><path d="M0 1h5v1H0z" fill="#D00"/><path d="M0 2h5v1H0z" fill="#FFCE00"/></svg>',
    'de-ch': '<svg class="flag flag-sq" viewBox="0 0 32 32" aria-hidden="true"><path d="M0 0h32v32H0z" fill="#D52B1E"/><path d="M13 6h6v7h7v6h-7v7h-6v-7H6v-6h7z" fill="#fff"/></svg>',
    'it': '<svg class="flag" viewBox="0 0 3 2" aria-hidden="true"><path d="M0 0h1v2H0z" fill="#009246"/><path d="M1 0h1v2H1z" fill="#fff"/><path d="M2 0h1v2H2z" fill="#CE2B37"/></svg>',
    'nl': '<svg class="flag" viewBox="0 0 9 6" aria-hidden="true"><path d="M0 0h9v2H0z" fill="#AE1C28"/><path d="M0 2h9v2H0z" fill="#fff"/><path d="M0 4h9v2H0z" fill="#21468B"/></svg>',
    'fr': '<svg class="flag" viewBox="0 0 3 2" aria-hidden="true"><path d="M0 0h1v2H0z" fill="#002395"/><path d="M1 0h1v2H1z" fill="#fff"/><path d="M2 0h1v2H2z" fill="#ED2939"/></svg>',
}


def lang_block(cur, page=''):
    out = []
    for code, (_, name, _) in LANGS.items():
        if cur == 'en':
            href = '' if code == 'en' else f'{code}/'
        else:
            href = '../' if code == 'en' else f'../{code}/'
        if page:
            href = ('../' if cur == 'en' else '../../') + ('' if code == 'en' else f'{code}/') + f'{page}/'
        href = href or './'
        attr = ' aria-current="true"' if code == cur else ''
        out.append(f'<a href="{href}" hreflang="{HREFLANG[code]}" lang="{LANGS[code][0]}"{attr}>{FLAGS[code]}<span>{name}</span></a>')
    label = {'en': 'Language', 'de': 'Sprache', 'de-ch': 'Sprache', 'it': 'Lingua', 'nl': 'Taal', 'fr': 'Langue'}[cur]
    return ('<!--lang-start--><details class="nav-lang"><summary aria-label="' + label + ': ' + LANGS[cur][1] + '">'
            + FLAGS[cur] + '<span>' + cur.split('-')[0].upper() + '</span><svg class="chev" viewBox="0 0 12 8" aria-hidden="true"><path d="M1 1.5l5 5 5-5"/></svg></summary>'
            + '<div class="lang-menu">' + ''.join(out) + '</div></details><!--lang-end-->')


def head_links(cur, page=''):
    sub = f'{page}/' if page else ''
    up = '../../' if page else '../'
    url = (SITE if cur == 'en' else f'{SITE}{cur}/') + sub
    alt = ''.join(f'<link rel="alternate" hreflang="{HREFLANG[c]}" href="{(SITE if c == "en" else SITE + c + "/") + sub}">\n'
                  for c in LANGS)
    alt += f'<link rel="alternate" hreflang="x-default" href="{SITE}{sub}">\n'
    if cur in ('de', 'de-ch'):  # beim ersten Besuch nach Browsersprache: de-CH zur Schweizer Seite, de-DE/de-AT zur deutschen
        alt += ('<script>try{if(!localStorage.getItem("gp-de")){localStorage.setItem("gp-de","1");'
                'var L=(navigator.languages||[navigator.language]).join(",").toLowerCase(),c=/de-ch/.test(L),h=location.pathname.indexOf("/de-ch/")>=0;'
                'if(c&&!h)location.replace("UPde-ch/SUB"+location.hash);else if(!c&&h&&/de-(de|at)/.test(L))location.replace("UPde/SUB"+location.hash)}}catch(e){}</script>\n').replace('UPde', up + 'de').replace('SUB', sub)
    return (f'<!--head-start-->\n<link rel="canonical" href="{url}">\n{alt}'
            f'<meta property="og:locale" content="{LANGS[cur][2]}">\n<!--head-end-->')


def walk(html, fn_text, fn_attr):
    """Geht durch alle Texte und übersetzbaren Attribute; fn_* geben Ersatz zurück."""
    parts = re.split(r'(<[^>]+>)', html)
    depth = 0
    in_body = False
    for i, p in enumerate(parts):
        if p.startswith('<'):
            if p.startswith('<!--'):
                continue
            if SKIP_OPEN.match(p) and not p.endswith('/>'):
                depth += 1
            elif SKIP_CLOSE.match(p):
                depth = max(0, depth - 1)
            if p.lower().startswith('<body'):
                in_body = True
            if p.lower().startswith('<title'):
                parts[i + 1] = fn_text(parts[i + 1])
            def rep(m):
                return f'{m.group(1)}="{fn_attr(m.group(2))}"'
            p2 = re.sub(r'\b(' + '|'.join(ATTRS) + r')="([^"]*)"', rep, p)
            if META_CONTENT.match(p):
                p2 = re.sub(r'content="([^"]*)"', lambda m: f'content="{fn_attr(m.group(1))}"', p2)
            parts[i] = p2
        elif in_body and depth == 0 and translatable(p) and not parts[i - 1].lower().startswith('<title'):
            parts[i] = fn_text(p)
    return ''.join(parts)


def jsonld_desc(html, fn):
    html = re.sub(r'("description": ")([^"]*)(")', lambda m: m.group(1) + fn(m.group(2)) + m.group(3), html)
    # FAQ-Daten für Google: Fragen und Antworten mitübersetzen
    def faq(m):
        return re.sub(r'("(?:name|text)": ")((?:[^"\\]|\\.)*)(")',
                      lambda n: n.group(1) + json.dumps(fn(json.loads('"' + n.group(2) + '"')), ensure_ascii=False)[1:-1] + n.group(3), m.group(0))
    return re.sub(r'<script type="application/ld\+json" id="(?:faq|crumb)-ld">.*?</script>', faq, html, flags=re.S)


def collect(html):
    keys = []
    def add(s):
        k = norm(s)
        if translatable(k) and k not in keys:
            keys.append(k)
        return s
    walk(html, add, add)
    jsonld_desc(html, add)
    return keys


def fix_paths(html, up='../'):
    html = re.sub(r'(["\s,])(img|assets|grantown-map)/', lambda m: f'{m.group(1)}{up}{m.group(2)}/', html)
    return html


def build_page(shell, name):
    """Setzt den Inhalt aus pages/<name>.html in Kopf, Menü und Fuss der Startseite (Englisch, Pfade noch ungekürzt)."""
    raw = (ROOT / 'pages' / f'{name}.html').read_text(encoding='utf-8')
    meta = json.loads(re.match(r'<!--page (.*?)-->\n', raw).group(1))
    body = raw[raw.index('-->') + 4:]
    ld = ''.join(re.findall(r'<script type="application/ld\+json".*?</script>\n', body, flags=re.S))
    body = re.sub(r'<script type="application/ld\+json".*?</script>\n', '', body, flags=re.S)
    crumb = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Garden Park Guest House', 'item': SITE},
        {'@type': 'ListItem', 'position': 2, 'name': meta['crumb'], 'item': f'{SITE}{name}/'}]}
    ld += '<script type="application/ld+json" id="crumb-ld">' + json.dumps(crumb, ensure_ascii=False) + '</script>\n'
    h = re.sub(r'<script type="application/ld\+json">.*?</script>\n', lambda m: ld, shell, count=1, flags=re.S)
    h = re.sub(r'<title>.*?</title>', lambda m: f"<title>{meta['title']}</title>", h, count=1)
    h = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m.group(1) + meta['description'], h)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + meta['title'], h)
    if meta.get('image'):
        h = re.sub(r'(<meta property="og:image" content=")[^"]*', lambda m: m.group(1) + f"img/{meta['image']}.webp", h)
    h = re.sub(r'<link rel="preload" href="img/hero-hosts[^\n]*\n', '', h)
    contact = re.search(r'  <section class="section finale" id="contact".*?</section>\n', h, re.S).group(0)
    h = re.sub(r'<main id="main">.*?</main>', lambda m: '<main id="main">\n' + body + '\n' + contact + '\n</main>', h, flags=re.S)
    h = h.replace('<body>', '<body class="subpage">', 1)
    h = h.replace('class="brand" href="#top"', 'class="brand" href="../"')
    h = h.replace('<h2 class="footer-h">On this page</h2>', '<h2 class="footer-h">Garden Park</h2>')
    h = re.sub(r'href="#(?!main"|contact"|")', 'href="../#', h)
    # eigene Unterseiten im gleichen Tab, wenn man schon auf einer Unterseite ist
    h = re.sub(r'href="(' + '|'.join(PAGES) + r')/" target="_blank" rel="noopener"', r'href="../\1/"', h)
    return h


def parts(html, code):
    """<!--part:name--> in index.html: Inhalt aus pages/_name.html, nur für die Sprachen in dessen erster Zeile (<!--only de,it-->)."""
    def rep(m):
        raw = (ROOT / 'pages' / f'_{m.group(1)}.html').read_text(encoding='utf-8')
        only = re.match(r'<!--only (.*?)-->\n', raw)
        if code != 'alle' and code not in only.group(1).split(','):
            return ''
        return raw[only.end():]
    return re.sub(r' *<!--part:(\w+)-->\n', rep, html)


def main():
    src = SRC.read_text(encoding='utf-8')
    # Sprachwahl und Kopf-Links auch in der englischen Quelle aktuell halten
    home = re.findall(r'        <details class="faq-item" data-home>.*?</details>\n', (ROOT / 'pages' / 'faq.html').read_text(encoding='utf-8'), flags=re.S)
    src = re.sub(r'<!--faq-home-start-->.*?<!--faq-home-end-->', lambda m: '<!--faq-home-start-->\n' + ''.join(home).replace(' data-home', '') + '        <!--faq-home-end-->', src, flags=re.S)
    src = re.sub(r'<!--lang-start-->.*?<!--lang-end-->', lambda m: lang_block('en'), src, flags=re.S)
    src = re.sub(r'<!--head-start-->.*?<!--head-end-->', lambda m: head_links('en'), src, flags=re.S)
    SRC.write_text(src, encoding='utf-8')

    pages = {'': src}
    for name in PAGES:
        pages[name] = build_page(src, name).replace(' data-home', '')
        en = re.sub(r'<!--lang-start-->.*?<!--lang-end-->', lambda m: lang_block('en', name), pages[name], flags=re.S)
        en = re.sub(r'<!--head-start-->.*?<!--head-end-->', lambda m: head_links('en', name), en, flags=re.S)
        (ROOT / name).mkdir(exist_ok=True)
        (ROOT / name / 'index.html').write_text(fix_paths(en), encoding='utf-8')

    keys = []
    for h in pages.values():  # Sprachwahl baut lang_block selber
        keys += [k for k in collect(re.sub(r'<!--lang-start-->.*?<!--lang-end-->', '', parts(h, 'alle'), flags=re.S)) if k not in keys]
    I18N.mkdir(exist_ok=True)
    (I18N / '_en.json').write_text(json.dumps(keys, ensure_ascii=False, indent=1), encoding='utf-8')
    if '--keys' in sys.argv:
        print(len(keys), 'Texte in i18n/_en.json')
        return
    keep = set(json.loads((I18N / '_keep.json').read_text(encoding='utf-8')))
    keep |= {norm(k) for k in collect(lang_block('en'))} | {v[1] for v in LANGS.values()}  # wird pro Sprache neu gebaut

    for code in LANGS:
        if code == 'en':
            continue
        f = I18N / f'{SOURCE.get(code, code)}.json'
        if not f.exists():
            continue
        tr = json.loads(f.read_text(encoding='utf-8'))
        missing = []
        def t(s):
            k = norm(s)
            if not translatable(k) or k in keep:
                return s
            if k in tr:
                lead = s[:len(s) - len(s.lstrip())]
                trail = s[len(s.rstrip()):]
                v = to_eszett(tr[k]) if code == 'de' else tr[k]
                return lead + v + trail
            missing.append(k)
            return s
        for name, page in pages.items():
            out = walk(parts(page, code), t, t)
            out = jsonld_desc(out, t)
            out = out.replace('<html lang="en-GB">', f'<html lang="{LANGS[code][0]}">', 1)
            out = re.sub(r'<!--lang-start-->.*?<!--lang-end-->', lambda m: lang_block(code, name), out, flags=re.S)
            out = re.sub(r'<!--head-start-->.*?<!--head-end-->', lambda m: head_links(code, name), out, flags=re.S)
            if name:
                out = out.replace(f'"item": "{SITE}', f'"item": "{SITE}{code}/')
            else:
                out = out.replace('"url": "https://www.garden-park.co.uk/"', f'"url": "{SITE}{code}/"', 1)
            out = fix_paths(out, '../../' if name else '../')
            d = ROOT / code / name
            d.mkdir(exist_ok=True)
            (d / 'index.html').write_text(out, encoding='utf-8')
        missing = list(dict.fromkeys(missing))
        unused = [k for k in tr if k not in keys] if code != 'de-ch' else []
        print(f'{code}: gebaut, {len(missing)} fehlend, {len(unused)} nicht mehr gebraucht')
        for k in missing:
            print('   FEHLT  ', k[:90])
        for k in unused:
            print('   ALT    ', k[:90])


if __name__ == '__main__':
    main()
    if unknown_ss:
        print('ss-Wörter, die noch in i18n/de-eszett.json fehlen (ß oder bleibt?):', ', '.join(sorted(unknown_ss)))
