# Guide d'administration — Entr'AideS

> **Version** : 1.0 — Novembre 2026  
> **Pour** : Administrateurs du site Entr'AideS  
> **Accès** : `https://votre-domaine.fr/admin` (protégé par identifiants)

---

## 1. Connexion à l'administration

### Identifiants par défaut
- **Utilisateur** : `admin` (variable `ADMIN_USERNAME`)
- **Mot de passe** : `changeme` (variable `ADMIN_PASSWORD`)

> ⚠️ **IMPORTANT** : Changez ces identifiants en production via les variables d'environnement !

### Variables d'environnement à configurer
```bash
# .env ou variables d'environnement du serveur
SECRET_KEY="votre-cle-secrete-longue-et-aleatoire"
ADMIN_USERNAME="votre-admin"
ADMIN_PASSWORD="votre-mot-de-passe-securise"
```

---

## 2. Tableau de bord

À la connexion, vous voyez :
- **Nombre d'axes d'action** (fixes, non modifiables via l'admin)
- **Nombre d'actions détaillées** (modifiables)
- **Nombre de témoignages** (modifiables)
- **Liens rapides** vers la gestion

---

## 3. Gestion des actions

### Liste des actions (`/admin/actions`)
- Tableau avec : ID, Titre, Type, Statut, Date, Porteur, Année
- Boutons **Modifier** / **Supprimer** par action
- Bouton **Nouvelle action** en haut à droite

### Créer une action (`/admin/actions/new`)
Champs obligatoires (*) :
- **Titre*** : Titre public de l'action
- **Date*** : Format `YYYY-MM-DD` (ex: `2026-09-22`)
- **Date d'affichage** : Format libre pour le public (ex: `22 septembre 2026`)
- **Année*** : Année pour le filtre (ex: `2026`)
- **Type*** : `evenement` | `projet` | `atelier` | `intervention` | `sensibilisation`
- **Statut*** : `a_venir` | `en_cours` | `realisee` | `archivee`
- **Porteur*** : `EntraideS` (défaut) ou nom organisme (ex: `Action Santé`)
- **Lieu** : Lieu physique (optionnel)
- **Partenaires** : Noms séparés par des virgules (ex: `USSAP, CEMÉA`)
- **Images** : Chemins relatifs vers `static/` séparés par des virgules
- **Tags** : Mots-clés pour filtrage, séparés par des virgules
- **Description courte*** : Visible dans la grille (~200 car.)
- **Description longue** : Pour future page détail (optionnel)

### Modifier une action
Même formulaire, pré-rempli. Cliquer "Enregistrer" pour sauvegarder.

### Supprimer une action
Bouton "Supprimer" dans la liste → confirmation → suppression immédiate.

---

## 4. Gestion des témoignages

### Liste (`/admin/temoignages`)
- Tableau : ID, Auteur, Contexte, Date, Aperçu du texte
- Modifier / Supprimer

### Créer un témoignage (`/admin/temoignages/new`)
- **Auteur*** : Prénom Nom
- **Contexte*** : Ex: `Pair-aidant`, `Participant`, `Partenaire institutionnel`
- **Date*** : Format `YYYY-MM-DD`
- **Témoignage*** : Texte complet (plusieurs paragraphes possibles)

---

## 5. Structure des données (JSON)

### `database/actions.json`
```json
{
  "axes_action": [...],           // 8 axes fixes, non modifiables via admin
  "actions": [                    // Actions gérables via admin
    {
      "id": 1,
      "titre": "...",
      "date": "2026-09-22",
      "date_affichage": "22 septembre 2026",
      "description_courte": "...",
      "description_longue": "...",
      "type": "evenement",
      "statut": "realisee",
      "porteur": "EntraideS",
      "lieu": "USSAP / CEMÉA",
      "partenaires": ["USSAP", "CEMÉA"],
      "images": ["assets/images/actions/photo.jpg"],
      "documents": [...],
      "annee": 2026,
      "tags": ["sensibilisation", "pair-aidance"]
    }
  ],
  "prochaines_actions": [...],    // Auto-géré côté front via statut "a_venir"
  "meta": {
    "created_at": "2026-11-28",
    "updated_at": "2026-11-29T14:30:00"
  }
}
```

### `database/temoignages.json`
```json
{
  "temoignages": [
    {
      "id": 1,
      "auteur": "Marie D.",
      "contexte": "Pair-aidante",
      "texte": "Depuis que j'ai rejoint...",
      "date": "2026-10-15"
    }
  ]
}
```

---

## 6. Workflow de déploiement

### Après modifications dans l'admin
1. Les fichiers JSON sont mis à jour **immédiatement** sur le serveur
2. Le site public reflète les changements **sans redémarrage** (rechargement page)
3. **Committez les changements** pour l'historique et la sauvegarde :

```bash
cd /chemin/vers/Entr-AideS
git add database/actions.json database/temoignages.json
git commit -m "Admin: mise à jour actions/témoignages - [description]"
git push origin main
```

### Déploiement production (si auto-deploy configuré)
- Push sur `main` → déploiement automatique (selon votre hébergeur)
- Sinon : pull sur le serveur + redémarrage du service Flask

---

## 7. API Admin (pour intégrations futures)

Toutes les routes nécessitent l'authentification Basic Auth.

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/admin/actions` | Liste complète (axes + actions + prochaines) |
| POST | `/api/admin/actions` | Créer action (JSON body) |
| PATCH | `/api/admin/actions/:id` | Modifier action (JSON body partiel) |
| DELETE | `/api/admin/actions/:id` | Supprimer action |

Exemple création via curl :
```bash
curl -u admin:motdepasse -X POST https://votre-domaine.fr/api/admin/actions \
  -H "Content-Type: application/json" \
  -d '{"titre":"Nouvel atelier","date":"2026-12-01","type":"atelier","statut":"a_venir",...}'
```

---

## 8. Bonnes pratiques

### Pour les actions
- **Statut** : Utilisez `a_venir` pour les événements futurs, `realisee` pour le passé
- **Porteur** : Mettez `EntraideS` seulement si l'asso est porteuse ; sinon nom de l'organisme
- **Tags** : Utilisez des mots-clés cohérents pour le filtrage (voir tags existants)
- **Images** : Placez les fichiers dans `static/assets/images/actions/` avant de référencer

### Pour les témoignages
- Variez les contextes (pair-aidant, participant, partenaire, professionnel)
- Gardez des textes authentiques, pas trop longs (200-400 mots)
- Datez-les pour la crédibilité

### Sécurité
- Changez `ADMIN_PASSWORD` en production (min 12 caractères, unique)
- Utilisez HTTPS en production (Let's Encrypt)
- Limitez l'accès `/admin` par IP si possible (pare-feu / reverse proxy)
- Sauvegardez `database/` régulièrement (git + exports)

---

## 9. Dépannage

| Problème | Solution |
|----------|----------|
| "Authentification requise" en boucle | Vérifiez `ADMIN_USERNAME` / `ADMIN_PASSWORD` dans l'env |
| Modifications non visibles | Videz le cache navigateur (Ctrl+F5) ; vérifiez JSON valide |
| Erreur 500 après édition | Vérifiez la syntaxe JSON dans `database/actions.json` |
| Images non affichées | Vérifiez chemin : `assets/images/actions/nom.jpg` (depuis `static/`) |

---

## 10. Contacts utiles

- **Développeur** : [votre contact]
- **Hébergement** : [votre provider]
- **Domaine** : [registrar]
- **Formspree** : [votre formulaire ID]
- **HelloAsso** : `helloasso.com/associations/entraides`

---

*Document généré automatiquement — Mettez à jour après chaque changement d'architecture.*