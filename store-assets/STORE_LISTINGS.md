# Kit de Soumission Stores — Firefox Add-ons (AMO) & Chrome Web Store

URL Site & Support : `https://mbineau.github.io/cote-encheres-pro/`  
URL Politique de Confidentialité : `https://mbineau.github.io/cote-encheres-pro/privacy.html`

---

## 1. Alcopa Cote (`alcopa-cote-firefox-v2.4.0.zip` & `alcopa-cote-chrome-v2.4.0.zip`)

- **Nom (45 car. max)** : `Alcopa Cote — Cote occasion & Frais`
- **Résumé court (132 car. max)** : `Estimez en direct la cote occasion, les frais réels, la fiabilité moteur et le CT PDF sur Alcopa Auction.`
- **Catégorie** : Productivité / Shopping (AMO: *Shopping* / CWS: *Shopping* ou *Productivity*)
- **Description détaillée** :
  ```text
  Alcopa Cote affiche directement sur chaque page catalogue et chaque fiche véhicule d'alcopa-auction.fr :

  • Cote marché normalisée en temps réel (AutoScout24.fr, L'Argus Occasion, ParuVendu + synchronisation en 1 clic de vos onglets Leboncoin & La Centrale).
  • Calcul exact du coût réel TTC (Frais inclus Web Flash vs Frais en sus 14,40 % min. 360 €, garantie Cirano, frais Live).
  • Calcul inverse de l'enchère maximale conseillée selon votre marge cible.
  • Alertes instantanées de vigilance moteur (1.2 PureTech, 1.2 TCe, 1.5 BlueHDi, 1.6 THP, 1.0 EcoBoost, BMW N47, Ingenium, BMP6/ETG6) + vignette Crit'Air.
  • Lecture automatique du PDF Contrôle Technique avec estimation des réparations (tarif Pro vs DIY) et détection d'anomalie kilométrique.
  • Suivi de lots favoris, notes personnelles et export CSV Excel/Sheets.

  Version Gratuite : badges instantanés illimités, 5 estimations par jour, 3 favoris.
  Version Pro (clé de licence unique valable aussi sur Interenchères Cote) : estimations illimitées, lecture auto CT PDF, sync Leboncoin/La Centrale, pastilles catalogue et export CSV.
  ```
- **Justifications des permissions (Chrome Web Store / AMO Review)** :
  - `storage` : sauvegarde locale des réglages utilisateur, favoris, notes de lots, cache des estimations (30 min) et état de licence local. Aucune donnée n'est envoyée sur un serveur tiers d'analytics.
  - `https://www.alcopa-auction.fr/*` : injection du panneau d'estimation et des badges sur les fiches et catalogues Alcopa.
  - `https://www.autoscout24.fr/*`, `https://occasion.largus.fr/*`, `https://www.paruvendu.fr/*` : récupération directe des annonces comparables publiques pour calculer la cote marché médiane.
  - `https://www.leboncoin.fr/*`, `https://www.lacentrale.fr/*` : script passif activé uniquement lorsque l'utilisateur ouvre un lien de comparaison généré par l'extension pour synchroniser les prix visibles.
  - `https://s3.eu-west-3.amazonaws.com/*` : téléchargement direct du PDF de Contrôle Technique du lot consulté (fonctionnalité Pro).
  - `https://api.lemonsqueezy.com/*` : validation de la clé de licence Pro saisie par l'utilisateur.

---

## 2. Interenchères Cote (`interencheres-cote-firefox-v1.1.0.zip` & `interencheres-cote-chrome-v1.1.0.zip`)

- **Nom (45 car. max)** : `Interenchères Cote — Cote, Frais & CT`
- **Résumé court (132 car. max)** : `Cote occasion multi-sources, frais judiciaires/volontaires, lecture CT PDF et enchère max sur Interenchères.`
- **Catégorie** : Shopping / Productivity
- **Description détaillée** :
  ```text
  Interenchères Cote analyse automatiquement les véhicules sur interencheres.com/vehicules :

  • Cote occasion multi-sources (AutoScout24.fr, L'Argus, ParuVendu + sync 1 clic Leboncoin & La Centrale) avec filtrage strict modèle/carrosserie et normalisation km/âge.
  • Barème exact des frais : détection automatique Judiciaire (14,28 % TTC) vs Volontaire (taux de l'étude) + frais Live (+72 € TTC) + frais de dossier.
  • Calcul inverse de l'enchère marteau maximale conseillée + simulateur en direct.
  • Lecture automatique du Contrôle Technique PDF (docs.prod-indb.io) avec chiffrage Pro vs DIY et alerte kilométrage.
  • Alertes critiques (NON ROULANT, BATTERIE HS, SANS CARTE GRISE, moteurs sensibles) et pastilles vert/orange/rouge sur les ventes.
  • Favoris, notes par lot et export CSV.

  1 seule licence Enchères Auto Pro débloque Interenchères Cote ET Alcopa Cote sur Firefox et Chrome.
  ```
- **Justifications des permissions (Chrome Web Store / AMO Review)** :
  - `storage` : stockage local des réglages, favoris, notes et licence.
  - `https://www.interencheres.com/*` : injection du widget et des pastilles sur les fiches et listes véhicules Interenchères.
  - `https://www.autoscout24.fr/*`, `https://occasion.largus.fr/*`, `https://www.paruvendu.fr/*` : recherche d'annonces comparables publiques.
  - `https://www.leboncoin.fr/*`, `https://www.lacentrale.fr/*` : synchronisation passive sur l'onglet ouvert par l'utilisateur.
  - `https://docs.prod-indb.io/*` : lecture du PDF de Contrôle Technique joint au lot Interenchères (fonctionnalité Pro).
  - `https://api.lemonsqueezy.com/*` : activation et validation de la clé de licence Pro.
