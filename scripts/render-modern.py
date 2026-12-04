"""Render independent modern themes over the existing static build."""
import html
import json
import os
import re
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"
settings = json.loads((ROOT / "content/settings.json").read_text(encoding="utf-8"))
data = json.loads((ROOT / "content/site.json").read_text(encoding="utf-8"))
theme = os.environ.get("BW_THEME", settings["theme"])
if theme not in {"classic", "midnight", "editorial"}:
    raise SystemExit("Unknown website theme: " + theme)
if theme == "classic":
    print("Classic orange theme: original build preserved.")
    raise SystemExit(0)

def e(value):
    return html.escape(str(value), quote=True)

def asset(value):
    value = str(value).lstrip("/")
    if not value.startswith("images/") or ".." in value.split("/") or not (SITE / value).is_file():
        raise ValueError("Invalid or missing image: " + value)
    return e(quote(value, safe="/"))

def route(value):
    if not re.fullmatch(r"[A-Za-z0-9_-]+\.html", value) or not (SITE / value).is_file():
        raise ValueError("Invalid or missing page: " + value)
    return e(value)

nav = [("index.html", "Home"), ("about.html", "About"), ("services.html", "Services"), ("training.html", "Training"), ("portfolio.html", "Work"), ("blogs.html", "Insights"), ("contact-us.html", "Contact")]
def link(url, label, cls=""):
    return f'<a class="{e(cls)}" href="{route(url)}">{e(label)}</a>'
def img(path, alt, lazy=True):
    return f'<img src="{asset(path)}" alt="{e(alt)}" {"loading=lazy" if lazy else ""} decoding="async">'
def section(title, body, eyebrow="", cls=""):
    return f'<section class="section {cls}"><div class="wrap"><div class="section-heading"><p class="eyebrow">{e(eyebrow)}</p><h2>{e(title)}</h2></div>{body}</div></section>'
def grid(items, cls=""):
    return f'<div class="grid {cls}">' + "".join(items) + '</div>'
def textcards(items):
    return grid([f'<article class="card"><span class="number">{i:02}</span><h3>{e(x["title"])}</h3><p>{e(x["description"])}</p></article>' for i,x in enumerate(items,1)])
def projects(items):
    return grid([f'<article class="project">{link(x["url"], x["title"], "project-name")}{img(x["image"], x["title"])}<div class="project-copy"><p class="eyebrow">{e(x["category"])}</p><h3>{link(x["url"], x["title"])}</h3>{link(x["url"], "Discuss a similar project" if x["url"]=="contact-us.html" else "Explore project", "text-link")}</div></article>' for x in items], "projects")
def articles(items):
    return grid([f'<article class="project">{img(x["image"], x["title"])}<div class="project-copy"><h3>{link(x["url"], x["title"])}</h3>{link(x["url"], "Read article", "text-link")}</div></article>' for x in items])
def hero(tag, title, intro, home=False):
    visual = '<div class="weave" aria-hidden="true"><div class="weave-orbit"></div><div class="weave-orbit"></div><div class="weave-orbit"></div><span>DESIGN<br>BUILD<br>EVOLVE</span></div>' if home else ""
    return f'<section class="hero {"home-hero" if home else ""}"><div class="wrap hero-inner"><div><p class="eyebrow">{e(tag)}</p><h1>{e(title)}</h1><p class="lede">{e(intro)}</p><div class="actions">{link("contact-us.html","Start a conversation","button")}{link("portfolio.html","Explore our work","secondary") if home else ""}</div></div>{visual}</div></section>'
def cta():
    return section(data["cta_title"], f'<p class="lede">{e(data["cta_intro"])}</p>{link("contact-us.html","Start a conversation","button")}', "LET'S TALK", "cta")
def stats():
    return '<div class="wrap stats">' + "".join(f'<div><strong>{e(x["value"])}</strong><span>{e(x["label"])}</span></div>' for x in data["stats"]) + '</div>'
def frame(page, title, desc, body):
    n = "".join(f'<a href="{url}" {"aria-current=page" if url==page else ""}>{e(label)}</a>' for url,label in nav)
    phone = re.sub(r"[^+0-9]", "", settings["phone"])
    whatsapp = re.sub(r"[^0-9]", "", settings["whatsapp"])
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} | Byte Weavers</title><meta name="description" content="{e(desc)}"><meta property="og:title" content="{e(title)} | Byte Weavers"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><link rel="icon" href="images/favicon.png"><link rel="stylesheet" href="css/bw-modern.css"><link rel="stylesheet" href="css/bw-{theme}.css"><script src="js/bw-contact.js" defer></script><script async src="https://www.googletagmanager.com/gtag/js?id=G-06EK18JEPJ"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','G-06EK18JEPJ');</script></head><body class="theme-{theme}"><a class="skip" href="#main">Skip to content</a><header class="header"><div class="wrap nav-wrap"><a class="brand" href="index.html">{img(settings["logo"],"Byte Weavers",False)}</a><nav aria-label="Main navigation">{n}</nav>{link("contact-us.html","Request a quote","button nav-cta")}</div></header><main id="main">{body}</main><footer><div class="wrap footer-grid"><div><strong>Byte Weavers</strong><p>Thoughtful software engineering.</p></div><div><h2>Explore</h2>{n}</div><div><h2>Contact</h2><a href="mailto:{e(settings["email"])}">{e(settings["email"])}</a><a href="tel:{e(phone)}">{e(settings["phone"])}</a><a href="https://wa.me/{e(whatsapp)}">WhatsApp</a><a href="mailto:{e(settings["careers_email"])}">Careers</a></div></div><div class="wrap copyright">© Byte Weavers. All rights reserved.</div></footer></body></html>'''
def write(page,title,desc,body):
    (SITE/page).write_text(frame(page,title,desc,body),encoding="utf-8")

# Keep the previously published detail URLs and extract their real text and images,
# not generic theme navigation or placeholder sidebars.
class Detail(HTMLParser):
    allowed = {"section","div","article","h1","h2","h3","h4","h5","h6","p","ul","ol","li","strong","b","em","i","a","img","br","blockquote","pre","code","table","thead","tbody","tr","td","th","figure","figcaption","span","dl","dt","dd"}
    void = {"img","br"}
    blocked = {"script","style","form","iframe","button","svg","noscript","nav"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.skip = []
    def handle_starttag(self, tag, attrs):
        if self.skip:
            if tag in self.blocked: self.skip.append(tag)
            return
        if tag in self.blocked:
            self.skip.append(tag)
            return
        if tag not in self.allowed: return
        attrs=dict(attrs)
        attr=""
        if tag=="img":
            try: attr=f' src="{asset(attrs.get("src",""))}" alt="{e(attrs.get("alt","Project image"))}" loading="lazy"'
            except ValueError: return
        elif tag=="a":
            href=attrs.get("href","")
            if href in {"#","", "#."} or href.startswith("javascript:"): href="contact-us.html"
            if href.startswith("./"): href=href[2:]
            parts=urlsplit(href)
            if not parts.scheme and not href.startswith("#"):
                if not re.fullmatch(r"[A-Za-z0-9_-]+\.html",parts.path) or not (SITE/parts.path).is_file(): href="contact-us.html"
            elif parts.scheme not in {"https","http","mailto","tel",""} or href.startswith("//"): href="contact-us.html"
            attr=f' href="{e(href)}"'
        if tag=="h1": tag="h2"
        self.out.append(f"<{tag}{attr}>")
    def handle_endtag(self, tag):
        if self.skip:
            if tag==self.skip[-1]: self.skip.pop()
            return
        if tag in self.allowed and tag not in self.void:
            self.out.append(f'</{"h2" if tag=="h1" else tag}>')
    def handle_data(self, value):
        if not self.skip: self.out.append(e(value))

detail_pages = {x["url"]:x for x in data["projects"]+data["articles"] if x["url"]!="contact-us.html"}
# Preserve additional real detail routes even if CMS removes their cards.
for source in ROOT.glob("*.php"):
    if source.name.startswith("portfolio-details-") or source.stem in {"creating-user-friendly-web","why-ux-in-website-development-is-important","10-popular-mobile-app-development-trend","laravel-framework-for-result-oriented-web-development","developing-real-time-applications-with-laravel-and-websockets-a-comprehensive-guide"}:
        detail_pages.setdefault(source.stem+".html",{"title":source.stem.replace("portfolio-details-","").replace("-"," ").replace("_"," ").title()})
for page,x in detail_pages.items():
    route(page)
    old=(SITE/page).read_text(encoding="utf-8")
    body=re.split(r"</header\s*>",old,flags=re.I)[-1]
    body=re.split(r"<footer\b",body,flags=re.I)[0]
    parser=Detail(); parser.feed(body)
    write(page,x["title"],x["title"]+" — Byte Weavers",hero("INSIGHTS" if page in {a["url"] for a in data["articles"]} else "SELECTED WORK",x["title"],"Explore this work and insights from Byte Weavers.")+'<article class="wrap prose">'+"".join(parser.out)+'</article>'+cta())

write("index.html",data["home_title"],data["home_intro"],hero("INDEPENDENT SOFTWARE ENGINEERING",data["home_title"],data["home_intro"],True)+stats()+section("Engineering that moves business forward",textcards(data["services"]),"WHAT WE DO")+section("Selected work",projects(data["projects"][:4])+link("portfolio.html","All projects","button"),"OUR WORK","tinted")+section("From idea to impact",textcards(data["process"]),"OUR PROCESS")+section("Insights",articles(data["articles"][:3]),"OUR THINKING")+cta())
write("about.html",data["about_title"],data["about_intro"],hero("WHO WE ARE",data["about_title"],data["about_intro"])+stats()+section("Our mission and vision",grid([f'<article class="card"><h3>Mission</h3><p>{e(data["mission"])}</p></article>',f'<article class="card"><h3>Vision</h3><p>{e(data["vision"])}</p></article>']),"OUR PURPOSE")+section("What we believe in",textcards(data["values"]),"OUR VALUES","tinted")+section("How we work",textcards(data["process"]),"ENGINEERING PROCESS")+section("Selected work",projects(data["projects"][:3]),"OUR EXPERIENCE")+section("Work with us",f'<p>Interested in joining our team? <a href="mailto:{e(settings["careers_email"])}">Get in touch with our careers team.</a></p>',"CAREERS")+cta())
write("services.html","Software engineering services","Web, mobile, cloud, quality and product engineering.",hero("WHAT WE DO","Build the right solution. Build it well.","We bring design, development and quality engineering together to solve real business challenges.")+section("Our capabilities",textcards(data["services"]),"SERVICES")+section("A clear path from discovery to delivery",textcards(data["process"]),"OUR PROCESS","tinted")+cta())
write("training.html","Technology training","Explore Byte Weavers training offerings.",hero("LEARN WITH US","Build skills for real-world technology.","Explore practical training in development, design and software quality.")+section("Courses offered",textcards(data["training"]),"TRAINING")+section("Ask about a course",link("contact-us.html","Enquire about syllabus, dates and prerequisites","button"),"NEXT STEP"))
write("portfolio.html","Selected work","Explore Byte Weavers projects.",hero("OUR WORK","Real projects. Meaningful challenges.","Explore the industries and digital products represented in our portfolio.")+section("Selected projects",projects(data["projects"]),"PORTFOLIO")+cta())
write("blogs.html","Engineering insights","Read our existing articles on technology and design.",hero("INSIGHTS","Ideas worth exploring.","Practical perspectives on software engineering, design and digital products.")+section("Articles from our archive",articles(data["articles"]),"READ & LEARN")+cta())
# Use the deployed Apps Script URL from the original build, without injecting a second endpoint.
legacy=(SITE/"contact-us.html").read_text(encoding="utf-8")
endpoint=re.search(r'https://script\.google\.com/macros/s/[A-Za-z0-9_-]+/exec',legacy)
if not endpoint: raise SystemExit("Contact endpoint missing from original build.")
form=f'''<form id="bw-contact" action="{e(endpoint.group())}" method="post"><input type="hidden" name="formKey" value="byte-weavers-contact-v1"><input type="hidden" name="sourcePage" value="contact-us.html"><div class="trap" aria-hidden="true"><label>Leave blank<input name="_gotcha" tabindex="-1" autocomplete="off"></label></div><label>Name <input name="name" autocomplete="name" required maxlength="150"></label><label>Email <input type="email" name="email" autocomplete="email" required maxlength="254"></label><label>Phone (optional)<input type="tel" name="phone" autocomplete="tel" maxlength="80"></label><label>What are you interested in?<select name="inquiryFor"><option>Software development</option><option>Design</option><option>Cloud &amp; DevOps</option><option>Training</option><option>Other</option></select></label><label>Subject (optional)<input name="subject" maxlength="200"></label><label>Tell us about your requirements<textarea name="message" rows="6" required maxlength="5000"></textarea></label><button class="button" type="submit">Send enquiry</button><p id="form-status" role="status" aria-live="polite"></p><noscript>JavaScript is needed to submit here. Please email <a href="mailto:{e(settings["email"])}">{e(settings["email"])}</a> instead.</noscript></form>'''
write("contact-us.html","Contact Byte Weavers","Discuss your project with our engineering team.",hero("CONTACT","Good conversations make good projects.","Tell us what you need, or reach us directly by email or phone.")+section("Start a conversation",f'<div class="contact-grid"><div><h3>Talk to us</h3><p><a href="mailto:{e(settings["email"])}">{e(settings["email"])}</a></p><p>{e(settings["phone"])}</p><h3>Careers</h3><p><a href="mailto:{e(settings["careers_email"])}">{e(settings["careers_email"])}</a></p></div>{form}</div>',"YOUR ENQUIRY"))
# Only publish intentionally supported pages in the modern themes.
allowed={x[0] for x in nav}|set(detail_pages)
for file in SITE.glob("*.html"):
    if file.name not in allowed: file.unlink()
print("Rendered", theme, "theme:", len(allowed), "pages.")
