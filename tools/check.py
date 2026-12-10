import re, sys, json, glob, os
from pathlib import Path
D = Path("dist"); bad = 0
def fail(m):
    global bad; bad += 1; print("FAIL:", m)
files = list(D.rglob("*.html"))
def exists(u):
    u = u.split("#")[0].split("?")[0]
    if not u or u == "/": return True
    p = D / u.lstrip("/")
    return p.is_file() or (p / "index.html").is_file()
for f in files:
    if "admin" in f.parts: continue
    t = f.read_text(encoding="utf-8")
    for h in re.findall(r'(?:href|src)="([^"]+)"', t):
        if h.startswith(("http", "mailto", "#", "data:")): continue
        if h.startswith("/") and not exists(h): fail("%s -> broken %s" % (f, h))
        if "/admin" in h: fail("%s links to admin" % f)
    if re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", t): fail("email-like text in %s" % f)
    if re.search(r"(?<!\d)(\+?92|0)3\d{2}[- ]?\d{7}", t): fail("phone in %s" % f)
    if re.search(r"[؀-ۿ]", t): fail("Urdu script in %s" % f)
    for m in ("<title>", 'name="description"', 'og:title', 'rel="canonical"', 'rel="icon"'):
        if m not in t: fail("%s missing %s" % (f, m))
    if "coming soon" in t.lower() or "lorem" in t.lower() or "{{" in t: fail("placeholder text in " + str(f))
sm = (D / "sitemap.xml").read_text()
n = sm.count("<loc>")
print("sitemap urls:", n, "html pages (excl admin/404/search):", len([f for f in files if "admin" not in f.parts and f.name == "index.html" and "search" not in f.parts]))
for a in glob.glob("dist/articles/*/index.html"):
    t = open(a).read()
    for k in ('"@type": "Article"', 'FAQPage', 'class="toc"', 'Related Articles', 'wa.me', 'facebook.com/sharer'):
        if k not in t: fail("%s missing %s" % (a, k))
    words = len(re.sub(r"<[^>]+>", " ", t).split())
    print(os.path.basename(os.path.dirname(a)), "words~", words)
print("admin config has categories:", all(c in open("admin/config.yml").read() for c in ["Government Schemes","World News","Study Abroad & Scholarships"]))
print("RESULT:", "OK" if not bad else "%d problems" % bad)
