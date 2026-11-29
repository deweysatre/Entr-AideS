# Entr'AideS — Conformité Cahier des Charges

> **État** : Analyse complète (novembre 2026) — Base pour suivi des travaux restants

---

## ✅ DÉJÀ CONFORME

| Point                       | Détail                                                                                      | État |
| --------------------------- | ------------------------------------------------------------------------------------------- | ---- |
| Arborescence complète       | 9 pages correspondant aux rubriques demandées                                               | ✅   |
| Identité visuelle           | Logo, signature "PAIR-AIDANCE • PARTAGE • POUVOIR D'AGIR", palette CSS (bleu, turquoise, vert, jaune) | ✅   |
| Responsive                  | CSS Grid/Flexbox + media queries (1275px, 975px, 600px)                                     | ✅   |
| Accessibilité base          | Skip links, ARIA labels, structure H1-H3, `alt` images, focus visible, contrastes           | ✅   |
| RGPD / Mentions légales     | Page complète : éditeur, hébergement, politique confidentialité, cookies, droits, accessibilité | ✅   |
| Formulaire contact          | Formspree, champs requis, checkbox RGPD, sujets typés, `novalidate`                         | ✅   |
| HelloAsso                   | Liens vers `helloasso.com/associations/entraides` (adhesion, don, partenariat)              | ✅   |
| API Actions (JSON)          | `database/actions.json` + endpoint unifié `/api/actions` + rendu dynamique `actions.html`                        | ✅   |
| Navigation cohérente        | Header identique, lien actif `aria-current="page"`                                          | ✅   |
| Scroll-reveal               | Animations progressives via `IntersectionObserver`                                          | ✅   |
| SEO base                    | `meta description`, titres uniques, URLs lisibles, `lang="fr"`                              | ✅   |
| Sécurité formulaires        | Formspree (honeypot), HTTPS en prod, pas de trackers                                        | ✅   |

---

## ❌ MANQUANT / À MODIFIER

### 1. Page Accueil — CTA manquants (P1) ✅ **FAIT**
| Cahier des charges | Actuel |
| ------------------ | ------ |
| 4 accès immédiats : Comprendre / Nos actions / Nous rejoindre / **Nous soutenir** | 4 boutons : "Comprendre la pair-aidance", "Nos actions", "Nous rejoindre", "Nous soutenir" |
| Mention "caractère d'intérêt général" formulation juridique | Présent : "Entr'AideS est une association **d'intérêt général** habilitée à délivrer des reçus fiscaux" + lien vers `rejoindre.html#soutenir` |
| **Action** | ✅ Terminé (commit 1751c30) |

### 2. Page Pair-Aidance — Témoignages (P1) ✅ **FAIT**
- Cahier : "Possibilité d'intégrer des témoignages courts de pairs-aidants, participants ou partenaires"
- Actuel : Section témoignages avec 4 cartes (Marie, Thomas, Sophie, Karim) dans `pair_aidance.html`
- Source : `database/temoignages.json` chargé dynamiquement via `main.py`
- **Action** : ✅ Terminé (commit à venir)

### 3. Page Actions — Schéma données incomplet (P0) ✅ **FAIT**
| Champ requis | Cahier des charges | Actuel JSON (v2.0) |
| ------------ | ------------------ | ------------------ |
| Partenaires par action | "partenaires" | ✅ `partenaires: []` |
| Photos par action | "photos" | ✅ `images: []` |
| Document/affiche associé | "document/affiche associé" | ✅ `documents: []` |
| Distinction porteur | "ne pas attribuer à Entr'AideS les actions portées uniquement par Action Santé" | ✅ `porteur` + note si ≠ Entr'AideS |
| Type action | "evenement \| projet \| atelier \| intervention \| sensibilisation" | ✅ `type` enum |
| Statut | "a_venir \| en_cours \| realisee \| archivee" | ✅ `statut` enum |
| Tags | Mots-clés pour filtrage | ✅ `tags: []` |
| **Action** | ✅ Terminé : `database/actions.json` v2.0 déployé, API unifiée `/api/actions`, filtres JS (type, statut, année), grille actions détaillées |

### 4. Page Actualités — Système "à venir → réalisé" (P0) ✅ **FAIT**
- Cahier : "Système simple permettant de passer ensuite une action de « à venir » vers « actions réalisées » sans recréer toute la page"
- Actuel : API `/api/actualites` + `database/actualites.json` avec champ `statut: "a_venir" \| "en_cours" \| "realisee" \| "archivee"` + admin CRUD complet
- **Action** : ✅ Terminé (commit 8a62544) - Rendu dynamique via API, filtres statut côté front, admin pour créer/modifier/supprimer

### 5. Page Association — Compléments (P1) ❌ **NON FAIT**
| Élément | Actuel | Action |
| ------- | ------ | ------ |
| Histoire complète (dates clés, genèse) | Partielle (seule création 2022 mentionnée) | Développer section |
| Membres/pairs-aidants opt-in | Bureau + honneur seulement | Ajouter section "Membres & pairs-aidants" |
| Photo bureau collective | Placeholders vides (`div.bureau-photo` avec `aria-hidden="true"`) | Intégrer vraie photo + `alt` |

### 6. Page Rejoindre/Soutenir — Juridique (P1) 🟡 **PARTIELLEMENT FAIT**
- ✅ "66% particuliers / 60% entreprises" + conditions (plafonds, reçus) présent
- ✅ Mention "Association d'intérêt général" + "habilitée à délivrer des reçus fiscaux" présente
- ❌ Article CGI (ex: art. 200 et 238 bis CGI) non référencé explicitement
- **Action** : Ajouter référence article CGI exact

### 7. Page Partenaires — Logos réels (P1) ❌ **NON FAIT**
- Placeholders `.partner-logo` vides (`div.partner-logo` avec `aria-hidden="true"`)
- 12 partenaires listés sans logos visuels
- **Action** : Intégrer logos fournis par l'asso + `alt` descriptifs + accords diffusion

### 8. Page Contact — Téléphone (P1) ❌ **NON FAIT**
- Cahier : "Téléphone si souhaité"
- Actuel : Aucun numéro de téléphone dans `contact.html`
- **Action** : Ajouter si fourni par l'association

### 9. Administration / Mises à jour — Point 5 cahier (P2) ✅ **FAIT**
| Besoin | Actuel | Solution recommandée |
| ------ | ------ | -------------------- |
| Interface admin simple (modifier actualités, actions, textes, photos) | ✅ Interface Flask `/admin` protégée par Basic Auth | Interface Flask Blueprint (actions, témoignages, CRUD complet) |
| Notice prise en main | ✅ `ADMIN_GUIDE.md` créé | Documentation complète : connexions, CRUD, workflow déploiement, API, bonnes pratiques |

### 10. Hébergement / Domaine — Point 6 cahier (P2) ❌ **NON FAIT**
| Besoin | Actuel | Action |
| ------ | ------ | ------ |
| Domaine + hébergement au nom asso | Non défini | Documenter procédure + coûts annuels |
| Accès complets à la fin | Non documenté | Créer `ACCES_RECAPITULATIF.md` |

### 11. Référencement / Sécurité — Point 7 cahier (P2) ❌ **NON FAIT**
| Besoin | Actuel | Action |
| ------ | ------ | ------ |
| SEO : `og:` / `twitter:` tags, `sitemap.xml`, `robots.txt` | Meta de base seulement (pas de `og:`, pas de `sitemap.xml`, pas de `robots.txt`) | Ajouter meta sociales + générer sitemap |
| HTTPS | Local seulement | Let's Encrypt en prod |
| Sauvegardes régulières | ❌ | Stratégie git + DB (export JSON) |

### 12. Éléments à fournir par l'asso — Point 8 ⏳ **EN ATTENTE ASSO**
| Élément | Statut |
| ------- | ------ |
| Logo validé + charte | `logo.png` présent, à valider |
| Photo bureau collective | ❌ Placeholders |
| Photos actions + autorisations | 2 images seulement (`action-groupe.jpg`, `flyer.jpeg`, `palette-couleurs.png`) |
| Liste actions validée | ✅ Dans JSON (relecture nécessaire) |
| Textes présentation/témoignages | Partiels |
| Logos partenaires + accords | ❌ À collecter |
| Lien HelloAsso + RS | ✅ Présents |

### 13. Accessibilité — Points techniques RGAA (P3) ❌ **NON FAIT**
| Point | Actuel | Action |
| ----- | ------ | ------ |
| Déclaration accessibilité | "Non audité formellement" (dans `mentions-legales.html`) | Audit RGAA simplifié ou mention "en cours" |
| Fil d'Ariane / Plan de site | ❌ | Ajouter breadcrumb + `plan-site.html` |
| Navigation clavier complète | À tester | Test tabulation, focus, pièges clavier |
| Zoom 200% sans perte | Responsive OK | Test manuel requis |
| Formulaires `aria-describedby` | `label for=` seulement (pas d'`aria-describedby`) | Ajouter aides contextuelles |

---

## Schéma de données étendu proposé (v2.0)

### `database/actions.json` — Nouvelle structure

```json
{
  "axes_action": [
    // 8 axes existants (inchangés)
  ],
  "actions": [
    {
      "id": 1,
      "titre": "Journée d'échanges Pair-Aidance",
      "date": "2026-09-22",
      "date_affichage": "22 septembre 2026",
      "description_courte": "Échanges riches avec professionnels et personnes concernées",
      "description_longue": "Description détaillée pour la page détail...",
      "type": "evenement",
      "statut": "realisee",
      "porteur": "EntraideS",
      "lieu": "USSAP / CEMÉA",
      "partenaires": ["USSAP", "CEMÉA"],
      "images": [
        "assets/images/actions/journee-echanges-2026-1.jpg",
        "assets/images/actions/journee-echanges-2026-2.jpg"
      ],
      "documents": [
        {
          "titre": "Affiche Journée Échanges 2026",
          "url": "assets/docs/affiche-journee-echanges-2026.pdf",
          "type": "pdf",
          "taille": "2.4 Mo"
        }
      ],
      "annee": 2026,
      "tags": ["sensibilisation", "pair-aidance", "professionnels"]
    }
  ],
  "meta": {
    "created_at": "2026-11-28",
    "updated_at": "2026-11-28",
    "version": "2.0"
  }
}
```

### Endpoints API unifiés (à implémenter dans `main.py`)

| Endpoint | Paramètres | Usage |
| -------- | ---------- | ----- |
| `GET /api/actions` | `?statut=realisee&annee=2026&type=evenement` | Filtres combinés (toutes données) |
| `GET /api/actions?statut=a_venir` | - | Page Actualités |
| `GET /api/actions/:id` | - | Détail action (future page) |
| `POST /api/actions` | Body JSON (protégé) | Admin création |
| `PATCH /api/actions/:id` | Body JSON (protégé) | Admin MAJ (ex: `statut: "a_venir" → "realisee"`) |
| `DELETE /api/actions/:id` | (protégé) | Admin suppression |

> **Note** : Les anciens sous-endpoints `/api/actions/axes`, `/api/actions/timeline`, `/api/actions/prochaines` ont été supprimés. Toutes les données sont maintenant servies via le seul endpoint `/api/actions` (retourne `axes_action`, `timeline`, `prochaines_actions`, `meta`).

---

## Liste priorisée des modifications

| Priorité | Fichier(s) | Description | Estimation | État |
| -------- | ---------- | ----------- | ---------- | ---- |
| **P0** | `database/actions.json` | Étendre schéma v2.0 : `partenaires`, `images`, `documents`, `porteur`, `statut`, `type`, `tags` | 30 min | ✅ |
| **P0** | `static/actions.html` | Adapter rendu pour nouveaux champs + filtres par type/année/statut | 1h | ✅ |
| **P0** | `static/actualites.html` | Rendre dynamique via API + bouton "basculer en réalisé" (JS simple) | 1h | ✅ |
| **P1** | `static/index.html` | Ajouter 2 CTA manquants + mention intérêt général | 30 min | ✅ |
| **P1** | `static/pair-aidance.html` | Ajouter section témoignages (structure JSON + rendu) | 1h | ✅ |
| **P1** | `static/association.html` | Remplacer placeholders photos + ajouter section membres opt-in | 45 min | ❌ |
| **P1** | `static/partenaires.html` | Intégrer vrais logos + `alt` text | 45 min | ❌ |
| **P1** | `static/contact.html` | Ajouter téléphone si fourni | 15 min | ❌ |
| **P1** | `static/rejoindre.html` | Vérifier formulation juridique fiscale (article CGI) | 30 min | 🟡 Partiel |
| **P2** | Admin CMS | Interface Flask `/admin` avec Basic Auth (actions, témoignages, CRUD) | 2-4h | ✅ |
| **P2** | `ADMIN_GUIDE.md` | Notice prise en main (éditer JSON, déployer, workflow) | 1h | ✅ |
| **P2** | `ACCES_RECAPITULATIF.md` | Récapitulatif accès (domaine, hébergement, repo, APIs, Formspree) | 30 min | ❌ |
| **P2** | SEO | `sitemap.xml`, `robots.txt`, meta `og:`/`twitter:` sur chaque page | 30 min | ❌ |
| **P3** | Accessibilité | Audit RGAA simplifié + déclaration mise à jour | 2h | ❌ |
| **P3** | Tests | Checklist navigation clavier, zoom 200%, lecteurs d'écran (NVDA/VoiceOver) | 1h | ❌ |

**Total estimé P0+P1** : ~6h30  
**Total estimé P2** : ~4h  
**Total estimé P3** : ~3h  

**✅ Déjà fait (hors liste ci-dessus)** : API REST + rendu dynamique `actions.html`, navigation, scroll-reveal, RGPD, Formspree, HelloAsso, responsive, identité visuelle, arborescence complète

---

## Recommandation architecture admin

- **TinaCMS** (recommandé) : gratuit, git-based, interface visuelle, pas de backend à maintenir
- **Alternative Flask** : Blueprint `/admin` protégé par `flask-httpauth` (user/pass dans `.env`), formulaires pour actions/textes, sauvegarde directe dans JSON

---

## Checklist validation finale (avant livraison)

### ✅ DÉJÀ VALIDÉ
- [x] API REST `/api/actions` unifiée fonctionnelle + `database/actions.json` v2.0
- [x] Rendu dynamique `actions.html` (axes, grille actions détaillées avec filtres type/statut/année, timeline, prochaines actions)
- [x] Navigation cohérente + `aria-current="page"`
- [x] Scroll-reveal animations (IntersectionObserver)
- [x] RGPD / Mentions légales complètes
- [x] Formulaire contact Formspree + checkbox RGPD
- [x] HelloAsso links (adhesion, don, partenariat)
- [x] Responsive CSS Grid/Flexbox (1275px, 975px, 600px)
- [x] Identité visuelle (logo, signature, palette CSS)
- [x] Arborescence 9 pages complète
- [x] SEO base (meta description, titres, URLs, lang=fr)
- [x] Sécurité formulaires (Formspree honeypot, pas de trackers)
- [x] Interface admin `/admin` (Basic Auth, CRUD actions/témoignages/actualités) + `ADMIN_GUIDE.md`
- [x] API `/api/actualites` + `database/actualites.json` + rendu dynamique `actualites.html` (filtres statut)

### ❌ À FAIRE
- [x] Schéma JSON v2.0 déployé + API filtrantes
- [x] `actions.html` : filtres année/type/statut fonctionnels
- [x] `actualites.html` : dynamique + bouton basculement statut
- [x] `index.html` : 4 CTA + mention intérêt général
- [x] `pair-aidance.html` : section témoignages
- [ ] `association.html` : photo bureau + section membres
- [ ] `partenaires.html` : logos réels + alt
- [ ] `rejoindre.html` : formulation fiscale vérifiée (article CGI)
- [ ] `contact.html` : téléphone si fourni
- [x] Admin CMS configuré + `ADMIN_GUIDE.md` remis
- [ ] `ACCES_RECAPITULATIF.md` remis (domaine, hébergement, repo, APIs, Formspree, HelloAsso)
- [ ] SEO : `sitemap.xml`, `robots.txt`, meta `og:`/`twitter:`
- [ ] HTTPS prod + sauvegardes documentées
- [ ] Accessibilité : audit RGAA + déclaration mise à jour
- [ ] Tests : clavier, zoom 200%, NVDA/VoiceOver
- [ ] Recette association : validation contenus, photos, textes