import os
import subprocess
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote,urlsplit

class Check(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
        self.h1=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="h1": self.h1+=1
        if tag in {"img","script","link","a"}:
            v=a.get("src") or a.get("href")
            if v: self.links.append(v)
        if tag=="img": assert "alt" in a, a
root=Path("_site")
for theme in ("classic","midnight","editorial"):
    subprocess.run(["bash","scripts/build-static.sh"],check=True,env={**os.environ,"BW_THEME":theme})
    for name in ("index","about","services","training","portfolio","blogs","contact-us"):
        p=root/(name+".html")
        assert p.is_file(),p
        text=p.read_text()
        if theme=="classic":
            assert "css/style.css" in text
            assert "bw-modern.css" not in text
            continue
        assert 'class="theme-'+theme+'"' in text
        assert "Reevan" not in text
        if name=="contact-us":
            assert 'id="bw-contact"' in text and 'name="skype"' not in text
        assert not (root/"about-2.html").exists()
    if theme=="classic": continue
    for p in root.glob("*.html"):
        parser=Check();parser.feed(p.read_text())
        assert parser.h1==1,(p,parser.h1)
        for link in parser.links:
            u=urlsplit(link)
            if u.scheme or not u.path: continue
            assert (p.parent/unquote(u.path)).exists(),(p,link)
print("All three theme builds and modern page links passed.")
