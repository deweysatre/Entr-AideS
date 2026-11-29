# Entr'AideS — Site Web Association de Pair-Aidance

Site vitrine de l'association **Entr'AideS** (Pair-Aidance), conçu pour être simple, accessible, visuel et maintenable par l'association elle-même.

---

## 🎯 Objectif

Un site humain et vivant qui montre la Pair-Aidance en action, conforme au cahier des charges de l'association (identité visuelle, arborescence, accessibilité, administration simple).

---

## 🚀 Démarrage rapide

```bash
# 1. Installer dépendances
pip install flask

# 2. Lancer le serveur de développement
python main.py
# → http://127.0.0.1:5000
```

### Tester l'API actions

```bash
curl http://127.0.0.1:5000/api/actions/axes | jq .
curl http://127.0.0.1:5000/api/actions/timeline | jq .
curl http://127.0.0.1:5000/api/actions/prochaines | jq .
```

---

## 📁 Structure du projet

```
Entr-AideS/
├── main.py                      # Serveur Flask + API REST
├── database/
│   └── actions.json             # Base de données actions (JSON)
├── static/                      # Site statique (déployable tel quel)
│   ├── index.html               # Accueil
│   ├── pair-aidance.html        # La pair-aidance, c'est quoi ?
│   ├── actions.html             # Nos actions (dynamique via API)
│   ├── actualites.html          # Actualités / Actions à venir
│   ├── association.html         # Qui sommes-nous ?
│   ├── rejoindre.html           # Nous rejoindre / Nous soutenir
│   ├── partenaires.html         # Partenaires
│   ├── contact.html             # Contact + formulaire (Formspree)
│   ├── mentions-legales.html    # Mentions légales + RGPD + Accessibilité
│   └── assets/
│       ├── css/style.css        # Feuille de styles complète
│       ├── js/
│       │   └── scroll-reveal.js # Animations au scroll
│       └── images/              # logos, photos, illustrations
```

---

## 🔗 Liens utiles

| Ressource | Lien |
| --------- | ---- |
| **Conformité détaillée** | [COMPLIANCE.md](COMPLIANCE.md) — État vs cahier des charges, tâches priorisées |
| **HelloAsso** | `helloasso.com/associations/entraides` |
| **Formspree** | `formspree.io/f/entraides` |
| **RGAA / Accessibilité** | `accessibilite.numerique.gouv.fr` |

---

## 🌐 Déploiement production (exemple Netlify)

1. Connecter repo GitHub à Netlify
2. Build command : `echo "static site"` (pas de build)
3. Publish directory : `static`
4. Variables d'env : `FORMSPREE_ENDPOINT`, `HELLOASSO_URL`
5. Domaine personnalisé : `entraides-asso.fr` (au nom de l'asso)
6. HTTPS auto (Let's Encrypt)

---

## 📋 Variables CSS principales

```css
:root {
  --deep-blue: #0e3a68;  /* Bleu profond */
  --blue: #1a5c9e;       /* Bleu principal */
  --teal: #0096a3;       /* Turquoise */
  --green: #2e8b57;      /* Vert */
  --yellow: #f5e66b;     /* Jaune pâle */
  --surface: #ffffff;    /* Fond blanc */
  --line: #d0e0eb;       /* Bordures */
  --muted: #5a6d7c;      /* Texte secondaire */
  --text: #1a2a3a;       /* Texte principal */
}
```

---

## 📞 Contact

| Rôle | Contact |
| ---- | ------- |
| Association Entr'AideS | `contact@entraides-asso.fr` |
| Présidente | Mathilde ROUX |