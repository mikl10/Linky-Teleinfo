#!/usr/bin/env python3
"""Met à jour offres.json : offres d'électricité des particuliers (réseau Enedis), prix TTC.

Source : comparateur d'offres du Médiateur national de l'énergie (energie-info.fr),
relevé hebdomadaire publié par Boncourant sur data.gouv.fr, Licence Ouverte 2.0.
Rien n'est écrit si le fichier reçu paraît incomplet ou incohérent.
"""
import csv, io, json, re, sys, urllib.request

URL = "https://boncourant.fr/data/offres-fourniture-electricite/offres-particuliers.csv"
KVA = {"3", "6", "9", "12", "15", "18", "24", "30", "36"}
EXCLUS = re.compile(r"PHOTOVOLTA|MYLIGHT", re.I)  # réservées aux logements équipés de panneaux solaires

def nombre(v):
    return float(v) if v else None

def joli(nom):
    nom = re.sub(r"\s+", " ", nom).strip()
    return nom[:1].upper() + nom[1:].lower() if nom.isupper() else nom

def lire(texte):
    lignes = [r for r in csv.DictReader(io.StringIO(texte)) if r["reseau"] == "enedis" and r["puissance_kva"] in KVA]
    maj, offres, vus = max(r["date_releve"] for r in lignes), [], set()
    for r in lignes:
        if r["date_releve"] != maj or EXCLUS.search(r["offre"]):
            continue
        abo, base = nombre(r["abonnement_mensuel_ttc_eur"]), nombre(r["prix_kwh_base_ttc_eur"])
        hp, hc = nombre(r["prix_kwh_hp_ttc_eur"]), nombre(r["prix_kwh_hc_ttc_eur"])
        o = {"f": r["fournisseur"].strip(), "n": joli(r["offre"]), "k": int(r["puissance_kva"])}
        # une offre sans prix simple (week-end, saisons, voiture électrique…) n'est pas comparable ici
        if r["option"] == "base" and base:
            o.update(o="BASE", p=base)
        elif r["option"] == "hp_hc" and hp and hc:
            o.update(o="HCHP", hp=hp, hc=hc)
        else:
            continue
        if not abo or not all(0.05 < x < 0.8 for x in (base, hp, hc) if x) or not 5 < abo < 150:
            continue
        o["a"] = round(abo * 12, 2)
        if re.search(r"fixe|plenifix", r["offre"], re.I):
            o["e"] = "fixe"
            ans = re.search(r"(\d)\s*ANS?\b", r["offre"], re.I)
            if ans:
                o["d"] = int(ans.group(1)) * 12
        cle = json.dumps(o, sort_keys=True)
        if cle not in vus:
            vus.add(cle)
            offres.append(o)
    return maj, offres

def main():
    source = sys.argv[1] if len(sys.argv) > 1 else None
    if source:
        texte = open(source, encoding="utf-8").read()
    else:
        with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Linky-Teleinfo/1.0"}), timeout=90) as rep:
            texte = rep.read().decode("utf-8")
    maj, offres = lire(texte)
    six = [o for o in offres if o["k"] == 6]
    if len(six) < 20 or len({o["f"] for o in six}) < 6:
        sys.exit(f"Relevé incomplet ({len(six)} offres en 6 kVA) : offres.json n'est pas modifié.")
    j, m, a = maj[8:], maj[5:7], maj[:4]
    src = f"Source : comparateur d'offres du Médiateur national de l'énergie (energie-info.fr), relevé du {j}/{m}/{a}, publié par Boncourant (Licence Ouverte 2.0)."
    corps = ",\n".join(json.dumps(o, ensure_ascii=False, separators=(",", ":")) for o in offres)
    with open("offres.json", "w", encoding="utf-8") as f:
        f.write(f'{{"maj":"{maj}","src":{json.dumps(src, ensure_ascii=False)},"elec":[\n{corps}\n]}}\n')
    print(f"{len(offres)} offres, relevé du {maj}")

if __name__ == "__main__":
    main()
