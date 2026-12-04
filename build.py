
import json
import re
import subprocess
import shutil
from concurrent.futures import ThreadPoolExecutor
from html import escape
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urljoin, urlsplit
from bs4 import BeautifulSoup

MARKETS = ["Taiwan", "Thailand", "Bangladesh", "Pakistan", "Saudi Arabia", "Turkey", "Egypt", "Poland", "Spain", "Brazil", "Mexico", "Peru", "Colombia", "Guatemala", "Lebanon", "India", "Ecuador", "United Kingdom", "Algeria", "Vietnam", "Argentina", "Denmark", "Georgia", "South Korea", "United Arab Emirates"]
ORIGIN = "https://www.jkorin.com"
DIST = Path("dist")
ASSETS = DIST / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)
routes = json.loads(Path("routes.json").read_text(encoding="utf-8-sig"))
source = [BeautifulSoup(Path(f".source/{i}.html").read_bytes(), "html.parser") for i in range(len(routes))]
media = {}
brand = "/wp-content/uploads/2026/02/"
contact = "/contact-us/#inquiry"
names = ["Home","Our Profile","Our History","Vision & Mission","Our Team","Textile","J. Korin Spinning","JB Ecotex","JB Group Directory","Products","Global Presence","Gallery","Career","Contact Us","Social Wall","Blog"]
def route(i):
    return "/" + routes[i]
def asset(value):
    url = urljoin(ORIGIN, value)
    parsed = urlsplit(url)
    file = unquote(parsed.path.rsplit("/", 1)[-1])
    if parsed.hostname not in {"www.jkorin.com","jkorin.com"} or not re.search(r"\.(webp|png|jpe?g|svg|gif|pdf|avif)$",file,re.I):
        return url
    media[file] = url
    return "/assets/" + quote(file)
def image(path, alt="", eager=False):
    return f'<img src="{asset(path)}" alt="{escape(alt)}" {"fetchpriority=high" if eager else "loading=lazy"} decoding="async">'
def text(node):
    return node.get_text(" ", strip=True) if node else ""
def link(label, url, cls=""):
    return f'<a class="{cls}" href="{escape(url)}">{escape(label)}</a>'
def heading(title, body, cls=""):
    return f'<section class="band {cls}"><div class="wrap"><h2>{escape(title)}</h2>{body}</div></section>'
def clean(node):
    node = BeautifulSoup(str(node),"html.parser")
    seen = set()
    for el in node.select("script, style, form, noscript, .modal, .visible-xs, .aibg-faq-toggle-icon, button, .wpcf7, .sw-controls"):
        if el.parent:
            el.decompose()
    for el in node.find_all(True):
        for attr in list(el.attrs):
            if attr.startswith("on") or attr in {"style","srcset","sizes","data-toggle","data-target","hidden","aria-hidden"}:
                del el[attr]
        if el.get("id"):
            if el["id"] in seen:
                del el["id"]
            else:
                seen.add(el["id"])
        if el.name == "img":
            value = el.get("data-src") or el.get("src")
            if value:
                el["src"] = asset(value)
            el["loading"] = "lazy"
        if el.name == "iframe":
            el["loading"] = "lazy"
            el["title"] = el.get("title","J. Korin location")
        href = el.get("href","")
        if el.name == "a" and href:
            absolute = urlsplit(urljoin(ORIGIN,href))
            if absolute.hostname in {"www.jkorin.com","jkorin.com"} and not href.startswith("#"):
                if re.search(r"\.(pdf|webp|jpg|png)$",absolute.path,re.I):
                    el["href"] = asset(href)
                elif absolute.path in {"/"+p for p in routes}:
                    el["href"] = absolute.path + ("#"+absolute.fragment if absolute.fragment else "")
    return str(node)
def card(title, photo, url, action="View details"):
    return f'<article class="card"><a class="card-photo" href="{escape(url)}">{image(photo,title)}</a><div class="card-body"><h3>{escape(title)}</h3>{link(action,url,"text-action")}</div></article>'
product_rows = []
for h in source[9].select(".details1 h3"):
    tile = h.parent.parent
    product_rows.append((text(h),tile.img["src"],urlsplit(tile.a["href"]).path))
def product_grid():
    return '<div class="cards product-grid">' + "".join(card(*row,action="Explore product") for row in product_rows) + '</div>'
def nav_item(i):
    return link(names[i],route(i))
def dropdown(label, entries):
    return f'<details class="drop"><summary>{label}</summary><div class="drop-panel">{entries}</div></details>'
def header():
    nav = nav_item(9)+dropdown("About Us","".join(nav_item(i) for i in range(1,5)))+dropdown("Companies",'<strong>Textile</strong>'+''.join(nav_item(i) for i in [5,6,7,8]))+nav_item(10)+nav_item(11)
    return f'<a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="wrap header-row"><a class="logo" href="/" aria-label="J. Korin home">{image(brand+"j-korin-logo.webp","J. Korin",True)}</a><button id="menu-toggle" aria-expanded="false" aria-controls="site-nav">Menu</button><nav id="site-nav" aria-label="Main navigation">{nav}{link("Send Inquiry",contact,"button mobile-inquiry")}</nav>{link("Send Inquiry",contact,"button header-inquiry")}</div></header>'
def footer():
    return f'''<footer class="site-footer"><div class="wrap footer-grid"><div><a class="logo" href="/">{image(brand+"j-korin-logo.webp","J. Korin")}</a><p>Textile Division | J. Korin Group</p></div><div><h2>Explore</h2>{''.join(nav_item(i) for i in [9,10,11,12,15,14])}</div><div><h2>Contact</h2><p>Plot No. 116-118 &amp; 121-124, Apparel Park, Ancillary Zone, Vanz, GIDC, Sachin, Surat-394230, Gujarat, India</p>{link("info@jkorin.com","mailto:info@jkorin.com")}{nav_item(13)}</div><div><h2>Subscription</h2>{link("Subscribe on J. Korin",ORIGIN+"/#wpcf7-f162-o1","text-action")}</div></div><div class="wrap footer-end">© J. Korin Group</div></footer>'''
def page_intro(title, section=None, photo=None):
    crumb = link("Home","/") + (f' <span>/</span> {link(section[0],section[1])}' if section else "")
    visual = f'<div class="intro-photo">{image(photo,title,True)}</div>' if photo else ""
    return f'<div class="page-intro"><div class="wrap intro-grid"><div><div class="crumb">{crumb}</div><h1>{escape(title)}</h1></div>{visual}</div></div>'
def split(title, body, photo, alt, action="", cls=""):
    return f'<section class="band {cls}"><div class="wrap split"><div>{image(photo,alt)}</div><div><h2>{title}</h2>{body}{action}</div></div></section>'
def gallery_cards(doc, count=None):
    items = doc.select(".fancybox:has(img)")
    return '<div class="cards">'+"".join(f'<figure class="card"><a class="card-photo preview-image" href="{asset(a["href"])}">{image(a.img["src"],a.img.get("alt","Gallery image"))}</a><figcaption class="card-body">{escape(a.img.get("alt",""))}</figcaption></figure>' for a in items[:count])+'</div>'
def home():
    intro = source[0].select_one("#content_block_2 p")
    paragraphs = [text(p) for p in source[6].select("#panel-0 p") if text(p)]
    manufacturing = "<p>"+escape(paragraphs[1])+"</p>" if len(paragraphs)>1 else ""
    companies = '<div class="cards two">'+card(names[6],brand+"j-korin-spinning-textile-machinery.webp",route(6),"Explore yarn manufacturing")+card(names[7],brand+"jb-ecotex-recycled-polyester-staple-fibre.webp",route(7),"Explore recycled polyester fibre")+'</div>'
    return f'''<section class="hero"><div class="wrap hero-grid"><div class="hero-copy"><p class="eyebrow">J. Korin Group · Surat, India</p><h1>Synthetic yarn,<br><em>made in Surat.</em></h1><p>{escape(text(intro))}</p><div class="actions">{link("View Products",route(9),"button")}{link("Send Inquiry",contact,"button outline")}</div></div><div class="hero-media">{image("/wp-content/uploads/2026/02/nylon-mono-filament-yarn-machine.webp","Monofilament yarn machinery at the J. Korin plant",True)}<div class="hero-caption">J. Korin Spinning <span>Surat, Gujarat</span></div></div></div></section>
    <div class="home-catalog">{heading("Explore our yarn range",product_grid(), "catalog-band")}</div>
    {split("Manufacturing &amp; quality",manufacturing,brand+"j-korin-spinning-textile-machinery.webp","J. Korin spinning machinery",link("Explore our manufacturing",route(6),"text-action"),"tinted")}
    {heading("About J. Korin",f'<div class="lead"><p>{escape(text(intro))}</p></div><div class="actions">{link("Our Profile",route(1),"button")}{link("Our History",route(2),"text-action")}</div>')}
    {heading("Our companies",companies,"tinted")}
    {heading("Global presence",f'<p>Explore our markets across Asia, Europe, Africa and the Americas.</p>{link("Explore Global Presence",route(10),"button")}',"global-band")}
    {heading("Inside J. Korin",gallery_cards(source[11],3)+link("View Gallery",route(11),"text-action"))}
    {heading("Send a product inquiry",link("Contact our sales team",contact,"button"),"tinted")}'''
def group():
    links = source[0].select('[href^="/group-of-company/#"]')
    index = '<nav class="section-index" aria-label="Group directory">'+''.join(link(text(a),"#"+a["href"].split("#",1)[1]) for a in links)+'</nav>'
    return index + ''.join(f'<div class="group-profile">{clean(source[8].find(id=a["href"].split("#",1)[1]))}</div>' for a in links)
def gallery():
    files = {i:route(i).split("?",1)[-1] for i in range(18,26)}
    tabs = [(11,"All"),(18,"Jkorin Plant"),(19,"Product Machineries"),(20,"Product"),(21,"Exhibition"),(22,"Certificate")]
    panes = []
    for i in [11,*range(18,26)]:
        query = files.get(i,"")
        panes.append(f'<section class="gallery-pane" data-query="{escape(query)}" {"hidden" if i!=11 else ""}>{gallery_cards(source[i])}</section>')
    return '<nav class="section-index" aria-label="Gallery categories">'+''.join(link(label,"/gallery/"+("?" + files[i] if i in files else "")) for i,label in tabs)+'</nav>'+''.join(panes)+'<nav class="section-index" id="gallery-pages" aria-label="Gallery pages">'+''.join(link(str(page),"/gallery/"+("?" + files[i] if i in files else "")) for page,i in enumerate([11,23,24,25],1))+'</nav>'
def enquiry(i=13):
    original = ORIGIN + route(i)
    form = source[i].select_one(".inner-block form")
    fragment = urlsplit(form.get("action","")).fragment if form else ""
    live = original+("#"+fragment if fragment else "")
    if i==12:
        return f'<section class="form-card"><h2>Apply to J. Korin</h2><p>Use the current application form to submit your details and upload your resume.</p>{link("Open application form",live,"button")}</section>'
    return f'''<section class="form-card" id="inquiry"><h2>Send Inquiry</h2>
    <form id="draft-form">
    <label>Your Name<input name="name" autocomplete="name" required></label>
    <label>Your Email<input name="email" type="email" autocomplete="email" required></label>
    <label>Your Contact<input name="phone" type="tel" autocomplete="tel" required></label>
    <label>Your Subject<input name="subject" required></label>
    <label class="wide">Your Message<textarea name="message" rows="5" required></textarea></label>
    <div class="wide actions"><button class="button">Open email draft</button>{link("Use current website form",live,"text-action")}</div>
    <p class="wide" id="draft-result" role="status"></p></form></section>'''
def about_nav(active):
    return '<nav class="about-nav" aria-label="About Us pages">'+"".join(
        f'<a {"aria-current=page" if i==active else ""} href="{route(i)}">{escape(names[i])}</a>'
        for i in range(1,5)
    )+'</nav>'

def about_page(i, block):
    if i==1:
        title = block.select_one("h2")
        copy = title.parent
        while not copy.find("p") and copy.parent is not block:
            copy = copy.parent
        photo = "/wp-content/uploads/2026/02/jkorin-manufacturing-plant.webp"
        return about_nav(i)+f'<section class="about-profile"><figure>{image(photo,"J. Korin manufacturing plant")}<figcaption>J. Korin manufacturing plant, Surat</figcaption></figure><div class="about-copy">{clean(copy)}</div></section>'
    if i in (2,4):
        first = block.select_one("h4")
        return about_nav(i)+sections_from(first.parent,"h4","timeline" if i==2 else "leadership")
    statements = []
    for title in block.select("h3"):
        if text(title) not in {"Vision","Mission"}:
            continue
        content = []
        for sibling in title.next_siblings:
            if getattr(sibling,"name",None) in {"h2","h3","h4"}:
                break
            if getattr(sibling,"name",None) and text(sibling):
                content.append(str(sibling))
        statements.append(f'<section class="statement"><h2>{escape(text(title))}</h2>{clean("".join(content))}</section>')
    return about_nav(i)+'<div class="statements">'+"".join(statements)+"</div>"

def sections_from(node, selector, layout):
    intro, sections = [], []
    for child in node.children:
        if getattr(child, "name", None) is None:
            continue
        if child.name == selector:
            sections.append([text(child), []])
        elif sections:
            sections[-1][1].append(child)
        else:
            intro.append(child)
    return clean("".join(map(str,intro))) + f'<div class="{layout}">' + "".join(
        f'<section><h3>{escape(title)}</h3>{clean("".join(map(str, content)))}</section>'
        for title, content in sections
    ) + "</div>"

def body(i):
    doc = source[i]
    block = doc.select_one("body > .inner-block")
    if i in (1,2,3,4):
        return about_page(i,block)
    if i == 5:
        return '<div class="cards two">'+card(names[6],brand+"j-korin-spinning-textile-machinery.webp",route(6),"Explore yarn manufacturing")+card(names[7],brand+"jb-ecotex-recycled-polyester-staple-fibre.webp",route(7),"Explore recycled polyester fibre")+'</div>'
    if i == 8:
        return group()
    if i == 9:
        return product_grid()
    if i == 10:
        return '<h2>Markets served</h2><ul class="market-grid">'+ "".join(f"<li>{market}</li>" for market in MARKETS) + "</ul>" + link("export@jkorin.com","mailto:export@jkorin.com","text-action")+ '<p>'+link("View current market map",ORIGIN+route(i),"button")+'</p>'
    if i == 11:
        return gallery()
    if i == 12:
        return clean(block.select_one(".col-sm-4"))+enquiry(i)
    if i == 13:
        return enquiry()+clean(doc.select_one(".contact-section-block"))+''.join(clean(m) for m in doc.body.select("iframe") if "maps" in m.get("src",""))
    if i in (6,7):
        panels = [f'<section class="content-panel"><h2>{label}</h2>{clean(panel)}</section>' for j,label in [(0,"Company overview"),(1,"Products"),(3,"Contact details")] if (panel:=doc.select_one(f"#panel-{j} .panel-body")) and (j!=1 or i!=6)]
        return "".join(panels[:1])+(product_grid() if i==6 else "")+"".join(panels[1:])+enquiry(i)
    if i == 14:
        cards = doc.select(".sw-card")
        return '<div class="cards">'+"".join('<article class="card card-body">'+clean(c)+'</article>' for c in cards)+'</div>'
    if i == 15:
        return '<div class="cards two">'+"".join(card(text(source[j].select_one(".blog-details h1")),source[j].select_one(".blog-details img")["src"],route(j),"Read article") for j in [16,17])+'</div>'
    if i in (16,17):
        article = doc.select_one(".blog-details")
        return '<article class="article">'+clean(article.img)+clean(article.select_one(".blog-meta"))+clean(article.select_one(".blog-content"))+'</article>'
    if i>=26:
        subject = text(doc.h1)
        details = block.select_one("#panel-0 .panel-body") or block
        return '<div class="product-sheet">'+clean(details)+link("Send Inquiry","/contact-us/?subject="+quote(subject)+"#inquiry","button")+'</div>' 
    return clean(block)
def render(i):
    doc = source[i]
    title = names[i] if i<len(names) else text(doc.select_one(".blog-details h1") or doc.h1)
    visual = {
        2: brand+"jkorin-manufacturing-plant.webp",
        5: brand+"j-korin-spinning-textile-machinery.webp",
        6: brand+"j-korin-spinning-textile-machinery.webp",
        7: brand+"jb-ecotex-recycled-polyester-staple-fibre.webp",
        9: "/wp-content/uploads/2026/02/nylon-mono-filament-yarn-machine.webp",
        11: brand+"jkorin-manufacturing-plant.webp",
    }.get(i)
    if i>=26:
        visual = next((photo for _,photo,path in product_rows if path==route(i)),None)
    main = home() if i==0 else page_intro(title,("Products","/products/") if i>=26 else ("Blog","/blog/") if i in (16,17) else None,visual)+f'<div class="wrap content page-{i}">{body(i)}</div>'
    desc = doc.select_one('meta[name="description"]')
    canonical = route(i) if i!=5 else "/?company_category=textile"
    html = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(text(doc.title) or title)}</title><meta name="description" content="{escape(desc.get("content","") if desc else "")}"><link rel="canonical" href="{ORIGIN+canonical}"><link rel="icon" href="{asset(brand+"cropped-j-korin-logo-32x32.webp")}"><link rel="stylesheet" href="/assets/site.css"><link rel="stylesheet" href="/assets/design.css"><script src="/assets/site.js" defer></script></head><body class="route-{i}">{header()}<main id="main">{main}</main>{footer()}<dialog id="image-preview"><button aria-label="Close image preview">Close</button><img alt=""></dialog></body></html>'''
    out = DIST / routes[i] / "index.html"
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text("
".join(line.rstrip() for line in html.splitlines())+"
",encoding="utf-8",newline="
")
for i in [*range(18),*range(26,len(routes))]:
    render(i)
(DIST/"vision-mission").mkdir(exist_ok=True)
(DIST/"vision-mission"/"index.html").write_text('<!doctype html><meta http-equiv="refresh" content="0;url=/pages/vision-mission/"><a href="/pages/vision-mission/">Vision &amp; Mission</a>',encoding="utf-8")
def download(entry):
    file,url=entry
    path=ASSETS/file
    if not path.exists():
        result=subprocess.run([shutil.which("curl.exe") or shutil.which("curl") or "curl","-fLsS","--max-time","18","--retry","1",url.replace(" ","%20"),"-o",str(path)],capture_output=True)
        if result.returncode:
            print(f"Asset unavailable: {url}",flush=True)
with ThreadPoolExecutor(max_workers=16) as worker:
    list(worker.map(download,media.items()))
print(f"Built {len(routes)-8} content pages, with {len(media)} source assets.")
