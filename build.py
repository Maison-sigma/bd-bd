"""Assemble les pages thématiques BDBD à partir de index.html (charte, en-tête, pied)."""
import json, re, sys, pathlib, shutil

SRC = pathlib.Path(sys.argv[1])          # dossier du site d'origine
OUT = pathlib.Path(sys.argv[2])          # dossier de sortie (site complet)
PAGES = pathlib.Path(sys.argv[3])        # fragments de contenu
BASE = "https://bd-bd.fr"

ORDRE = [
    "accompagnement-majeurs-proteges",
    "accompagnement-alzheimer-domicile",
    "troubles-psychiatriques-personne-agee",
    "refus-de-soins-personne-agee",
    "accompagnement-ehpad",
]
LIBELLES = {
    "accompagnement-majeurs-proteges": ("Majeurs protégés", "Pour les mandataires judiciaires : présence, analyse, rapport après chaque visite."),
    "accompagnement-alzheimer-domicile": ("Alzheimer et maladies neurodégénératives", "À domicile et en EHPAD, sans réduire la personne à sa maladie."),
    "troubles-psychiatriques-personne-agee": ("Troubles psychiatriques", "Schizophrénie, bipolarité : comprendre avant de vouloir calmer."),
    "refus-de-soins-personne-agee": ("Refus de soins", "Comprendre ce que le refus exprime, puis avancer au rythme de la personne."),
    "accompagnement-ehpad": ("En EHPAD", "Visites, soins de bien-être et sorties pour les résidents."),
}

if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(SRC, OUT)
index = (OUT / "index.html").read_text(encoding="utf-8")

style = re.search(r"<style>(.*?)</style>", index, re.S).group(1)
footer = re.search(r"<footer class=\"contact\".*?</footer>", index, re.S).group(0)
scripts = "\n".join(re.findall(r"<script>\s*\(function\(\)\{.*?</script>", index, re.S))

# Chemins absolus pour que les pages fonctionnent quelle que soit l'URL
def absolu(html):
    html = re.sub(r'(src|href)="(logo|img)/', r'\1="/\2/', html)
    return html.replace('href="mentions-legales.html', 'href="/mentions-legales')

footer = absolu(footer)

STYLE_PAGE = """
/* ============ PAGES THEMATIQUES ============ */
.hero-page{min-height:auto;padding-top:clamp(70px,11vh,120px);padding-bottom:clamp(64px,10vh,110px)}
.hero-page h1{font-size:clamp(32px,5vw,54px);max-width:900px;line-height:1.12}
.hero-page p{max-width:720px}
.fil{font-size:12.5px;color:var(--ivoire);opacity:.72;margin-bottom:22px;display:flex;gap:8px;flex-wrap:wrap;justify-content:center}
.fil a{color:var(--ivoire);border-bottom:1px solid rgba(247,245,240,.35)}
.fil a:hover{color:var(--ivoire);opacity:1}
.article{max-width:760px;margin:0 auto}
.article h2{font-weight:600;font-size:clamp(24px,3.2vw,31px);line-height:1.25;margin:clamp(52px,7vh,70px) 0 18px}
.article h2:first-child{margin-top:0}
.article h3{font-weight:500;font-size:19px;margin:28px 0 8px}
.article p{color:var(--eucalyptus);font-size:17px;margin-top:14px;text-wrap:pretty}
.article a{border-bottom:1px solid var(--sauge)}
.article ul{list-style:none;margin-top:16px}
.article li{position:relative;padding-left:22px;margin-bottom:11px;color:var(--eucalyptus);font-size:16.5px;line-height:1.65}
.article li::before{content:"";position:absolute;left:0;top:.66em;width:6px;height:6px;border-radius:50%;background:var(--vert-foret)}
.article strong{font-weight:600;color:var(--vert-profond)}
.article blockquote{margin:30px 0;padding-left:24px;border-left:2px solid var(--sauge);font-family:var(--citation);font-style:italic;font-size:clamp(19px,2.4vw,23px);line-height:1.55;color:var(--vert-profond)}
.etapes-page{display:grid;gap:0;margin-top:20px}
.etapes-page>div{border-top:1px solid var(--gris-chaud);padding:22px 0}
.etapes-page>div:last-child{border-bottom:1px solid var(--gris-chaud)}
.etapes-page .n{font-weight:600;font-size:11.5px;letter-spacing:.2em;text-transform:uppercase;color:var(--eucalyptus)}
.etapes-page h3{margin:8px 0 4px}
.etapes-page p{margin-top:4px;font-size:16px}
.alerte{margin:34px 0 0;background:#EFEDE6;border:1px solid var(--gris-chaud);border-radius:10px;padding:22px 26px}
.alerte p{margin:0;font-size:15.5px}
.associes .grille{display:grid;grid-template-columns:repeat(2,1fr);gap:18px}
@media(min-width:1100px){#situations .grille{grid-template-columns:repeat(5,1fr)}}
@media(max-width:640px){.associes .grille{grid-template-columns:1fr}}
.associes a.lien-page{display:block;background:var(--ivoire);border:1px solid var(--gris-chaud);border-radius:10px;padding:24px 24px 26px;transition:transform .25s cubic-bezier(.22,.8,.28,1),box-shadow .25s ease}
@media(hover:hover){.associes a.lien-page:hover{transform:translateY(-3px);box-shadow:0 18px 40px -28px rgba(31,76,65,.55)}}
.associes a.lien-page b{display:block;font-weight:600;font-size:17px;color:var(--vert-profond);margin-bottom:6px}
.associes a.lien-page span{display:block;font-size:14.5px;line-height:1.6;color:var(--eucalyptus)}
.associes a.lien-page em{display:inline-block;margin-top:12px;font-style:normal;font-weight:600;font-size:11.5px;letter-spacing:.18em;text-transform:uppercase;color:var(--vert-foret)}
.pied .liens-pied.themes{font-size:13px}
nav.liens a{white-space:nowrap}
"""

HEADER = """<header>
  <a href="/" aria-label="Bras Dessus, Bras Dessous, accueil">
    <img class="logo" src="/logo/bdbd-horizontal.png" alt="Bras Dessus, Bras Dessous, le lien pour le bien" width="190" height="35">
  </a>
  <button class="burger" id="burger" type="button" aria-expanded="false" aria-controls="menu" aria-label="Ouvrir le menu"><span></span></button>
  <nav class="liens" id="menu" aria-label="Navigation principale">
    <a href="/#manifeste">Le manifeste</a>
    <a href="/#accompagnement">L'accompagnement</a>
    <a href="/#situations">Les situations</a>
    <a href="/#mandataires">Mandataires</a>
    <a href="/#etablissements">Établissements</a>
    <a href="/#christelle">Christelle</a>
    <a href="#contact">Contact</a>
  </nav>
</header>"""

def cartes(exclure=None):
    out = []
    for s in ORDRE:
        if s == exclure:
            continue
        t, d = LIBELLES[s]
        out.append(f'      <a class="lien-page" href="/{s}"><b>{t}</b><span>{d}</span><em>Lire</em></a>')
    return "\n".join(out)

ARTICLES = pathlib.Path(sys.argv[4]) if len(sys.argv) > 4 else None
MOIS = ["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"]
def date_fr(d):
    a, m, j = d.split("-"); return f"{int(j)} {MOIS[int(m)-1]} {a}"

HEADER = HEADER.replace('    <a href="/#christelle">Christelle</a>\n', '    <a href="/#christelle">Christelle</a>\n    <a href="/journal/">Le journal</a>\n', 1)

LIENS_PIED = '    <div class="liens-pied themes">\n' + "\n".join(
    f'      <a href="/{s}">{LIBELLES[s][0]}</a>' for s in ORDRE) + '\n      <a href="/journal/">Le journal</a>\n    </div>\n'

def avec_liens_pied(f):
    return f.replace('    <div class="liens-pied">', LIENS_PIED + '    <div class="liens-pied">', 1)

footer_pages = avec_liens_pied(footer)

STYLE_PAGE += """
.meta-article{font-size:13px;letter-spacing:.06em;color:var(--ivoire);opacity:.78;margin-top:4px}
.auteur{max-width:760px;margin:clamp(56px,8vh,80px) auto 0;display:grid;grid-template-columns:96px 1fr;gap:22px;align-items:center;border-top:1px solid var(--gris-chaud);padding-top:32px}
.auteur img{width:96px;height:96px;border-radius:50%;object-fit:cover;object-position:center 18%}
.auteur b{display:block;font-weight:600;font-size:17px;color:var(--vert-profond)}
.auteur .role{display:block;font-weight:600;font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:var(--eucalyptus);margin:4px 0 8px}
.auteur p{font-size:15px;line-height:1.65;color:var(--eucalyptus)}
@media(max-width:560px){.auteur{grid-template-columns:1fr}}
.liste-articles{max-width:860px;margin:0 auto}
.liste-articles a{display:block;padding:34px 0;border-top:1px solid var(--gris-chaud)}
.liste-articles a:last-child{border-bottom:1px solid var(--gris-chaud)}
.liste-articles time{font-weight:600;font-size:11.5px;letter-spacing:.2em;text-transform:uppercase;color:var(--eucalyptus)}
.liste-articles h2{font-weight:600;font-size:clamp(21px,2.7vw,27px);line-height:1.3;margin:10px 0 10px;color:var(--vert-profond);transition:color .2s}
.liste-articles a:hover h2{color:var(--eucalyptus)}
.liste-articles p{color:var(--eucalyptus);font-size:16px;max-width:700px}
.liste-articles em{display:inline-block;margin-top:14px;font-style:normal;font-weight:600;font-size:11.5px;letter-spacing:.18em;text-transform:uppercase;color:var(--vert-foret)}
.bouton-clair{display:inline-block;margin-top:26px;padding:13px 22px;border:1px solid rgba(247,245,240,.45);border-radius:100px;color:var(--ivoire);font-weight:600;font-size:14px}
.bouton-clair:hover{background:rgba(247,245,240,.1);color:var(--ivoire)}
"""

def lire(path):
    txt = path.read_text(encoding="utf-8")
    _, meta, corps = txt.split("---", 2)
    m = {}
    for ligne in meta.strip().splitlines():
        k, v = ligne.split(":", 1)
        m[k.strip()] = v.strip()
    return m, corps.strip()

def page_html(*, title, description, url, og_type, og_title, ld, hero, main):
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="icon" type="image/png" href="/logo/favicon-512.png">
<link rel="apple-touch-icon" href="/logo/favicon-180.png">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Bras Dessus, Bras Dessous">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{og_title}">
<meta property="og:description" content="{description}">
<meta property="og:image" content="{BASE}/img/og-bdbd.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&family=Lora:ital,wght@0,400;0,500;1,400;1,500&display=swap" rel="stylesheet">
<style>{style}{STYLE_PAGE}</style>
</head>
<body>

<div class="progression" id="progression" aria-hidden="true"></div>
<a href="#contenu" class="evitement">Aller au contenu</a>

{HEADER}

<main>
<section class="hero hero-page" id="haut">
{hero}
</section>

{main}
</main>

<!-- ===== CONTACT ===== -->
{footer_pages}

{scripts}

</body>
</html>
"""

def fil(*morceaux):
    out = ['<a href="/">Accueil</a>']
    for lib, href in morceaux:
        out.append('<span aria-hidden="true">›</span>')
        out.append(f'<a href="{href}">{lib}</a>' if href else f'<span>{lib}</span>')
    return '  <nav class="fil" aria-label="Fil d\'Ariane">' + "".join(out) + "</nav>"

def ld_fil(*morceaux):
    items = [{"@type": "ListItem", "position": 1, "name": "Accueil", "item": BASE + "/"}]
    for i, (nom, url) in enumerate(morceaux, start=2):
        items.append({"@type": "ListItem", "position": i, "name": nom, "item": url})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}

PROVIDER = {"@type": "ProfessionalService", "name": "Bras Dessus, Bras Dessous", "url": BASE + "/"}
AUTEUR = {"@type": "Person", "name": "Christelle Boutonnet", "jobTitle": "Psychopraticienne",
          "url": BASE + "/#christelle",
          "sameAs": ["https://www.linkedin.com/in/christelle-boutonnet/", "https://www.instagram.com/christelle.boutonnet"]}

# ---- Pages thématiques
for slug in ORDRE:
    m, corps = lire(PAGES / f"{slug}.html")
    url = f"{BASE}/{slug}"
    ld = [{
        "@context": "https://schema.org", "@type": "Service", "name": m["service"], "serviceType": m["service"],
        "url": url, "description": m["description"],
        "provider": {**PROVIDER, "founder": {"@type": "Person", "name": "Christelle Boutonnet"}},
        "areaServed": [{"@type": "City", "name": "Paris"}, {"@type": "AdministrativeArea", "name": "Île-de-France"}],
    }, ld_fil((LIBELLES[slug][0], url))]
    hero = f"""{fil((LIBELLES[slug][0], None))}
  <span class="surtitre clair">{m['surtitre']}</span>
  <h1>{m['h1']}</h1>
  <p>{m['chapo']}</p>"""
    main = f"""<section id="contenu">
  <div class="wrap">
    <article class="article">
{corps}
    </article>
  </div>
</section>

<section class="tint associes">
  <div class="wrap">
    <div class="tete-sect">
      <span class="surtitre">Les autres situations que j'accompagne</span>
    </div>
    <div class="grille">
{cartes(exclure=slug)}
    </div>
  </div>
</section>"""
    (OUT / f"{slug}.html").write_text(page_html(title=m["title"], description=m["description"], url=url,
        og_type="website", og_title=m["h1"], ld=ld, hero=hero, main=main), encoding="utf-8")

# ---- Journal
articles = []
if ARTICLES:
    for f in ARTICLES.glob("*.html"):
        m, corps = lire(f)
        articles.append((m, corps))
articles.sort(key=lambda a: a[0]["date"], reverse=True)
(OUT / "journal").mkdir(exist_ok=True)
URL_JOURNAL = BASE + "/journal/"

AUTEUR_BLOC = """<aside class="auteur">
  <img src="/img/christelle-portrait.jpg" alt="Portrait de Christelle Boutonnet" width="96" height="96" loading="lazy">
  <div>
    <b>Christelle Boutonnet</b>
    <span class="role">Fondatrice de Bras Dessus, Bras Dessous · Psychopraticienne</span>
    <p>Depuis plus de dix ans, j'accompagne les majeurs protégés et les personnes en grande vulnérabilité, à domicile, en EHPAD et en unité protégée, à Paris et en Île-de-France. Ce que le terrain m'apprend, je l'écris ici.</p>
  </div>
</aside>"""

def mots(html):
    return len(re.sub(r"<[^>]+>", " ", html).split())

for m, corps in articles:
    slug = m["slug"]
    url = f"{URL_JOURNAL}{slug}"
    liees = [s.strip() for s in m.get("liees", "").split(",") if s.strip()]
    for s in liees:
        assert s in LIBELLES, s
    minutes = max(1, round(mots(corps) / 220))
    ld = [{
        "@context": "https://schema.org", "@type": "BlogPosting", "headline": m["h1"], "description": m["description"],
        "url": url, "mainEntityOfPage": url, "datePublished": m["date"], "dateModified": m["date"],
        "inLanguage": "fr-FR", "image": BASE + "/img/og-bdbd.jpg", "author": AUTEUR,
        "publisher": {**PROVIDER, "logo": {"@type": "ImageObject", "url": BASE + "/logo/favicon-512.png"}},
    }, ld_fil(("Le journal", URL_JOURNAL), (m["h1"], url))]
    hero = f"""{fil(("Le journal", "/journal/"), ("Article", None))}
  <span class="surtitre clair">Le journal de terrain</span>
  <h1>{m['h1']}</h1>
  <p>{m['chapo']}</p>
  <span class="meta-article">Christelle Boutonnet · <time datetime="{m['date']}">{date_fr(m['date'])}</time> · {minutes} min de lecture</span>"""
    cartes_liees = "\n".join(
        f'      <a class="lien-page" href="/{s}"><b>{LIBELLES[s][0]}</b><span>{LIBELLES[s][1]}</span><em>Découvrir</em></a>' for s in liees)
    main = f"""<section id="contenu">
  <div class="wrap">
    <article class="article">
{corps}
    </article>
{AUTEUR_BLOC}
  </div>
</section>

<section class="tint associes">
  <div class="wrap">
    <div class="tete-sect">
      <span class="surtitre">Pour aller plus loin</span>
    </div>
    <div class="grille">
{cartes_liees}
    </div>
  </div>
</section>"""
    (OUT / "journal" / f"{slug}.html").write_text(page_html(title=m["title"], description=m["description"], url=url,
        og_type="article", og_title=m["h1"], ld=ld, hero=hero, main=main), encoding="utf-8")

liste = "\n".join(
    f'""      <a href="/journal/{m["slug"]}"><time datetime="{m["date"]}">{date_fr(m["date"])}</time><h2>{m["h1"]}</h2><p>{m["description"]}</p><em>Lire l\'article</em></a>'[2:]
    for m, _ in articles)
ld_j = [{"@context": "https://schema.org", "@type": "Blog", "name": "Le journal de terrain de Christelle Boutonnet",
         "url": URL_JOURNAL, "inLanguage": "fr-FR", "author": AUTEUR, "publisher": PROVIDER,
         "blogPost": [{"@type": "BlogPosting", "headline": m["h1"], "url": f"{URL_JOURNAL}{m['slug']}", "datePublished": m["date"]} for m, _ in articles]},
        ld_fil(("Le journal", URL_JOURNAL))]
hero_j = f"""{fil(("Le journal", None))}
  <span class="surtitre clair">Le journal de terrain</span>
  <h1>Ce que le terrain m'apprend, je l'écris</h1>
  <p>Le grand âge, les maladies invisibles, les refus, les familles, les professionnels. Ce que je vois chaque semaine auprès des personnes que j'accompagne, et ce que j'en pense.</p>"""
main_j = f"""<section id="contenu">
  <div class="wrap">
    <div class="liste-articles">
{liste}
    </div>
  </div>
</section>"""
(OUT / "journal" / "index.html").write_text(page_html(
    title="Le journal de terrain de Christelle Boutonnet | Bras Dessus, Bras Dessous",
    description="Grand âge, maladies neurodégénératives et psychiatriques, refus de soins, EHPAD, familles : le regard de terrain de Christelle Boutonnet, qui accompagne les personnes vulnérables à Paris.",
    url=URL_JOURNAL, og_type="website", og_title="Le journal de terrain de Christelle Boutonnet",
    ld=ld_j, hero=hero_j, main=main_j), encoding="utf-8")

# ---- Page d'accueil
bloc = f"""
<!-- ===== LES SITUATIONS ===== -->
<section class="associes" id="situations">
  <div class="wrap">
    <div class="tete-sect">
      <span class="surtitre">Les situations que j'accompagne</span>
      <h2>Chaque situation a sa page</h2>
      <p>Pour aller plus loin sur ce que je fais, pour qui, et comment.</p>
    </div>
    <div class="grille">
{cartes()}
    </div>
  </div>
</section>
"""
index = index.replace("<!-- ===== LA MÉTHODE ===== -->", bloc.strip() + "\n\n<!-- ===== LA MÉTHODE ===== -->", 1)
index = index.replace("</style>", STYLE_PAGE + "</style>", 1)
index = avec_liens_pied(index)
index = index.replace('href="mentions-legales.html', 'href="/mentions-legales')
index = index.replace('    <a href="#reseaux">Réseaux</a>\n', '    <a href="/journal/">Le journal</a>\n', 1)
index = index.replace('      <span class="cadence">Plusieurs publications par semaine</span>\n',
    '      <span class="cadence">Plusieurs publications par semaine</span><br>\n      <a class="bouton-clair" href="/journal/">Lire le journal de terrain</a>\n', 1)
index = index.replace(
    '  "description":"Accompagnement des majeurs protégés et des personnes en grande vulnérabilité, à domicile, en EHPAD et en unité protégée."\n}',
    '  "description":"Accompagnement des majeurs protégés et des personnes en grande vulnérabilité, à domicile, en EHPAD et en unité protégée.",\n'
    '  "areaServed":[{"@type":"City","name":"Paris"},{"@type":"AdministrativeArea","name":"Île-de-France"}]\n}', 1)
# Marque et nom de Christelle dans le titre, la description et les données structurées
index = index.replace(
    "<title>Bras Dessus, Bras Dessous | Accompagnement des personnes vulnérables et des majeurs protégés</title>",
    "<title>Bras Dessus, Bras Dessous | Christelle Boutonnet, accompagnement des majeurs protégés à Paris</title>", 1)
index = index.replace(
    '<meta name="description" content="Christelle Boutonnet accompagne les majeurs protégés et les personnes en grande vulnérabilité, à domicile comme en EHPAD. Paris et Île-de-France.">',
    '<meta name="description" content="Bras Dessus, Bras Dessous : Christelle Boutonnet, psychopraticienne, accompagne les majeurs protégés et les personnes en grande vulnérabilité, à domicile comme en EHPAD. Paris et Île-de-France.">', 1)
index = index.replace('  "name":"Bras Dessus, Bras Dessous",\n',
    '  "name":"Bras Dessus, Bras Dessous",\n  "alternateName":["BDBD","Bras Dessus Bras Dessous","Bras Dessus, Bras Dessous Paris"],\n'
    '  "logo":"https://bd-bd.fr/logo/favicon-512.png",\n  "image":"https://bd-bd.fr/img/og-bdbd.jpg",\n', 1)
index = index.replace('    "jobTitle":"Psychopraticienne",\n',
    '    "jobTitle":"Psychopraticienne",\n    "url":"https://bd-bd.fr/#christelle",\n    "image":"https://bd-bd.fr/img/christelle-portrait.jpg",\n'
    '    "knowsAbout":["accompagnement des majeurs protégés","maladie d\'Alzheimer","maladies neurodégénératives","troubles psychiatriques","refus de soins","EHPAD","isolement des personnes âgées"],\n', 1)
for attendu in ['Christelle Boutonnet, accompagnement', '"alternateName"', '"knowsAbout"', 'Bras Dessus, Bras Dessous : Christelle']:
    assert attendu in index, attendu

for attendu in ['"areaServed"', 'id="situations"', 'href="/journal/">Le journal</a>', 'Lire le journal de terrain']:
    assert attendu in index, attendu
(OUT / "index.html").write_text(index, encoding="utf-8")

# ---- Sitemap (mentions légales retirées : elles sont en noindex)
urls = [(BASE + "/", "2026-12-01")] + [(f"{BASE}/{s}", "2026-12-01") for s in ORDRE] \
     + [(URL_JOURNAL, max([m["date"] for m, _ in articles] or ["2026-12-01"]))] \
     + [(f"{URL_JOURNAL}{m['slug']}", m["date"]) for m, _ in articles]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u, d in urls:
    sm.append(f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>")
sm.append("</urlset>")
(OUT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
print("ok", sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*.html")))
