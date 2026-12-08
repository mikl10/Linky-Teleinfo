# Linky-Teleinfo

Tableau de bord **mobile (iPhone)** pour comprendre sa consommation électrique, ce qu'elle coûte et comment faire des économies, à partir des données Téléinfo (TIC) du compteur Linky stockées dans InfluxDB 1.x.

Un seul fichier : `index.html` (Chart.js 4.4.7, licence MIT, est intégré dans le fichier).

## Onglets

| Onglet | Contenu |
|---|---|
| **Accueil** | Puissance instantanée + jauge vs puissance souscrite, coût par heure « à ce rythme », couleur Tempo du jour et du lendemain, aujourd'hui / hier / mois en kWh et €, comparaisons (vs hier, vs mois dernier), projection fin de mois (avec budget), coût annuel estimé, graphe heure par heure (aujourd'hui vs hier). |
| **Historique** | 24 h, 7 j, 30 j, 12 mois en kWh ou en €, ventilés HC/HP/Tempo, comparaison avec la période précédente, courbe de puissance avec la puissance souscrite. |
| **Comprendre** | Journée type, consommation de veille (talon) et son coût annuel, répartition de la facture par période, prix moyen réellement payé, semaine type, mois par mois et part saisonnière (chauffage), dimensionnement de la puissance souscrite. |
| **Économies** | Comparateur Base / HP-HC / Tempo calculé heure par heure sur **votre** consommation réelle (30 j, 90 j, 12 mois), pistes d'économies personnalisées chiffrées en €/an, gestes utiles. |
| **Réglages** | Prix, remise, abonnements, plages HC (détection automatique et vérification), budget, connexion InfluxDB, diagnostic. |

## Assistant IA

Le bouton rond jaune en bas à droite ouvre un assistant pour poser des questions sur vos graphiques, vos coûts et vos tarifs.
À chaque question, un résumé de vos données (consommations, coûts, prix, heures creuses, comparatif, recharge Tesla) est envoyé au service choisi, sans identifiant ni mot de passe.

Configuration : **Réglages → Assistant IA**.
- **Google Gemini (gratuit)** : créez une clé sur aistudio.google.com, collez-la, puis « Tester ». Si le modèle par défaut n'existe plus, utilisez « Lister les modèles ».
- **Groq** ou **OpenRouter** (modèles `:free`) : même principe.
- **Ollama** : 100 % local, il faut une machine assez puissante sur le réseau et `OLLAMA_ORIGINS=*`.

Les offres gratuites peuvent utiliser les échanges pour entraîner leurs modèles.

## Recharge de véhicule électrique

Dans l'onglet Économies, pour un véhicule électrique (km/an, consommation, courant de charge, rendement) :
- le coût annuel et le coût aux 100 km de la recharge selon l'option tarifaire ;
- la meilleure option tarifaire une fois la voiture comptée ;
- une recharge de nuit dans une fenêtre réglable (début, par défaut au début des heures creuses de nuit, et durée max, par défaut 5 h) : coût calculé selon la part réellement en heures creuses ;
- un test nuit par nuit, sur la puissance de la maison pendant cette fenêtre (30 dernières nuits), qui indique si l'abonnement tient la charge à 8, 10, 13 ou 16 A.

Pour rafraîchir, tirez la page vers le bas ou touchez ↻.

## Rapidité

La page s'affiche immédiatement avec les dernières données gardées sur le téléphone (cache local). Elle ne redemande ensuite à InfluxDB que les dernières heures.

## Message Safari « Cette connexion n'est pas sécurisée »

Safari l'affiche pour les pages en `http`. Deux solutions :
- le désactiver dans Réglages → Apps → Safari (option d'avertissement de connexion non sécurisée, selon la version d'iOS) ;
- servir la page **et** InfluxDB en https derrière un même reverse proxy (Caddy, nginx, ou `tailscale serve`, qui fournit un certificat valide).

## Accès en HTTPS avec Tailscale (recommandé)

Cette méthode supprime l'avertissement Safari et l'écran noir à l'ouverture depuis l'écran d'accueil. La page devient aussi accessible hors de chez vous.

1. Installez Tailscale sur le NAS (Centre de paquets) et sur l'iPhone, avec le même compte.
2. Dans la console Tailscale, onglet **DNS**, activez **MagicDNS** et **HTTPS Certificates**.
3. Dans le Planificateur de tâches du NAS, créez une tâche déclenchée au démarrage, utilisateur root :
   ```sh
   TS=/var/packages/Tailscale/target/bin/tailscale
   $TS serve --bg --https=443 http://127.0.0.1:80
   $TS serve --bg --https=8443 http://127.0.0.1:8086
   ```
4. Ouvrez `https://<nom-du-nas>.<tailnet>.ts.net/teleinfo/index.html`. La page utilise alors automatiquement `https://<même nom>:8443` pour InfluxDB.

## Page en HTTPS : relais `influx.php`

Quand la page est ouverte en `https`, elle interroge InfluxDB par le fichier `influx.php` posé à côté d'elle, sur la même adresse. Il n'y a donc qu'un seul port et un seul certificat. Ce relais est en lecture seule : il n'accepte que les requêtes SELECT et SHOW. Il faut que le PHP soit activé pour le serveur par défaut dans Web Station.

## Données attendues (measurement `mqtt_consumer` par défaut)

- Index (Wh) : `TIC_BASE`, ou `TIC_HCHC` / `TIC_HCHP`, ou Tempo `TIC_BBRHCJB`, `TIC_BBRHPJB`, `TIC_BBRHCJW`, `TIC_BBRHPJW`, `TIC_BBRHCJR`, `TIC_BBRHPJR`
- `TIC_PAPP` (VA), `TIC_ISOUSC` (A), et si disponibles `TIC_IINST` (A), `TIC_ADPS` (dépassements de puissance), `TIC_PTEC`

## Installation sur iPhone

1. Servir `index.html` (et les icônes) depuis le réseau local, par exemple sur le serveur qui héberge InfluxDB : `python3 -m http.server 8080`.
2. Autoriser CORS sur InfluxDB (`[http] access-control-allow-origin = "*"` ou via un reverse proxy).
3. Dans Safari, ouvrir `http://IP:8080/`, puis **Partager → Sur l'écran d'accueil** : l'application s'ouvre alors en plein écran.

> ⚠️ GitHub Pages sert la page en **https** : le navigateur y bloque les appels vers un InfluxDB en `http://192.168.x.x` (contenu mixte). Il faut donc servir la page en local (ou mettre InfluxDB derrière un proxy https).

Les réglages (prix, abonnements, identifiants InfluxDB) sont enregistrés dans le navigateur (`localStorage`) et ne quittent pas l'appareil. Les réglages de l'ancienne version sont repris automatiquement.

## Prix et abonnements

Par défaut, la page utilise la grille **Tarif Bleu EDF réglementé TTC au 1er août 2026** (prix du kWh et abonnements Base, HP/HC et Tempo de 3 à 36 kVA). La puissance souscrite est lue sur le compteur (`TIC_ISOUSC`) ou choisie à la main.

Une **remise en %** s'applique sur ce tarif, par exemple une offre à −10 % sur le tarif réglementé, au choix sur les kWh seuls ou sur les kWh et l'abonnement. Le mode « Mes propres prix » permet de saisir d'autres prix.

> L'abonnement Tempo 24 kVA est interpolé, car il n'a pas été trouvé dans les sources. Mettez à jour la constante `TRV` dans `index.html` à chaque évolution du tarif réglementé (en général le 1er février et le 1er août).

## Heures creuses

Les plages sont **détectées automatiquement**, une fois par jour, à partir du compteur : champ `PTEC` s'il est stocké, sinon l'évolution des index HC et HP (`TIC_HCHC`/`TIC_HCHP` ou `TIC_BBRHCJ*`/`TIC_BBRHPJ*`).
- **HP/HC** : depuis la réforme Enedis, les plages peuvent différer entre l'hiver (nov.→mars) et l'été (avr.→oct.). Les deux saisons sont détectées : la saison en cours sur les 14 derniers jours, l'autre sur la dernière saison passée.
- **Tempo** : les plages sont détectées elles aussi, au lieu d'être fixées à 22h–6h.
- Quand les index du compteur existent, les calculs utilisent la répartition réelle HC/HP mesurée, sans passer par les plages.
- Une saisie manuelle met la détection automatique en pause. Le bouton « Détecter maintenant » la réactive.

## Conseils pour des résultats justes

- En mode « Mes propres prix », renseignez les **3 abonnements** : sans eux, le comparateur sous-estime le coût des options HC et Tempo.
- Utilisez la période **12 mois** du comparateur : sur 30 jours, la saison fausse le résultat (Tempo est pénalisé en hiver).
