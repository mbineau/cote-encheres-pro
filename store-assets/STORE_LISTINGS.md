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
  Alcopa Cote aide les acheteurs et marchands automobiles à évaluer chaque véhicule directement sur alcopa-auction.fr.

  Fonctionnalités principales :
  • Cote marché normalisée en temps réel à partir d'annonces comparables françaises, avec synchronisation optionnelle de vos onglets de recherche.
  • Calcul exact du coût réel TTC selon le barème applicable (ventes frais inclus ou frais en sus, option de garantie et frais de vente en ligne).
  • Calcul inverse de l'enchère maximale conseillée en fonction de votre marge cible.
  • Alertes de vigilance fiabilité sur les motorisations et boîtes connues à risque, avec indication de la vignette Crit'Air.
  • Lecture automatique du Contrôle Technique PDF avec estimation des travaux (tarif atelier ou fait soi-même) et contrôle de cohérence kilométrique.
  • Suivi de lots favoris, prise de notes par véhicule et export CSV pour tableur.

  Offre Freemium :
  • Version Gratuite : alertes de vigilance illimitées, 5 estimations par jour et 3 favoris.
  • Version Pro : estimations illimitées, lecture automatique du CT PDF, synchronisation des onglets de recherche, indicateurs sur le catalogue et export CSV. Une clé de licence unique fonctionne également sur l'extension compagnon Interenchères Cote.
  ```
- **Justifications des permissions (Chrome Web Store / AMO Review)** :
  - `storage` : sauvegarde locale des réglages utilisateur, favoris, notes de lots, cache des estimations (30 min) et état de licence local. Aucune donnée n'est envoyée sur un serveur tiers d'analytics.
  - `https://www.alcopa-auction.fr/*` : injection du panneau d'estimation et des badges sur les fiches et catalogues Alcopa.
  - `https://www.autoscout24.fr/*`, `https://occasion.largus.fr/*`, `https://www.paruvendu.fr/*` : récupération directe des annonces comparables publiques pour calculer la cote marché médiane.
  - `https://www.leboncoin.fr/*`, `https://www.lacentrale.fr/*` : script passif activé uniquement lorsque l'utilisateur ouvre un lien de comparaison généré par l'extension pour synchroniser les prix visibles.
  - `https://s3.eu-west-3.amazonaws.com/*` : téléchargement direct du PDF de Contrôle Technique du lot consulté (fonctionnalité Pro).
  - `https://api.polar.sh/*` : validation de la clé de licence Pro saisie par l'utilisateur.

---

## 2. Interenchères Cote (`interencheres-cote-firefox-v1.1.0.zip` & `interencheres-cote-chrome-v1.1.0.zip`)

- **Nom (45 car. max)** : `Interenchères Cote — Cote, Frais & CT`
- **Résumé court (132 car. max)** : `Cote occasion multi-sources, frais judiciaires/volontaires, lecture CT PDF et enchère max sur Interenchères.`
- **Catégorie** : Shopping / Productivity
- **Description détaillée** :
  ```text
  Interenchères Cote accompagne les acheteurs et professionnels sur les fiches véhicules du site interencheres.com.

  Fonctionnalités principales :
  • Estimation de la cote occasion en temps réel à partir d'annonces comparables françaises avec filtrage modèle/carrosserie et ajustement selon le kilométrage et l'âge.
  • Calcul exact des frais selon le régime détecté automatiquement (vente judiciaire ou vente volontaire, frais de vente en ligne et frais de dossier).
  • Calcul inverse de l'enchère marteau maximale conseillée avec simulateur interactif.
  • Lecture automatique du Contrôle Technique PDF avec estimation des réparations et vérification de l'historique kilométrique.
  • Alertes sur les points critiques de la fiche (véhicule non roulant, batterie défaillante, absence de carte grise ou motorisation sensible) et repères visuels sur les listes.
  • Sauvegarde de lots favoris, notes personnelles et export CSV.

  Une seule licence Enchères Auto Pro débloque Interenchères Cote et Alcopa Cote sur Firefox et Chrome.
  ```
- **Justifications des permissions (Chrome Web Store / AMO Review)** :
  - `storage` : stockage local des réglages, favoris, notes et licence.
  - `https://www.interencheres.com/*` : injection du widget et des pastilles sur les fiches et listes véhicules Interenchères.
  - `https://www.autoscout24.fr/*`, `https://occasion.largus.fr/*`, `https://www.paruvendu.fr/*` : recherche d'annonces comparables publiques.
  - `https://www.leboncoin.fr/*`, `https://www.lacentrale.fr/*` : synchronisation passive sur l'onglet ouvert par l'utilisateur.
  - `https://docs.prod-indb.io/*` : lecture du PDF de Contrôle Technique joint au lot Interenchères (fonctionnalité Pro).
  - `https://api.polar.sh/*` : activation et validation de la clé de licence Pro.
