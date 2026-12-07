# Linky-Teleinfo

Tableau de bord **mobile (iPhone)** pour comprendre sa consommation électrique, ce qu'elle coûte et comment faire des économies, à partir des données Téléinfo (TIC) du compteur Linky stockées dans InfluxDB 1.x.

Un seul fichier : `index.html` (Chart.js chargé depuis un CDN).

## Onglets

| Onglet | Contenu |
|---|---|
| **Accueil** | Puissance instantanée + jauge vs puissance souscrite, coût par heure « à ce rythme », couleur Tempo du jour et du lendemain, aujourd'hui / hier / mois en kWh et €, comparaisons (vs hier, vs mois dernier), projection fin de mois (avec budget), coût annuel estimé, graphe heure par heure (aujourd'hui vs hier). |
| **Historique** | 24 h, 7 j, 30 j, 12 mois en kWh ou en €, ventilés HC/HP/Tempo, comparaison avec la période précédente, courbe de puissance avec la puissance souscrite. |
| **Comprendre** | Journée type, consommation de veille (talon) et son coût annuel, répartition de la facture par période, prix moyen réellement payé, semaine type, mois par mois et part saisonnière (chauffage), dimensionnement de la puissance souscrite. |
| **Économies** | Comparateur Base / HP-HC / Tempo calculé heure par heure sur **votre** consommation réelle (30 j, 90 j, 12 mois), pistes d'économies personnalisées chiffrées en €/an, gestes utiles. |
| **Réglages** | Prix, remise, abonnements, plages HC (détection automatique et vérification), budget, connexion InfluxDB, diagnostic. |

## Données attendues (measurement `mqtt_consumer` par défaut)

- Index (Wh) : `TIC_BASE`, ou `TIC_HCHC` / `TIC_HCHP`, ou Tempo `TIC_BBRHCJB`, `TIC_BBRHPJB`, `TIC_BBRHCJW`, `TIC_BBRHPJW`, `TIC_BBRHCJR`, `TIC_BBRHPJR`
- `TIC_PAPP` (VA), `TIC_ISOUSC` (A), et si disponible `TIC_PTEC`

## Installation sur iPhone

1. Servir `index.html` (et les icônes) depuis le réseau local, par exemple sur le serveur qui héberge InfluxDB : `python3 -m http.server 8080`.
2. Autoriser CORS sur InfluxDB (`[http] access-control-allow-origin = "*"` ou via un reverse proxy).
3. Dans Safari, ouvrir `http://IP:8080/`, puis **Partager → Sur l'écran d'accueil** : l'application s'ouvre alors en plein écran.

> ⚠️ GitHub Pages sert la page en **https** : le navigateur y bloque les appels vers un InfluxDB en `http://192.168.x.x` (contenu mixte). Il faut donc servir la page en local (ou mettre InfluxDB derrière un proxy https).

Les réglages (prix, abonnements, identifiants InfluxDB) sont enregistrés dans le navigateur (`localStorage`) et ne quittent pas l'appareil. Les réglages de l'ancienne version sont repris automatiquement.

## Conseils pour des résultats justes

- Renseignez les **3 abonnements** (Base, HP/HC, Tempo) : sans eux, le comparateur sous-estime le coût des options HC et Tempo.
- Utilisez la période **12 mois** du comparateur : sur 30 jours, la saison fausse le résultat (Tempo est pénalisé en hiver).
