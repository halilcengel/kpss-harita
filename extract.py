"""ÖSYM KPSS-2026/2 PDF'lerini indirir, data/*.json üretir.

Kullanım: python3 extract.py   (gerekenler: pdfplumber)
"""
import json, math, os, re, urllib.request
import pdfplumber

B = "https://dokuman.osym.gov.tr/web/2026/12/"
PDFS = {
    "tablo3": "tablo-3-lisans-mezunlarinin-tercihleri-arasinda-gosterebilecegi-kadro-ve-pozisyonlar-9h81io-16151244.pdf",
    "lisans": "lisans-mezunlari-cin-nitelik-kodlari-yas7q7-16152004.pdf",
    "ozel": "ozel-kosullar-5mwc6p-16151653.pdf",
    "program": "mezun-olunan-lisans-programi-vupe3v-16152004.pdf",
}
GEO_URL = "https://raw.githubusercontent.com/alpers/Turkey-Maps-GeoJSON/master/tr-cities.json"
os.makedirs("src", exist_ok=True)
os.makedirs("data", exist_ok=True)


def fetch(url, path):
    if os.path.exists(path):
        return
    # ÖSYM, tarayıcı gibi görünmeyen istekleri "Erişim Engellendi" sayfasıyla reddediyor
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
        "Accept": "application/pdf,*/*", "Referer": "https://www.osym.gov.tr/"})
    data = urllib.request.urlopen(req).read()
    if path.endswith(".pdf") and not data.startswith(b"%PDF"):
        raise SystemExit(f"PDF yerine başka içerik geldi: {url}")
    open(path, "wb").write(data)


def table_rows(path):
    for p in pdfplumber.open(path).pages:
        for t in p.extract_tables():
            for r in t:
                yield [re.sub(r"\s+", " ", (x or "").replace("\n", " ")).strip() for x in r]


for k, f in PDFS.items():
    fetch(B + f, f"src/{k}.pdf")
fetch(GEO_URL, "src/tr-cities.json")

# Tablo-3 kadroları
rows = []
for c in table_rows("src/tablo3.pdf"):
    if re.fullmatch(r"\d{9}", c[0]):
        rows.append(dict(kod=c[0], sbb=c[1], kurum=c[2], istihdam=c[3], kadro=c[4], il=c[5], ilce=c[6],
                         birim=c[7], teskilat=c[8], sinif=c[9], derece=c[10], adet=c[11],
                         nit=[n for x in c[12:] for n in x.split()]))

# Nitelik kodları, bölümler, özel koşullar
nit = {c[0]: dict(desc=c[1], prog=[x for v in c[2:] for x in v.split() if re.fullmatch(r"\d{4}", x)])
       for c in table_rows("src/lisans.pdf") if re.fullmatch(r"\d{4}", c[0])}
prog = {c[0]: c[1] for c in table_rows("src/program.pdf") if re.fullmatch(r"\d{4}", c[0])}
ozel = {c[0]: c[1] for c in table_rows("src/ozel.pdf") if re.fullmatch(r"\d{4}", c[0])}

# İl sınırları -> SVG path (equirectangular, 39° enlemde düzeltilmiş)
def up(s): return s.replace("i", "İ").replace("ı", "I").upper()
W = 1000; lon0, lon1, lat0, lat1 = 25.6, 44.9, 35.8, 42.15
k = math.cos(math.radians(39)); sx = W / ((lon1 - lon0) * k); H = round((lat1 - lat0) * sx)
pr = lambda x, y: ((x - lon0) * k * sx, (lat1 - y) * sx)
prov = []
for f in json.load(open("src/tr-cities.json"))["features"]:
    n = f["properties"]["name"]
    g = f["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    path, best = "", None
    for poly in polys:
        for ring in poly:
            out, last = [], None
            for x, y in (pr(*p[:2]) for p in ring):
                q = (round(x, 1), round(y, 1))
                if q != last: out.append(q); last = q
            path += "M" + "L".join(f"{x},{y}" for x, y in out) + "Z"
            a = abs(sum(out[i][0] * out[i - 1][1] - out[i - 1][0] * out[i][1] for i in range(len(out))))
            if best is None or a > best[0]:
                best = (a, sum(p[0] for p in out) / len(out), sum(p[1] for p in out) / len(out))
    label = "Afyonkarahisar" if n == "Afyon" else n
    prov.append(dict(name=up(label), label=label, plate=f["properties"]["number"], d=path,
                     cx=round(best[1], 1), cy=round(best[2], 1)))

unknown = {r["il"] for r in rows} - {p["name"] for p in prov}
assert not unknown, f"haritada olmayan il: {unknown}"
dump = lambda o, p: json.dump(o, open(p, "w"), ensure_ascii=False, separators=(",", ":"))
dump(rows, "data/rows.json")
dump(dict(nit=nit, prog=prog, ozel=ozel), "data/dict.json")
dump(dict(W=W, H=H, prov=prov), "data/geo.json")
print(f"{len(rows)} kadro, {len(nit)} nitelik, {len(prog)} bölüm, {len(ozel)} özel koşul, {len(prov)} il")
