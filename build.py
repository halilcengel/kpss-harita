import json
rows = json.load(open("data/rows.json"))
geo = json.load(open("data/geo.json"))
d = json.load(open("data/dict.json"))
keep = ["kod", "kurum", "istihdam", "kadro", "il", "ilce", "birim", "teskilat", "sinif", "derece", "adet", "nit"]
rows = [{k: r[k] for k in keep} for r in rows]
# özel koşullardan sadece tabloda geçenler; bölümlerin hepsi (arama için)
used = {c for r in rows for c in r["nit"]}
d = {"nit": d["nit"], "prog": d["prog"], "ozel": {k: v for k, v in d["ozel"].items() if k in used}}
j = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
html = (open("template.html").read()
        .replace("__ROWS__", j(rows)).replace("__GEO__", j(geo)).replace("__DICT__", j(d))
        .replace("__W__", str(geo["W"])).replace("__H__", str(geo["H"]))
        .replace("__TOTAL__", str(len(rows))))
open("index.html", "w").write(html)
print("ok", len(html))
