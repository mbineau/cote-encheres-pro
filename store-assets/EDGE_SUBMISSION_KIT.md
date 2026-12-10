# Pack Soumission Microsoft Edge Add-ons (Gratuit — 5 min)

Les 2 ZIPs Chrome MV3 sont **100 % compatibles Microsoft Edge Add-ons** sans aucune modification de code. Beaucoup de marchands VO et garages utilisent Edge sous Windows : c'est un canal d'acquisition gratuit supplémentaire.

- **Portail Microsoft Partner Center (gratuit)** : https://partner.microsoft.com/dashboard/microsoftedge/overview

---

## Extension 1 — Alcopa Cote (`v2.4.0`)

- **ZIP à uploader** : `C:\Users\Illeste\.gemini\antigravity\scratch\cote-encheres-pro\dist\alcopa-cote-chrome-v2.4.0.zip`
- **Nom** : `Alcopa Cote — Estimation marché occasion & Frais`
- **Résumé court (<= 132 car.)** : `Estimez la cote occasion, les frais réels Alcopa (14,4 % + Cirano) et le Contrôle Technique PDF directement sur chaque fiche lot.`
- **Catégorie** : `Shopping` (ou `Productivity`)
- **Site Web / Support** : `https://mbineau.github.io/cote-encheres-pro/`
- **Politique de confidentialité** : `https://mbineau.github.io/cote-encheres-pro/privacy.html`
- **Notes pour le reviewer** :
  > Extension 100 % locale pour les acheteurs de véhicules sur alcopa-auction.fr. Aucun compte requis pour la version gratuite (5 estimations/jour, badges moteurs et Crit'Air illimités). La lecture des annonces comparables publiques (AutoScout24, L'Argus, ParuVendu) et la lecture locale du PDF Contrôle Technique s'exécutent uniquement à l'ouverture d'une fiche véhicule sur Alcopa. Aucune donnée personnelle n'est transmise hors vérification optionnelle d'une clé de licence Polar.sh.

---

## Extension 2 — Interenchères Cote (`v1.1.0`)

- **ZIP à uploader** : `C:\Users\Illeste\.gemini\antigravity\scratch\cote-encheres-pro\dist\interencheres-cote-chrome-v1.1.0.zip`
- **Nom** : `Interenchères Cote — Cote occasion, Frais & CT`
- **Résumé court (<= 132 car.)** : `Calculez la cote occasion, les frais judiciaires (14,28 %) ou volontaires et le devis CT PDF sur chaque lot Interenchères.`
- **Catégorie** : `Shopping` (ou `Productivity`)
- **Site Web / Support** : `https://mbineau.github.io/cote-encheres-pro/`
- **Politique de confidentialité** : `https://mbineau.github.io/cote-encheres-pro/privacy.html`
- **Notes pour le reviewer** :
  > Extension 100 % locale pour les acheteurs de véhicules sur interencheres.com. Version gratuite sans compte (5 estimations/jour, calcul frais judiciaires/volontaires + badges moteurs illimités). Aucune donnée utilisateur collectée ; la seule requête API optionnelle est la validation de clé de licence Polar.sh si l'utilisateur active le mode Pro.

---

## Après validation Edge
Dès que les 2 URLs Edge Add-ons sont publiques, ajoute-les dans `docs/index.html` et `monitor.py` (`STORE_TARGETS`) pour activer le suivi automatique Edge dans Command Hub.
