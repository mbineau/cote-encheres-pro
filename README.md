# Enchères Auto Pro — Extensions & Calculateurs Gratuits (Alcopa Auction & Interenchères)

**Estimez la vraie valeur d'une voiture aux enchères en 10 secondes** : cote occasion multi-sources, lecture automatique du Contrôle Technique PDF (coûts Garage Pro vs DIY), calcul exact des frais TTC (Alcopa 14,40 % / Interenchères Judiciaire 14,28 % vs Volontaire), alertes moteurs à risque et plafond d'enchère marteau.

Site officiel : **https://mbineau.github.io/cote-encheres-pro/**

---

## Installer gratuitement sur Chrome, Edge & Brave

- **Alcopa Cote (`v2.4.0`)** — [Installer sur le Chrome Web Store](https://chromewebstore.google.com/detail/mlamofagacifmgneconlpbaffkcfhhjm)
- **Interenchères Cote (`v1.1.0`)** — [Installer sur le Chrome Web Store](https://chromewebstore.google.com/detail/apgkmepocdjngagpkhhhkedlfpaegceg)
- **Firefox Add-ons (AMO)** : packages soumis (`v2.4.0` & `v1.1.0`, en cours de validation Mozilla).

> 100 % traitement local dans le navigateur — aucune donnée de recherche, favori ou historique n'est revendu ni envoyé sur un serveur tiers.

---

## Outils & Guides Gratuits en Ligne (2026)

| Outil / Guide | Description | Lien direct |
| :--- | :--- | :--- |
| **Calculateur Frais Alcopa Auction** | Commission 14,40 % TTC (min. 360 €), dossier Cirano (225 € / 140 €), Live (+45 €) et Web Flash frais inclus | [Calculer vos frais Alcopa](https://mbineau.github.io/cote-encheres-pro/calculateur-frais-alcopa.html) |
| **Calculateur Frais Interenchères** | Vente Judiciaire (14,28 % TTC réglementé) vs Volontaire, Interenchères Live (+72 € TTC) et dossier étude | [Calculer vos frais Interenchères](https://mbineau.github.io/cote-encheres-pro/calculateur-frais-interencheres.html) |
| **Simulateur Enchère Maximale VO** | Inverse les frais TTC, travaux CT, transport et marge cible pour calculer le plafond marteau exact | [Simuler votre enchère max](https://mbineau.github.io/cote-encheres-pro/simulateur-enchere-max.html) |
| **Guide : Acheter sur Alcopa Auction** | Méthode complète, 7 pièges classiques à éviter et checklist express en 60 secondes | [Lire le guide Alcopa](https://mbineau.github.io/cote-encheres-pro/guide-acheter-voiture-alcopa.html) |
| **Judiciaire (14,28 %) vs Volontaire** | Comparateur instantané des frais TTC, exclusion vices cachés (art. 1649) et risques | [Comparer les 2 régimes](https://mbineau.github.io/cote-encheres-pro/frais-encheres-judiciaire-volontaire.html) |
| **Alcopa vs Interenchères vs VPAuto vs BCAuto** | Tableau comparatif 2026 des 4 grandes plateformes d'enchères auto en France | [Voir le comparatif](https://mbineau.github.io/cote-encheres-pro/comparatif-encheres-auto-france.html) |
| **Carte Grise Voiture aux Enchères (ANTS)** | Bordereau d'adjudication, levée de gage judiciaire et achat sans Contrôle Technique | [Consulter la checklist ANTS](https://mbineau.github.io/cote-encheres-pro/carte-grise-voiture-encheres.html) |
| **Barème Contrôle Technique 2026** | Les 16 défaillances majeures/critiques fréquentes chiffrées en tarif Garage Pro vs Pièces DIY | [Ouvrir le barème CT](https://mbineau.github.io/cote-encheres-pro/guide-controle-technique-encheres.html) |
| **Moteurs à éviter aux enchères** | PureTech 1.2, 1.2 TCe, 1.5 BlueHDi, 1.6 THP, 1.0 EcoBoost, BMW N47, Ingenium, BMP6/ETG6 | [Consulter la liste moteurs](https://mbineau.github.io/cote-encheres-pro/moteurs-a-eviter-encheres.html) |

---

## Structure technique du dépôt

- `docs/` : site vitrine GitHub Pages, calculateurs interactifs et guides SEO (zéro cookie, analytics respectueux).
- `build_packages.py` : packager multi-navigateurs (Chrome + Firefox) vers `dist/`.
- `monitor.py` : suivi automatique de disponibilité des pages, stores et métriques.
- `store-assets/` : fiches Chrome Web Store, Firefox AMO, Edge Add-ons et kit acquisition.
