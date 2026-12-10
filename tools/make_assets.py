#!/usr/bin/env python3
"""Creates logo, favicon and the article cover images (run once; results are saved in the project)."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UP = os.path.join(ROOT, "content", "uploads")
AS = os.path.join(ROOT, "static", "assets")
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def font(p, s): return ImageFont.truetype(p, s)

# ---- logo / favicon ----
with open(os.path.join(AS, "logo.svg"), "w") as f:
    f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#0b2a5b"/>'
            '<path d="M18 48V16h16a11 11 0 0 1 0 22H26" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
            '<circle cx="46" cy="46" r="5" fill="#5fa0ff"/></svg>')
with open(os.path.join(ROOT, "static", "favicon.svg"), "w") as f:
    f.write(open(os.path.join(AS, "logo.svg")).read())

def logo_png(size):
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * 0.22), fill=(11, 42, 91, 255))
    k = s / 64.0
    d.line([(18*k, 48*k), (18*k, 16*k), (34*k, 16*k)], fill="white", width=int(7*k), joint="curve")
    d.arc([23*k, 16*k, 45*k, 38*k], -90, 90, fill="white", width=int(7*k))
    d.line([(34*k, 38*k), (26*k, 38*k)], fill="white", width=int(7*k))
    d.ellipse([41*k, 41*k, 51*k, 51*k], fill=(95, 160, 255, 255))
    return im.resize((size, size), Image.LANCZOS)

logo_png(512).save(os.path.join(AS, "logo.png"), optimize=True)
logo_png(180).save(os.path.join(ROOT, "static", "apple-touch-icon.png"), optimize=True)
logo_png(64).save(os.path.join(ROOT, "static", "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])

# ---- cover images ----
PAL = {
    "Government Schemes": ((11, 42, 91), (20, 87, 197)),
    "How-To Guides": ((9, 56, 99), (14, 125, 170)),
    "Education & Results": ((26, 38, 110), (70, 90, 200)),
    "Mobile Prices": ((14, 30, 70), (36, 99, 190)),
    "Jobs": ((12, 50, 80), (28, 110, 160)),
    "Technology": ((16, 24, 64), (60, 70, 190)),
    "World News": ((8, 40, 70), (20, 100, 150)),
    "Study Abroad & Scholarships": ((24, 40, 100), (50, 110, 210)),
}
COVERS = [
    ("bisp-8171-check-online", "Government Schemes", "BISP 8171", "Check payment by CNIC"),
    ("ehsaas-program-registration", "Government Schemes", "Ehsaas Program", "Registration guide"),
    ("pm-laptop-scheme-apply-online", "Government Schemes", "PM Laptop Scheme", "Eligibility and registration"),
    ("check-electricity-bill-online", "How-To Guides", "Electricity Bill", "Check by reference number"),
    ("check-sim-owner-and-sims-on-cnic", "How-To Guides", "SIMs on CNIC", "How many SIMs are on your CNIC"),
    ("check-cnic-information-online", "How-To Guides", "CNIC Check", "NADRA verification guide"),
    ("9th-class-result-check-by-roll-number", "Education & Results", "9th Class Result", "Check by roll number"),
    ("matric-date-sheet", "Education & Results", "Matric Date Sheet", "When do board exams start?"),
    ("5g-supported-phones-list", "Mobile Prices", "5G Phones", "Which mobiles support 5G?"),
    ("latest-government-jobs-in-pakistan", "Jobs", "Government Jobs", "How to apply online"),
    ("fully-funded-scholarships-for-pakistani-students", "Study Abroad & Scholarships", "Fully Funded Scholarships", "How to apply"),
    ("dubai-visit-visa-price-and-requirements", "World News", "Dubai Visit Visa", "Price and requirements"),
    ("how-to-check-if-a-website-is-safe", "Technology", "Is This Website Safe?", "Spot fake websites"),
    ("default-cover", "Technology", "Pak Infos", "Every Information, In Easy Words"),
]

def gradient(w, h, c1, c2):
    im = Image.new("RGB", (w, h))
    px = im.load()
    for y in range(h):
        for x in range(w):
            t = (x / w * 0.6 + y / h * 0.4)
            px[x, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return im

def fit(text, path, size, maxw, d):
    while size > 30 and d.textlength(text, font=font(path, size)) > maxw:
        size -= 4
    return font(path, size)

for slug, cat, big, small in COVERS:
    c1, c2 = PAL[cat]
    im = gradient(1200, 630, c1, c2).convert("RGBA")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.ellipse([820, -180, 1380, 380], fill=(255, 255, 255, 22))
    od.ellipse([700, 330, 1300, 930], fill=(255, 255, 255, 16))
    od.rectangle([70, 150, 80, 480], fill=(127, 176, 255, 255))
    im = Image.alpha_composite(im, ov)
    d = ImageDraw.Draw(im)
    d.text((110, 70), cat.upper(), font=font(BOLD, 30), fill=(190, 212, 255))
    d.text((110, 160), big, font=fit(big, BOLD, 96, 960, d), fill="white")
    d.text((110, 330), small, font=fit(small, REG, 50, 960, d), fill=(215, 228, 252))
    d.text((110, 540), "PAK INFOS", font=font(BOLD, 34), fill="white")
    d.text((330, 548), "Every Information, In Easy Words", font=font(REG, 26), fill=(190, 212, 255))
    out = os.path.join(AS if slug == "default-cover" else UP, slug + ".jpg")
    im.convert("RGB").save(out, "JPEG", quality=72, optimize=True, progressive=True)
print("assets done")
