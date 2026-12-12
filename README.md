# Site JB Applis Gabon

Adresse : https://ngomajeanbaptiste-boop.github.io/

Page d'accueil qui présente les applications. **Tous les liens du site ouvrent les versions démo** (données fictives) :

| Appli | Démo | Où est la démo |
|---|---|---|
| Dépôt de Boissons | /demos/depot-boissons/ | ce dépôt |
| ImmoGestion Gabon | /demos/immogestion/ | ce dépôt |
| Caisse Épicerie | /Caisse-/demo/ | dépôt `Caisse-` |
| BarMaster Gabon | /barmaster/demo/ | dépôt `barmaster` |

Les vraies applis (avec les vraies données, qui restent sur les appareils) gardent leurs adresses et ne sont pas présentées sur le site.

## Ajouter une appli
Dans `index.html`, partie RÉGLAGES : copier un bloc de la liste `APPLIS` et indiquer l'adresse de sa démo.

## Mettre à jour les démos ImmoGestion et Dépôt après une mise à jour des applis
`python3 tools/make_demos.py ../immogestion-gabon/index.html ../depot-boissons/index.html`
Chaque démo enregistre ses données sous d'autres noms (`immodemo_…`, `depot_demo_v1`) : elle ne peut ni lire ni modifier les données de la vraie appli.
