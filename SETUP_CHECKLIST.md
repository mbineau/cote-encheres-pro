# Checklist de Mise en Ligne

Tout le code (Freemium/Pro, API Polar.sh, Chrome MV3 Service Worker, Firefox MV3, 4 ZIPs validés, landing page GitHub Pages, RGPD, CGV, fiches stores et scripts de prospection) **et la billetterie Polar.sh** sont maintenant en production.

## 1. Polar.sh — Configuré & En Ligne ✓
- **Organisation** : `MBI` (`2f6d1950-99ff-4007-81e7-6a4e82e48ac5`)
- **Benefit License Keys** (`EAP`, limite `2` appareils + gestion client activée) : `b6f9c96d-dfbd-4f34-bd84-dfef63ca05c7`
- **3 Produits + Checkout Links actifs** :
  - **Pro Mensuel (29 €/mois)** : https://buy.polar.sh/polar_cl_8j8R3nQUZl7iDtEwSiD3VRX8RGNcXHIQEbteE1lD8aP
  - **Pro Annuel (249 €/an)** : https://buy.polar.sh/polar_cl_est1pLpWRMGpPlNbdIAIQfxWvycs5RTinUSc64e8Ykt
  - **Pass Fondateur (79 € à vie)** : https://buy.polar.sh/polar_cl_RERhGJwoPXuvmpwK55cAxZ6SXgrHh9oRYCfch36J5R2

**Actions de sécurité / versement à vérifier sur Polar.sh (2 min)** :
1. **Révoque le token d'accès temporaire** utilisé pour la configuration dans Polar (`Settings → Tokens`).
2. Vérifie que ton compte bancaire **Stripe Connect Express** (`Finance → Account` dans Polar) est bien vérifié pour recevoir les virements.

## 2. Soumettre les 4 ZIPs sur les stores (15 minutes)
1. **Firefox Add-ons (AMO — gratuit)** : https://addons.mozilla.org/developers/
   - Upload `dist/alcopa-cote-firefox-v2.4.0.zip` et `dist/interencheres-cote-firefox-v1.1.0.zip`
   - Copie les textes et justifications de `store-assets/STORE_LISTINGS.md`.
2. **Chrome Web Store (5 $ une seule fois)** : https://chrome.google.com/webstore/devconsole
   - Upload `dist/alcopa-cote-chrome-v2.4.0.zip` et `dist/interencheres-cote-chrome-v1.1.0.zip`
   - Politique de confidentialité : `https://mbineau.github.io/cote-encheres-pro/privacy.html`

## 3. Décrocher les 4 premiers clients (>= 116 €/mois)
1. Dès que les liens stores sont actifs (ou en pré-vente avec le Pass Fondateur), envoie **20 messages** depuis `store-assets/OUTREACH_KIT.md` à des marchands VO / négociants auto sur LinkedIn / Leboncoin Pro / groupes Facebook Enchères Auto.
2. Publie le post communauté sur `r/voiture` et 2 groupes Facebook VO.
