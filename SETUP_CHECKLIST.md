# Checklist de Mise en Ligne (Les 3 seules actions humaines requises)

Tout le code (Freemium/Pro, API Polar.sh, Chrome MV3 Service Worker, Firefox MV3, 4 ZIPs validés, landing page GitHub Pages, RGPD, CGV, fiches stores et scripts de prospection) est déjà prêt.

## 1. Activer le paiement Polar.sh (10 minutes)
1. Crée un compte sur **https://polar.sh** (Merchant of Record actif, plan Starter à **0 €/mois**, accepte les particuliers en France avec virements via Stripe Connect Express, gère TVA mondiale + factures + clés de licence sans backend).
2. Crée un **Benefit License Keys** (`Catalog → Benefits → New Benefit → License Keys`) avec le préfixe `EAP` et une limite d'activations à `2` appareils/navigateurs.
3. Crée **3 produits** et attache ce Benefit License Key à chacun :
   - **Pro Mensuel** : `29 € / month` (abonnement mensuel)
   - **Pro Annuel** : `249 € / year` (abonnement annuel)
   - **Pass Fondateur** : `79 €` (paiement unique)
4. Crée **3 Checkout Links** (`Catalog → Checkout Links`, un par produit) et récupère ton **Organization ID** (`Settings → Identifiers`).
5. Envoie les **3 URLs de Checkout Links + ton Organization ID** à ton agent :
   - Il les injectera dans `docs/app.js` et `src/shared/license.js` (Alcopa + Interenchères), reconstruira les 4 ZIPs et redéploiera GitHub Pages.

## 2. Soumettre les 4 ZIPs sur les stores (15 minutes)
1. **Firefox Add-ons (AMO — gratuit)** : https://addons.mozilla.org/developers/
   - Upload `dist/alcopa-cote-firefox-v2.4.0.zip` et `dist/interencheres-cote-firefox-v1.1.0.zip`
   - Copie les textes et justifications de `store-assets/STORE_LISTINGS.md`.
2. **Chrome Web Store (5 $ une seule fois)** : https://chrome.google.com/webstore/devconsole
   - Upload `dist/alcopa-cote-chrome-v2.4.0.zip` et `dist/interencheres-cote-chrome-v1.1.0.zip`
   - Politique de confidentialité : `https://mbineau.github.io/cote-encheres-pro/privacy.html`

## 3. Décrocher les 4 premiers clients (>= 116 €/mois)
1. Dès que les liens stores & checkout sont actifs, envoie **20 messages** depuis `store-assets/OUTREACH_KIT.md` à des marchands VO / négociants auto sur LinkedIn / Leboncoin Pro / groupes Facebook Enchères Auto.
2. Publie le post communauté sur `r/voiture` et 2 groupes Facebook VO.
