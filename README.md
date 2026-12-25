# Linky-Teleinfo

Tableau de bord **mobile (iPhone)** pour comprendre sa consommation d'électricité et de gaz, ce qu'elle coûte et comment faire des économies. Les données électriques viennent de la Téléinfo (TIC) du compteur Linky, stockée dans InfluxDB 1.x.

## Accès à l'application

L'application est publiée par **GitHub Pages** : **https://mikl10.github.io/Linky-Teleinfo/**. Chaque mise à jour de la branche `main` est en ligne en une à deux minutes. Il n'y a rien à copier sur le NAS.

La page ne contient aucune donnée. C'est le navigateur qui interroge InfluxDB sur `https://192.168.10.10:8443`, en direct sur le réseau local ou via le VPN. Hors de ce réseau, la page s'ouvre mais reste vide.

Fichiers : `index.html` (l'application complète, avec Chart.js 4.4.7 intégré, licence MIT), `manifest.json` et les icônes `apple-touch-icon.png`, `icon-192.png`, `icon-512.png`.

La version installée s'affiche dans **⚙︎ Réglages → À propos**.

## Organisation

| Onglet | Contenu |
|---|---|
| **Accueil** | Coût du jour toutes énergies (électricité mesurée, gaz estimé), électricité comparée à l'habitude (moyenne 7 jours) ou à hier, puissance en direct et prochaines heures creuses, fin de mois estimée (électricité + gaz), hier, recharge du soir, gaz sur 12 mois, couleur Tempo (contrat Tempo uniquement). |
| **Électricité** | Coût (24 h, 7 jours, 30 jours, 12 mois), abonnement compris, puis mensualités, prochaine facture expliquée ligne par ligne, **Prix et offres**, part d'heures creuses et seuil de rentabilité ; détail, puissance, mois et année, compteur à déplier. **Habitudes et économies** : journée et semaine types, veille, saisons, puissance souscrite, pistes, gestes. |
| **Gaz** | Même ordre : 12 derniers mois comparés à l'année précédente (€ ou kWh), mensualités, prochaine facture, **Prix et offres**, dernier relevé et saisie. À déplier : tous les mois avec températures et événements, année par année, relevés et statistiques. |
| **Prix et offres** | La même page pour les deux énergies : mon offre et son écart avec le tarif réglementé ou le prix repère, mes prix par date, offres classées selon votre consommation (toutes ou à prix fixe), ajout de vos propres offres. En plus, comparaison des options pour l'électricité et prix depuis 2020 pour le gaz. |
| **Tesla** | Recharge de ce soir (créneau, coût, abonnement suffisant ou non), trajets sur 7 jours, 30 jours ou 12 mois. Avec un module Bluetooth (M5Stack NanoC6) : batterie, charge en cours, journal des recharges, pneus, et boutons trappe / pistolet / charge par Home Assistant. À déplier : coût annuel, autonomie par nuit, meilleure option, puissance souscrite. |
| **⚙︎ Réglages** | Rubriques Électricité, Gaz, Véhicule électrique, Serveur et données, Assistant IA, À propos. |

Les réglages sont **synchronisés dans InfluxDB** (tableau `app_settings`) et retrouvés automatiquement sur tous les appareils. Le mot de passe InfluxDB n'est jamais synchronisé, et la clé de l'assistant IA seulement si l'option est cochée.

L'**assistant IA** (bouton jaune) répond aux questions sur les graphiques, les coûts et les tarifs. Il se configure dans ⚙︎ › Assistant IA (Google Gemini gratuit, Groq, OpenRouter ou Ollama).

L'affichage suit le mode **clair ou sombre** de l'iPhone.

## Accès en HTTPS sur le réseau local (Synology)

En `https`, Safari n'affiche plus l'avertissement de connexion non sécurisée, et l'icône de l'écran d'accueil s'ouvre sans délai.

| Élément | Réglage |
|---|---|
| Page | Web Station → portail du **Serveur par défaut**, basé sur le port, **HTTPS 8444** → `https://192.168.10.10:8444/teleinfo/index.html` |
| InfluxDB | Portail de connexion → Proxy inversé : **HTTPS \*:8443 → HTTP localhost:8086** |
| Certificat | Sécurité → Certificat : certificat `192.168.10.10` signé par l'autorité « Linky maison CA », attribué aux ports 8443 et 8444 |
| iPhone / Mac | Profil « Linky maison CA » installé, avec la **confiance totale** activée (Réglages → Général → Informations → Réglages des certificats) |

Quand la page est ouverte en `https` (GitHub Pages ou NAS), elle interroge InfluxDB sur `https://192.168.10.10:8443`.

### Renouveler le certificat du NAS (avant le 12/03/2029)

Utilisez la **même** autorité, pour ne rien réinstaller sur l'iPhone. Lancez en root, dans le dossier où se trouvent `ca.crt` et `ca.key` :
```sh
cd /volume1/docker/certs-linky
openssl req -new -newkey rsa:2048 -nodes -sha256 -subj "/CN=192.168.10.10" -keyout nas.key -out nas.csr
openssl x509 -req -in nas.csr -CA ca.crt -CAkey ca.key -CAcreateserial -sha256 -days 825 -extfile nas.cnf -out nas.crt
```
Ensuite, dans DSM, remplacez le certificat `192.168.10.10` par les nouveaux `nas.key` et `nas.crt`, avec `ca.crt` comme certificat intermédiaire.

## Données attendues (measurement `mqtt_consumer`)

- Index (Wh) : `TIC_BASE`, ou `TIC_HCHC` / `TIC_HCHP`, ou Tempo `TIC_BBRHCJB`, `TIC_BBRHPJB`, `TIC_BBRHCJW`, `TIC_BBRHPJW`, `TIC_BBRHCJR`, `TIC_BBRHPJR`.
- `TIC_PAPP` (VA), `TIC_ISOUSC` (A), et si disponibles `TIC_IINST` (A), `TIC_ADPS` (dépassements), `TIC_PTEC` (période en cours).

Configuration Telegraf conseillée, qui ne garde que les champs utiles et conserve `TIC_PTEC` :
```toml
[[inputs.mqtt_consumer]]
  servers = ["tcp://127.0.0.1:1883"]
  topics = ["tele/+/SENSOR"]
  data_format = "json"
  json_string_fields = ["TIC_PTEC"]
  fieldpass = ["TIC_PAPP", "TIC_IINST", "TIC_ISOUSC", "TIC_ADPS", "TIC_PTEC",
               "TIC_BASE", "TIC_HCHC", "TIC_HCHP", "TIC_BBR*"]
```
Côté Tasmota, la fréquence d'envoi se règle avec `TelePeriod`, par exemple `TelePeriod 30`.

## Prix

Par défaut, la page utilise le **tarif réglementé EDF TTC**, pour les kWh et les abonnements de 3 à 36 kVA. La puissance souscrite est lue sur le compteur.

La **remise** (par exemple −10 % chez TotalEnergies) s'applique au prix **hors taxes** du kWh. L'accise de 30,62 €/MWh et la TVA de 20 % ne sont pas remisées : −10 % HT fait environ −8 % TTC. La remise ne concerne que l'offre actuelle ; les autres options du comparateur sont au tarif plein. Tous les montants affichés sont TTC.

**Prix par date.** Chaque consommation est comptée au prix en vigueur ce jour-là. La liste se trouve dans « Prix et offres » › « Mes prix », pour l'électricité comme pour le gaz :

- quand le tarif réglementé change, ou le prix repère pour un contrat de gaz qui le suit, l'accueil propose le nouveau prix avec son effet sur l'année : « Valider » ou « Ne pas prendre en compte » (un prix refusé peut être repris plus tard) ;
- un prix se saisit aussi à la main, avec sa date de début et, si besoin, sa date de fin ;
- chaque prix se modifie et se supprime.

`trv.json` contient les grilles du tarif réglementé par date d'effet (Base, Heures creuses, Tempo, abonnements). La tâche GitHub le met à jour avec les données de la CRE, publiées parfois quelques semaines après le changement. Sans ce fichier, la page utilise la grille du 1er août 2026 (`TRV0` dans `index.html`).

Source : [Commission de régulation de l'énergie](https://www.cre.fr/), historique des tarifs réglementés de vente d'électricité, résidentiel.

## Heures creuses

Les plages sont **détectées automatiquement** une fois par jour : à partir du champ `TIC_PTEC` s'il couvre les 14 derniers jours, sinon de l'évolution des index HC et HP. Les plages d'hiver (nov.→mars) et d'été (avr.→oct.) sont distinctes. Une saisie manuelle met la détection en pause ; « Détecter maintenant » la réactive.

## Données enregistrées sur l'appareil

Les réglages, le cache des données et les relevés de gaz restent sur l'appareil (`localStorage`). Chaque adresse et chaque appareil a les siens : Safari et l'icône de l'écran d'accueil ne les partagent pas. Pour le gaz, les boutons « Copier mes données » et « Coller des données » permettent de les transférer.

## Offres d'électricité

`offres.json` contient les offres d'électricité des particuliers (réseau Enedis, prix TTC). Une tâche GitHub (`.github/workflows/offres.yml`) le met à jour chaque semaine ; l'accueil affiche un message quand une offre coûte au moins 10 € de moins par an que la vôtre. Dans Réglages › Électricité, « Rechercher mon offre » remplit les prix de votre contrat à partir de cette liste. La comparaison se fait sur votre appareil : aucune donnée de consommation n'est envoyée.

Source : comparateur d'offres du Médiateur national de l'énergie (energie-info.fr), relevé hebdomadaire publié par Boncourant sur [data.gouv.fr](https://www.data.gouv.fr/datasets/6b01ea35f8ef12cde1145907), Licence Ouverte 2.0.

## Mensualités et factures

Dans la carte « Mensualités » de l'électricité et du gaz, « + Prélèvement » ajoute une mensualité ou une facture à part (régularisation, ancien fournisseur). Le calendrier complet peut aussi se coller dans les réglages. Une facture à part avec sa période fixe le début de la période suivante : cette consommation n'est pas comptée deux fois. Pour le gaz, le relevé du compteur peut être saisi en même temps ; en électricité, l'index vient du Linky.

## Prix du gaz

`gaz.json` contient le prix repère mensuel du gaz (logement chauffé au gaz, zone GRDF). La même tâche GitHub le met à jour. Il sert à l'historique, à la comparaison avec votre prix, à la proposition du nouveau prix chaque mois et aux offres calculées à partir du prix repère. Il n'existe pas de liste publique et réutilisable des offres de gaz : les autres offres se saisissent à la main, avec leur date.

Source : [Commission de régulation de l'énergie](https://www.cre.fr/documents/open-data/construction-du-prix-repere-de-vente-de-gaz-de-la-cre.html).
