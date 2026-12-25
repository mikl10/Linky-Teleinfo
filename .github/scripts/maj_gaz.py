#!/usr/bin/env python3
"""Met à jour gaz.json : prix repère mensuel de vente de gaz de la CRE, logement chauffé au gaz.

Source : Commission de régulation de l'énergie, données ouvertes « Construction du Prix Repère
de vente de gaz de la CRE » (zone GRDF). Publié vers le 10 du mois pour le mois suivant.
Rien n'est écrit si le fichier reçu paraît incomplet ou incohérent.
"""
import datetime, io, json, os, re, sys, urllib.request, zipfile
import xml.etree.ElementTree as ET

URL = "https://www.cre.fr/fileadmin/Documents/Open_data/Marches_de_detail/OPEN_DATA_GRDF.xlsx"
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
N = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

def feuilles(octets):
    """Renvoie {nom de feuille: [{colonne: valeur}, …]}."""
    z = zipfile.ZipFile(io.BytesIO(octets))
    textes = ["".join(t.text or "" for t in si.iter(N + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    liens = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    res = {}
    for f in ET.fromstring(z.read("xl/workbook.xml")).iter(N + "sheet"):
        lignes = []
        for row in ET.fromstring(z.read("xl/" + liens[f.get(R + "id")].lstrip("/").removeprefix("xl/"))).iter(N + "row"):
            l = {}
            for c in row.iter(N + "c"):
                v = c.find(N + "v")
                if v is not None and v.text:
                    col = re.match(r"[A-Z]+", c.get("r")).group()
                    if c.get("t") == "s":
                        l[col] = textes[int(v.text)].strip()
                    else:
                        try:
                            l[col] = float(v.text)
                        except ValueError:
                            l[col] = v.text
            lignes.append(l)
        res[f.get("name")] = lignes
    return res

def mois_excel(v):
    d = datetime.date(1899, 12, 30) + datetime.timedelta(days=int(v))
    return f"{d.year}-{d.month:02d}"

def grille(lignes, ht, ttc):
    """Abonnement et prix moyen du kWh dans un bloc de lignes."""
    o = {}
    for l in lignes:
        t = next((str(l[c]) for c in ("A", "B") if isinstance(l.get(c), str)), "")
        if t.startswith("Abonnement"):
            o["a"] = round(l[ttc], 2)
        elif t.startswith("Part variable moyenne"):
            o["h"], o["p"] = round(l[ht], 5), round(l[ttc], 5)
    ok = len(o) == 3 and 0.02 < o["h"] < o["p"] < 0.5 and 100 < o["a"] < 900
    return o if ok else None

def lire(octets):
    F, rep = feuilles(octets), {}
    H = F["Historique grilles"]
    debuts = [i for i, l in enumerate(H) if isinstance(l.get("A"), float) and 44000 < l["A"] < 60000]
    for i, d in enumerate(debuts):
        g = grille(H[d:debuts[i + 1] if i + 1 < len(debuts) else None], "D", "E")
        if g:
            rep[mois_excel(H[d]["A"])] = g
    titre = " ".join(str(v) for l in F["Grille tarifaire TTC"][:3] for v in l.values())
    m = re.search(r"1er\s+(\w+)\s+(\d{4})", titre)
    g = grille(F["Grilles CP"], "E", "F")
    if not m or m.group(1).lower() not in MOIS or not g:
        sys.exit("Grille du mois illisible : gaz.json n'est pas modifié.")
    rep[f"{m.group(2)}-{MOIS.index(m.group(1).lower()) + 1:02d}"] = g
    return dict(sorted(rep.items()))

def main():
    if len(sys.argv) > 1:
        octets = open(sys.argv[1], "rb").read()
    else:
        with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Linky-Teleinfo/1.0"}), timeout=60) as r:
            octets = r.read()
    rep = lire(octets)
    ancien = json.load(open("gaz.json", encoding="utf-8"))["rep"] if os.path.exists("gaz.json") else {}
    if len(rep) < 24 or (ancien and max(rep) < max(ancien)):
        sys.exit(f"Fichier incomplet ({len(rep)} mois) : gaz.json n'est pas modifié.")
    rep = dict(sorted({**ancien, **rep}.items()))
    src = "Source : Commission de régulation de l'énergie (cre.fr), prix repère de vente de gaz, zone GRDF."
    corps = ",\n".join(f'"{k}":{json.dumps(v, separators=(",", ":"))}' for k, v in rep.items())
    with open("gaz.json", "w", encoding="utf-8") as f:
        f.write(f'{{"src":{json.dumps(src, ensure_ascii=False)},"rep":{{\n{corps}\n}}}}\n')
    print(f"{len(rep)} mois, dernier : {max(rep)}")

if __name__ == "__main__":
    main()
