#!/usr/bin/env python3
"""Met à jour trv.json : tarif réglementé d'électricité (Tarif Bleu résidentiel), par date d'effet.

Source : Commission de régulation de l'énergie, données ouvertes « Historique des tarifs réglementés
de vente d'électricité pour les consommateurs résidentiels » (options Base, Heures creuses, Tempo).
Prix TTC. Rien n'est écrit si les fichiers reçus paraissent incomplets ou incohérents.
"""
import csv, io, json, os, re, sys, urllib.request

URL = "https://www.cre.fr/fileadmin/Documents/Open_data/Marches_de_detail/"
DEPUIS = "2024-02-01"

def lire(nom):
    if len(sys.argv) > 1:
        octets = open(os.path.join(sys.argv[1], nom), "rb").read()
    else:
        with urllib.request.urlopen(urllib.request.Request(URL + nom, headers={"User-Agent": "Linky-Teleinfo/1.0"}), timeout=60) as r:
            octets = r.read()
    for l in csv.DictReader(io.StringIO(octets.decode("utf-8-sig", "replace")), delimiter=";"):
        m = re.fullmatch(r"(\d\d)/(\d\d)/(\d{4})", (l.get("DATE_DEBUT") or "").strip())
        if m and f"{m[3]}-{m[2]}-{m[1]}" >= DEPUIS:
            yield f"{m[3]}-{m[2]}-{m[1]}", l

def nb(l, champ, d=4):
    try:
        return round(float(l[champ].replace(",", ".").replace(" ", "")), d)
    except (KeyError, AttributeError, ValueError):
        return None

def main():
    T = {}
    for d, l in lire("Option_Base.csv"):
        g = T.setdefault(d, {"b": {}, "ab": {}, "ah": {}, "at": {}})
        k, p, a = nb(l, "P_SOUSCRITE", 0), nb(l, "PART_VARIABLE_TTC"), nb(l, "PART_FIXE_TTC", 2)
        if k and p and a:
            g["b"][str(int(k))], g["ab"][str(int(k))] = p, a
    for d, l in lire("Option_HPHC.csv"):
        k, a = nb(l, "P_SOUSCRITE", 0), nb(l, "PART_FIXE_TTC", 2)
        if d in T and k and a:
            T[d].update(hp=nb(l, "PART_VARIABLE_HP_TTC"), hc=nb(l, "PART_VARIABLE_HC_TTC"), hh=nb(l, "PART_VARIABLE_HP_HT"))
            T[d]["ah"][str(int(k))] = a
    for d, l in lire("Option_Tempo.csv"):
        k, a = nb(l, "P_SOUSCRITE", 0), nb(l, "PART_FIXE_TTC", 2)
        t = [nb(l, f"PART_VARIABLE_{h}{c}_TTC") for c in ("Bleu", "Blanc", "Rouge") for h in ("HC", "HP")]
        if d in T and k and a and all(t):
            T[d]["t"], T[d]["at"][str(int(k))] = t, a
    def bon(g):
        h = [g.get("hp"), g.get("hc"), g.get("hh"), g["b"].get("6"), g["ah"].get("6"), g["ab"].get("6")]
        return all(h) and 0.03 < h[1] < h[0] < 0.6 and h[1] < h[3] < h[0] and 60 < h[4] < 600 and 60 < h[5] < 600
    T = {d: g for d, g in sorted(T.items()) if bon(g)}
    ancien = json.load(open("trv.json", encoding="utf-8"))["trv"] if os.path.exists("trv.json") else {}
    if len(T) < 3 or (ancien and max(T) < max(ancien)):
        sys.exit(f"Fichiers incomplets ({len(T)} grilles) : trv.json n'est pas modifié.")
    T = dict(sorted({**ancien, **T}.items()))
    src = "Source : Commission de régulation de l'énergie (cre.fr), historique des tarifs réglementés de vente d'électricité, résidentiel."
    corps = ",\n".join(f'"{d}":{json.dumps(g, separators=(",", ":"))}' for d, g in T.items())
    with open("trv.json", "w", encoding="utf-8") as f:
        f.write(f'{{"src":{json.dumps(src, ensure_ascii=False)},"trv":{{\n{corps}\n}}}}\n')
    print(f"{len(T)} grilles, dernière : {max(T)}")

if __name__ == "__main__":
    main()
