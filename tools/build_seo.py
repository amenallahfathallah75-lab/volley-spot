"""Génère une page HTML statique par club (club/*.html), une page par département
(clubs/*.html), sitemap.xml et robots.txt à partir de index.html.
Usage : python3 tools/build_seo.py   (nécessite playwright + chromium)"""
import asyncio, json, os, re, shutil, html, http.server, threading, functools
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://volleyspot.fr/'
DUMP = """window.__VS_DUMP = () => clubs.map(c => ({ id: rawClubId(c), slug: clubSlug(c), name: c.name, city: c.city,
  postcode: c.postcode, dep: c.dep, depLabel: depLabel(c.dep), gender: c.gender, cats: pouleLabels(c.categories), youth: (YOUTH_LEVELS[rawClubId(c)] || []),
  lat: c.latitude, lon: c.longitude, approx: !!c.geo_approx, colors: c.couleurs || '', logo: c.logo || '', fem: (c.gender === 'Féminin' || c.gender === 'Mixte'),
  gyms: (c.gymsList || []).map(g => ({ name: g.name, address: g.address, postcode: g.postcode, city: g.city })) }));
"""
def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory='/tmp/vs_seo')
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8799), h); threading.Thread(target=srv.serve_forever, daemon=True).start(); return srv
async def dump():
    shutil.rmtree('/tmp/vs_seo', ignore_errors=True); shutil.copytree(ROOT, '/tmp/vs_seo', ignore=shutil.ignore_patterns('.git', 'club', 'clubs', 'jeunes', 'ville'))
    p = '/tmp/vs_seo/index.html'; s = open(p, encoding='utf-8').read()
    i = s.rindex('})();\n</script>'); s = s[:i] + DUMP + s[i:]; open(p, 'w', encoding='utf-8').write(s)
    srv = serve()
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
        pg = await b.new_page()
        async def route(r):
            await (r.continue_() if r.request.url.startswith('http://127.0.0.1:8799') else r.abort())
        await pg.route('**/*', route)
        await pg.goto('http://127.0.0.1:8799/index.html'); await pg.wait_for_timeout(3000)
        data = await pg.evaluate('window.__VS_DUMP()'); await b.close()
    srv.shutdown(); return data
E = lambda x: html.escape(str(x or ''))
CSS = """body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0;background:#f6f1e7;color:#1d2a2b;line-height:1.5}
main{max-width:720px;margin:0 auto;padding:24px 18px 60px}a{color:#0f6b62}header a{font-weight:800;text-decoration:none;color:#1d2a2b;font-size:20px}
header span{color:#e04e39}h1{font-size:26px;margin:18px 0 4px}.sub{color:#5b6b6c;margin:0 0 16px}.card{background:#fff;border:1px solid #e6dccb;border-radius:14px;padding:14px 16px;margin:14px 0}
.pill{display:inline-block;background:#f6f1e7;border:1px solid #e6dccb;border-radius:8px;padding:2px 9px;margin:2px 4px 2px 0;font-size:13px;font-weight:600}
.cta{display:inline-block;background:#e04e39;color:#fff;border-radius:12px;padding:12px 18px;font-weight:700;text-decoration:none;margin-top:8px}
ul{padding-left:18px}li{margin:4px 0}footer{color:#7b8a8b;font-size:12.5px;margin-top:30px}"""
def page(title, desc, canon, body, ld=None):
    kind = "club" if "/club/" in canon else ("annuaire" if canon.endswith("/clubs/") else "dep")
    ld_tag = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ''
    return f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{canon}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{canon}"><meta property="og:type" content="website"><meta property="og:image" content="https://volleyspot.fr/og-image.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:site_name" content="VolleySpot"><meta property="og:locale" content="fr_FR"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/icons/favicon.svg" type="image/svg+xml"><link rel="icon" href="/icons/favicon-96.png" sizes="96x96" type="image/png"><style>{CSS}</style>{ld_tag}</head><body><main>
<header><a href="../">Volley<span>Spot</span></a></header>{body}
<footer>Données issues de l'annuaire public de la FFVolley. VolleySpot est un projet indépendant, non affilié à la FFVolley.</footer></main><script>try{{if(!sessionStorage.getItem("vs_seen")){{sessionStorage.setItem("vs_seen","1");fetch("https://wckxfpnawicgdvdpsblv.supabase.co/rest/v1/rpc/track_view",{{method:"POST",keepalive:true,headers:{{"Content-Type":"application/json",apikey:"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Indja3hmcG5hd2ljZ2R2ZHBzYmx2Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODgwMzUzNDcsImV4cCI6MjEwMzYxMTM0N30.KIe8Led9Y9-UwIcA-8P5XapCJBOP5XpcgbO05ZNfkwE",Authorization:"Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Indja3hmcG5hd2ljZ2R2ZHBzYmx2Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODgwMzUzNDcsImV4cCI6MjEwMzYxMTM0N30.KIe8Led9Y9-UwIcA-8P5XapCJBOP5XpcgbO05ZNfkwE"}},body:JSON.stringify({{p_kind:"{kind}"}})}}).catch(function(){{}})}}}}catch(e){{}}</script></body></html>"""
SMALL = {'de','du','des','la','le','les','sur','sous','en','et','aux','au','lès','les'}
def tcity(x):
    x = (x or '').strip()
    if not x or x != x.upper(): return x
    def w(i, t): return t if (i and t in SMALL) else '-'.join(p[:1].upper() + p[1:] for p in t.split('-'))
    out = ' '.join(w(i, t) for i, t in enumerate(x.lower().split()))
    return re.sub(r"\b([DL])'(\w)", lambda m: m.group(1).lower() + "'" + m.group(2).upper(), out).replace('St ', 'St-').replace('Ste ', 'Ste-')
def dslug(dep): return re.sub(r'[^a-z0-9]+', '-', dep.lower())
LEV = {'N': 'National', 'C': 'Coupe de France', 'R': 'Régional', 'D': 'Départemental'}
YEARS = [('M7', 'Baby / M7', '2020 et après'), ('M9', 'M9', '2018-2019'), ('M11', 'M11', '2016-2017'), ('M13', 'M13', '2014-2015'), ('M15', 'M15', '2012-2013'), ('M18', 'M18', '2009-2011'), ('M21', 'M21', '2006-2008')]
def ypar(code):
    m = re.match(r'^(M\d+)([FMX])-([NCRD])(4?)$', code)
    return (m.group(1), m.group(2), LEV[m.group(3)] + (' · 4x4' if m.group(4) else '')) if m else None
def youth_card(c):
    T = [t for t in map(ypar, c.get('youth') or []) if t]
    if not T: return ''
    cols = ''
    for g, lbl in (('M', 'Garçons'), ('F', 'Filles'), ('X', 'Mixte')):
        L = [t for t in T if t[1] == g]
        if L: cols += f'<p style="margin:8px 0 2px"><b>{lbl}</b></p>' + ''.join(f'<span class="pill">{E(t[0])} · {E(t[2])}</span>' for t in L)
    return f'<div class="card"><b>Équipes jeunes 2026/2027</b>{cols}<p class="sub" style="margin:8px 0 0;font-size:13px">Équipes engagées en championnat FFVolley. M13 = moins de 13 ans, M15 = moins de 15 ans, M18 = moins de 18 ans.' + (f' <a href="../jeunes/{dslug(c["dep"])}.html">Autres clubs jeunes du département</a>' if c.get('dep') else '') + '</p></div>'
def youth_summary(c):
    T = [t for t in map(ypar, c.get('youth') or []) if t]
    ages = sorted({int(t[0][1:]) for t in T}); gs = {t[1] for t in T}
    who = 'filles et garçons' if ('X' in gs or {'F', 'M'} <= gs) else ('filles' if gs == {'F'} else 'garçons')
    rng = f'M{ages[0]}' if len(ages) == 1 else f'M{ages[0]} à M{ages[-1]}'
    return f'{rng} · {who}'

import math, unicodedata
def cslug(x):
    x = unicodedata.normalize('NFKD', x or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', x).strip('-')
def km(a, b):
    if a['lat'] is None or b['lat'] is None: return 1e9
    r = math.pi / 180; dl = (b['lat'] - a['lat']) * r; dn = (b['lon'] - a['lon']) * r
    h = math.sin(dl / 2) ** 2 + math.cos(a['lat'] * r) * math.cos(b['lat'] * r) * math.sin(dn / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))
def initials(n):
    w = [x for x in re.split(r'[^A-Za-zÀ-ÿ0-9]+', n or '') if x and x.lower() not in ('de','du','la','le','les','et','d','l','des','volley','ball','club')]
    return (''.join(x[0] for x in w[:3]) or (n or '?')[:2]).upper()
CITY_CSS = """.cl{display:flex;gap:12px;align-items:center;background:#fff;border:1px solid #e6dccb;border-radius:14px;padding:12px;margin:10px 0;text-decoration:none;color:#1d2a2b}
.cl img,.cl .ini{width:46px;height:46px;flex:none;object-fit:contain;border-radius:10px}.cl .ini{display:flex;align-items:center;justify-content:center;background:#1f3d63;color:#fff;font-weight:800;font-size:14px}
.cl b{display:block;font-size:15px}.cl span{font-size:13px;color:#5b6b6c}.crumb{font-size:13px;color:#5b6b6c;margin-top:14px}.crumb a{color:#5b6b6c}
.near a{display:inline-block;margin:3px 10px 3px 0}.big{background:#e04e39;color:#fff;border-radius:14px;padding:16px;margin-top:18px}.big b{font-size:16px}.big p{margin:6px 0 10px;color:#ffe1da;font-size:14px}.big a{display:inline-block;background:#fff;color:#e04e39;border-radius:10px;padding:10px 14px;font-weight:700;text-decoration:none}"""
def city_card(c, rel):
    logo = f'<img src="../{E(c["logo"])}" alt="" loading="lazy">' if c.get('logo') and not str(c['logo']).startswith('http') else (f'<img src="{E(c["logo"])}" alt="" loading="lazy">' if c.get('logo') else f'<span class="ini">{E(initials(c["name"]))}</span>')
    lv = ', '.join([re.sub(r'(\S)([MF])$', r'\1 \2', x) for x in (c['cats'] or [])[:3]] + (['jeunes'] if c.get('youth') else []))
    where = c['city'] + (f" ({c['postcode']})" if c.get('postcode') and not rel else '') + (f" · {rel}" if rel else '')
    return f'<a class="cl" href="../club/{c["slug"]}.html">{logo}<div><b>{E(c["name"])}</b><span>{E(where)}{(" · " + E(lv)) if lv else ""}</span></div></a>'
def build_cities(data, bydep):
    os.makedirs(os.path.join(ROOT, 'ville'), exist_ok=True)
    bycity = {}
    for c in data:
        if c['city']: bycity.setdefault((cslug(c['city']), c['dep']), []).append(c)
    # nom de page unique par ville (homonymes : on ajoute le département)
    names = {}
    for (sl, dep) in bycity: names.setdefault(sl, []).append(dep)
    pages = {}
    for (sl, dep), cl in bycity.items():
        ref = next((c for c in cl if c['lat'] is not None), None)
        near = [c for c in data if c not in cl and ref and km(ref, c) <= 15]
        near.sort(key=lambda c: km(ref, c))
        if len(cl) + len(near) < 3 or not re.search(r'[A-Za-zÀ-ÿ]', cl[0]['city']): continue
        slug = sl if len(names[sl]) == 1 else f'{sl}-{dslug(dep)}'
        pages[(sl, dep)] = { 'slug': slug, 'city': cl[0]['city'], 'dep': dep, 'depLabel': cl[0]['depLabel'], 'clubs': cl, 'near': near[:12], 'ref': ref }
    urls = []
    for k, pg in pages.items():
        cl, ref = pg['clubs'], pg['ref']; city = pg['city']; n = len(cl)
        others = sorted([q for q in pages.values() if q is not pg and q['ref'] and ref], key=lambda q: km(ref, q['ref']))[:6]
        lv = sorted({x for c in cl for x in (c['cats'] or [])}, key=lambda x: ('PRO' not in x, 'ELITE' not in x, x[:2] != 'N2', x[:2] != 'N3', x))
        fem = any(c.get('fem') for c in cl); youth = sum(1 for c in cl if c.get('youth'))
        intro = (f"{n} club{'s' if n > 1 else ''} de volley-ball affilié{'s' if n > 1 else ''} FFVolley à {city}" if n else f"Clubs de volley-ball autour de {city}")
        bits = []
        if lv: bits.append('niveaux ' + ', '.join(re.sub(r'(\S)([MF])$', r'\1 \2', x) for x in lv[:4]))
        if youth: bits.append(f"{youth} avec des équipes jeunes")
        if fem: bits.append('équipes féminines')
        intro += (' : ' + ', '.join(bits) if bits else '') + '. Gymnases, catégories, contact et matchs à venir.'
        lst = ''.join(city_card(c, '') for c in sorted(cl, key=lambda c: c['name']))
        nlst = ''.join(city_card(c, f"à {round(km(ref, c))} km" if km(ref, c) >= 1 else 'tout près') for c in pg['near']) if pg['near'] else ''
        near_links = ' '.join(f'<a href="{q["slug"]}.html">{E(q["city"])}</a>' for q in others)
        dep_link = f'<a href="../clubs/{dslug(pg["dep"])}.html">{E(pg["depLabel"])}</a>' if pg['dep'] else ''
        body = (f'<div class="crumb"><a href="../clubs/">Clubs</a> › {dep_link} › {E(city)}</div><h1>Clubs de volley à {E(city)}</h1><p class="sub">{E(intro)}</p>'
                + (lst if lst else '') + (f'<h2 style="font-size:18px;margin:22px 0 4px">Clubs à moins de 15 km</h2>{nlst}' if nlst else '')
                + (f'<div class="card near"><b>Villes proches</b><br>{near_links}</div>' if near_links else '')
                + f'<div class="big"><b>Trouve ton club sur la carte</b><p>Gymnases, horaires, prochains matchs, dans l\'appli gratuite.</p><a href="../?carte=1">Ouvrir VolleySpot</a></div>'
                + f'<style>{CITY_CSS}</style>')
        canon = BASE + 'ville/' + pg['slug'] + '.html'
        title = f"Clubs de volley à {city}" + (f" ({pg['dep']})" if pg['dep'] else '') + " — VolleySpot"
        desc = intro[:155]
        ld = {"@context": "https://schema.org", "@type": "ItemList", "name": f"Clubs de volley à {city}", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": BASE + 'club/' + c['slug'] + '.html', "name": c['name']} for i, c in enumerate(cl)]}
        open(os.path.join(ROOT, 'ville', pg['slug'] + '.html'), 'w', encoding='utf-8').write(page(title, desc, canon, body, ld)); urls.append(canon)
    return pages, urls
def build(data):
    for d in ('club', 'clubs', 'jeunes', 'ville'): shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True); os.makedirs(os.path.join(ROOT, d))
    urls = []
    bydep = {}
    for c in data:
        c['city'] = tcity(c['city'])
        for g in c['gyms']: g['city'] = tcity(g.get('city'))
        bydep.setdefault(c['dep'] or '', []).append(c)
        cats = ''.join(f'<span class="pill">{E(x)}</span>' for x in (c['cats'] or [])) or '<span class="pill">Catégories non renseignées</span>'
        gyms = ''.join(f"<li><b>{E(g['name'])}</b> — {E(', '.join(x for x in [g.get('address'), ' '.join(x for x in [g.get('postcode'), g.get('city')] if x)] if x))}</li>" for g in c['gyms'])
        app = f"../?club={c['id']}"
        dep_link = f'<a href="../clubs/{dslug(c["dep"])}.html">{E(c["depLabel"])}</a>' if c['dep'] else ''
        title = f"{c['name']} — club de volley à {c['city']}"
        desc = f"{c['name']}, club de volley-ball affilié FFVolley à {c['city']}" + (f" ({c['postcode']})" if c['postcode'] else '') + ". Salles, catégories, contact et itinéraire sur VolleySpot."
        body = f"""<h1>{E(c['name'])}</h1><p class="sub">Club de volley-ball à {E(c['city'])}{(' (' + E(c['postcode']) + ')') if c['postcode'] else ''}{(' · ' + dep_link) if dep_link else ''}</p>
<div class="card"><b>Catégories et championnats</b><br>{cats}<br><span class="pill">{E(c['gender'])}</span>{('<span class="pill">Couleurs : ' + E(c['colors']) + '</span>') if c['colors'] else ''}</div>
{youth_card(c)}<div class="card"><b>Où jouer</b>{('<ul>' + gyms + '</ul>') if gyms else '<p>Salle non renseignée par la fédération.</p>'}</div>
<a class="cta" href="{app}">Voir sur la carte et contacter le club</a>
<div class="card" style="margin-top:22px"><b>Vous gérez ce club ?</b><br>Ajoutez gratuitement votre logo, vos horaires d'entraînement et vos tarifs pour attirer de nouveaux joueurs.<br><a href="{app}&amp;gerer=1">Compléter la fiche du club</a> · <a href="../espace-clubs.html">En savoir plus</a></div>"""
        canon = BASE + 'club/' + c['slug'] + '.html'
        ld = {"@context": "https://schema.org", "@type": "SportsOrganization", "name": c['name'], "sport": "Volleyball", "url": canon,
              "address": {"@type": "PostalAddress", "addressLocality": c['city'], "postalCode": c['postcode'] or None, "addressCountry": "FR"}}
        if c['lat'] is not None and not c['approx']: ld["geo"] = {"@type": "GeoCoordinates", "latitude": c['lat'], "longitude": c['lon']}
        open(os.path.join(ROOT, 'club', c['slug'] + '.html'), 'w', encoding='utf-8').write(page(title, desc, canon, body, ld)); urls.append(canon)
    cpages, curls = build_cities(data, bydep)
    for q in cpages.values():
        for c in q['clubs']:
            f = os.path.join(ROOT, 'club', c['slug'] + '.html'); h = open(f, encoding='utf-8').read()
            h = h.replace('<a class="cta"', f'<p class="sub"><a href="../ville/{q["slug"]}.html">Tous les clubs de volley à {E(q["city"])}</a></p><a class="cta"', 1)
            open(f, 'w', encoding='utf-8').write(h)
    deps = sorted(bydep.items(), key=lambda kv: kv[0])
    for dep, cl in deps:
        if not dep: continue
        lbl = cl[0]['depLabel']; name = lbl.split('·', 1)[-1].strip()
        items = ''.join(f'<li><a href="../club/{c["slug"]}.html">{E(c["name"])}</a> — {E(c["city"])}</li>' for c in sorted(cl, key=lambda c: (c['city'], c['name'])))
        canon = BASE + 'clubs/' + dslug(dep) + '.html'
        body = f'<h1>Clubs de volley — {E(name)}</h1><p class="sub">{len(cl)} clubs affiliés FFVolley</p><div class="card"><ul>{items}</ul></div><a class="cta" href="../">Ouvrir la carte</a>'
        cits = sorted([q for q in cpages.values() if q['dep'] == dep], key=lambda q: -len(q['clubs']))
        if cits: body = body.replace('<div class="card"><ul>', '<div class="card"><b>Par ville</b><br>' + ' · '.join(f'<a href="../ville/{q["slug"]}.html">{E(q["city"])}</a>' for q in cits) + '</div><div class="card"><ul>', 1)
        open(os.path.join(ROOT, 'clubs', dslug(dep) + '.html'), 'w', encoding='utf-8').write(page(f'Clubs de volley — {name} ({dep})', f'Les {len(cl)} clubs de volley-ball affiliés FFVolley en {name} : salles, catégories, contact.', canon, body)); urls.append(canon)
    yurls = []; ydeps = []
    ytable = '<div class="card"><b>Quelle catégorie pour quel âge ? (saison 2026/2027)</b><ul>' + ''.join(f'<li><b>{l}</b> : nés en {y}</li>' for _, l, y in YEARS) + '</ul></div>'
    for dep, cl in deps:
        if not dep: continue
        yc = [c for c in cl if c.get('youth')]
        if not yc: continue
        lbl = cl[0]['depLabel']; name = lbl.split('·', 1)[-1].strip(); ydeps.append((dep, name, len(yc)))
        items = ''.join(f'<li><a href="../club/{c["slug"]}.html">{E(c["name"])}</a> — {E(c["city"])} · <span class="pill">{E(youth_summary(c))}</span></li>' for c in sorted(yc, key=lambda c: (c['city'], c['name'])))
        canon = BASE + 'jeunes/' + dslug(dep) + '.html'
        body = (f'<h1>Volley pour enfants et ados — {E(name)}</h1><p class="sub">{len(yc)} clubs avec des équipes jeunes cette saison (M13, M15, M18, M21)</p>'
                f'<a class="cta" href="../?jeunes=1&amp;dep={E(dep)}">Chercher par âge dans l\'appli</a><div class="card"><ul>{items}</ul></div>' + ytable +
                '<p class="sub" style="font-size:13px">Source : FFVolley, équipes engagées en championnat 2026/2027. Beaucoup de clubs ont aussi une école de volley (baby volley, M9, M11) : contactez-les directement.</p>')
        open(os.path.join(ROOT, 'jeunes', dslug(dep) + '.html'), 'w', encoding='utf-8').write(page(f'Volley enfants et ados — {name} ({dep}) : clubs avec équipes jeunes', f'Les {len(yc)} clubs de volley avec des équipes jeunes en {name} : catégories M13, M15, M18, M21 filles et garçons, salles et contact.', canon, body))
        yurls.append(canon)
    yidx = ''.join(f'<li><a href="{dslug(d)}.html">{E(n)}</a> ({k} clubs)</li>' for d, n, k in ydeps)
    open(os.path.join(ROOT, 'jeunes', 'index.html'), 'w', encoding='utf-8').write(page('Volley pour enfants et ados en France : clubs avec équipes jeunes', 'Trouvez un club de volley pour votre enfant : équipes jeunes M13, M15, M18 et M21 par département, saison 2026/2027.', BASE + 'jeunes/',
        f'<h1>Volley pour enfants et ados</h1><p class="sub">{sum(k for _, _, k in ydeps)} clubs avec des équipes jeunes, par département</p><a class="cta" href="../?jeunes=1">Chercher par âge dans l\'appli</a>' + ytable + f'<div class="card"><ul>{yidx}</ul></div>'))
    yurls = [BASE + 'jeunes/'] + yurls
    idx = ''.join(f'<li><a href="{dslug(d)}.html">{E(cl[0]["depLabel"])}</a> ({len(cl)})</li>' for d, cl in deps if d)
    open(os.path.join(ROOT, 'clubs', 'index.html'), 'w', encoding='utf-8').write(page('Tous les clubs de volley en France par département', f'{len(data)} clubs de volley-ball affiliés FFVolley, classés par département.', BASE + 'clubs/', f'<h1>Clubs de volley par département</h1><p class="sub">{len(data)} clubs</p><div class="card"><ul>{idx}</ul></div>'))
    open(os.path.join(ROOT, 'clubs', 'liste.json'), 'w', encoding='utf-8').write(json.dumps([[c['id'], c['name'], (c['city'] or '') + (' (' + c['dep'] + ')' if c['dep'] else '')] for c in data if not str(c['id']).startswith('999')], ensure_ascii=False, separators=(',', ':')))
    urls = [BASE, BASE + 'espace-clubs.html', BASE + 'clubs/'] + urls + curls + yurls + [BASE + 'confidentialite.html', BASE + 'cgu.html']
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n')
    open(os.path.join(ROOT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\nDisallow: /design/\n')
    print(len(data), 'clubs,', len(urls), 'URLs')
if __name__ == '__main__':
    build(asyncio.run(dump()))
