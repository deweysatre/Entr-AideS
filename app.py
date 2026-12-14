import json
import os
import secrets
from datetime import datetime, timedelta
from functools import wraps
from pathlib import Path

from dotenv import load_dotenv
from flask import (
    Flask,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
)
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(
    __name__,
    static_folder="static",
    static_url_path="/static",
    template_folder="static/templates",
)

load_dotenv(Path(__file__).parent / ".env")

app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)
app.config['PREFERRED_URL_SCHEME'] = 'https'

# Configuration
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "dev-secret-change-in-production"
)

# Session configuration (définir AVANT validation pour que les checks puissent lire la config)
flask_env = os.environ.get("FLASK_ENV", "development")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SECURE"] = flask_env == "production"  # True en prod, False en dev
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=7)

# Validation sécurité au démarrage
flask_debug = os.environ.get("FLASK_DEBUG", "1")
secret_key = app.config["SECRET_KEY"]

if flask_env == "production":
    if secret_key == "dev-secret-change-in-production" or len(secret_key) < 32:
        raise RuntimeError("SECRET_KEY invalide en production : doit faire 32+ caractères et ne pas être la valeur par défaut")
    if flask_debug != "0":
        raise RuntimeError("FLASK_DEBUG doit être 0 en production")
    if not app.config["SESSION_COOKIE_SECURE"]:
        raise RuntimeError("SESSION_COOKIE_SECURE doit être True en production")

# Chemin vers les fichiers de données
BASE_DIR = Path(__file__).parent
ACTIONS_DB_PATH = BASE_DIR / "database" / "actions.json"
TEMOIGNAGES_DB_PATH = BASE_DIR / "database" / "temoignages.json"
ACTUALITES_DB_PATH = BASE_DIR / "database" / "actualites.json"
USERS_DB_PATH = BASE_DIR / "database" / "users.json"


def load_temoignages():
    """Charge les témoignages depuis le fichier JSON."""
    try:
        with open(TEMOIGNAGES_DB_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("temoignages", [])
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def load_actions():
    """Charge les actions depuis le fichier JSON."""
    try:
        with open(ACTIONS_DB_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"axes_action": [], "actions": [], "prochaines_actions": []}


def save_actions(data):
    """Sauvegarde les actions dans le fichier JSON."""
    data["meta"] = data.get("meta", {})
    data["meta"]["updated_at"] = datetime.now().isoformat()
    with open(ACTIONS_DB_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def save_temoignages(data):
    """Sauvegarde les témoignages dans le fichier JSON."""
    with open(TEMOIGNAGES_DB_PATH, "w", encoding="utf-8") as f:
        json.dump({"temoignages": data}, f, ensure_ascii=False, indent=4)


def load_actualites():
    """Charge les actualités depuis le fichier JSON."""
    try:
        with open(ACTUALITES_DB_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("actualites", [])
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_actualites(data):
    """Sauvegarde les actualités dans le fichier JSON."""
    data = {"actualites": data, "meta": {"updated_at": datetime.now().isoformat()}}
    with open(ACTUALITES_DB_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


# --- User Management ---
def load_users():
    """Charge les utilisateurs depuis le fichier JSON."""
    try:
        with open(USERS_DB_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("users", [])
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_users(users):
    """Sauvegarde les utilisateurs dans le fichier JSON."""
    data = {"users": users, "meta": {"updated_at": datetime.now().isoformat()}}
    with open(USERS_DB_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def get_user_by_username(username):
    """Récupère un utilisateur par son nom d'utilisateur."""
    users = load_users()
    for user in users:
        if user["username"] == username:
            return user
    return None


def get_user_by_id(user_id):
    """Récupère un utilisateur par son ID."""
    users = load_users()
    for user in users:
        if user["id"] == user_id:
            return user
    return None


def verify_password(password, password_hash):
    """Vérifie un mot de passe contre son hash."""
    return check_password_hash(password_hash, password)


def create_user(username, password, email, role="admin"):
    """Crée un nouvel utilisateur avec un mot de passe hashé."""
    users = load_users()
    new_user = {
        "id": max([u["id"] for u in users], default=0) + 1,
        "username": username,
        "password_hash": generate_password_hash(password),
        "email": email,
        "role": role,
        "created_at": datetime.now().isoformat(),
        "last_login": None,
    }
    users.append(new_user)
    save_users(users)
    return new_user


def update_last_login(user_id):
    """Met à jour la date de dernière connexion."""
    users = load_users()
    for user in users:
        if user["id"] == user_id:
            user["last_login"] = datetime.now().isoformat()
            break
    save_users(users)


# --- Session-based Auth ---
def generate_session_token():
    """Génère un token de session sécurisé."""
    return secrets.token_urlsafe(32)


def is_admin_session():
    """Vérifie si la session est un admin (via .env)."""
    return session.get("is_admin") is True


def get_current_user():
    """Récupère l'utilisateur courant (admin .env ou utilisateur DB)."""
    if is_admin_session():
        return {
            "id": 0,
            "username": os.environ.get("ADMIN_USERNAME", "admin"),
            "role": "admin",
            "is_admin": True,
        }
    user_id = session.get("user_id")
    if user_id:
        return get_user_by_id(user_id)
    return None


def requires_auth(f):
    """Décorateur pour protéger les routes admin avec une session."""
    @wraps(f)
    def decorated(*args, **kwargs):
        user = get_current_user()
        if not user:
            return redirect(url_for("admin_login", next=request.url))
        return f(*args, **kwargs)
    return decorated


def requires_admin(f):
    """Décorateur pour protéger les routes réservées à l'admin principal (.env)."""
    @wraps(f)
    def decorated(*args, **kwargs):
        user = get_current_user()
        if not user or not user.get("is_admin"):
            flash("Accès refusé : réservé à l'administrateur principal", "error")
            return redirect(url_for("admin_dashboard"))
        return f(*args, **kwargs)
    return decorated


# --- Auth Routes ---
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    """Page de connexion admin."""
    if get_current_user():
        return redirect(url_for("admin_dashboard"))

    error = None
    next_url = request.args.get("next", url_for("admin_dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            error = "Veuillez remplir tous les champs."
        else:
            admin_username = os.environ.get("ADMIN_USERNAME", "admin")
            admin_password = os.environ.get("ADMIN_PASSWORD", "")

            # Vérifier d'abord l'admin .env
            if username == admin_username and password == admin_password:
                session.clear()
                session["user_id"] = 0  # ID 0 = admin .env
                session["username"] = admin_username
                session["is_admin"] = True
                session.permanent = True
                flash("Connexion admin réussie", "success")
                return redirect(next_url)

            # Sinon vérifier les utilisateurs en base
            user = get_user_by_username(username)
            if user and verify_password(password, user["password_hash"]):
                session.clear()
                session["user_id"] = user["id"]
                session["username"] = user["username"]
                session["is_admin"] = False
                session.permanent = True
                update_last_login(user["id"])
                flash("Connexion réussie", "success")
                return redirect(next_url)
            else:
                error = "Nom d'utilisateur ou mot de passe incorrect."

    return render_template("admin/login.html", error=error, next_url=next_url)


@app.route("/admin/logout")
def admin_logout():
    """Déconnexion admin."""
    session.clear()
    flash("Vous avez été déconnecté", "success")
    return redirect(url_for("admin_login"))


# --- User Management Routes ---
@app.route("/admin/users")
@requires_admin
def admin_users():
    """Liste des utilisateurs (admin seulement)."""
    users = load_users()
    # Ne pas afficher le hash du mot de passe
    safe_users = [
        {k: v for k, v in u.items() if k != "password_hash"}
        for u in users
    ]
    return render_template("admin/users.html", users=safe_users)


@app.route("/admin/users/new", methods=["GET", "POST"])
@requires_admin
def admin_user_new():
    """Créer un nouvel utilisateur (admin seulement)."""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        email = request.form.get("email", "").strip()
        role = request.form.get("role", "admin")

        errors = []
        if not username:
            errors.append("Le nom d'utilisateur est requis.")
        if not password:
            errors.append("Le mot de passe est requis.")
        if not email:
            errors.append("L'email est requis.")
        elif "@" not in email:
            errors.append("Email invalide.")

        # Interdire l'utilisation du nom d'utilisateur admin .env
        admin_username = os.environ.get("ADMIN_USERNAME", "admin")
        if username == admin_username:
            errors.append(f"Ce nom d'utilisateur est réservé (admin .env).")

        users = load_users()
        if any(u["username"] == username for u in users):
            errors.append("Ce nom d'utilisateur existe déjà.")

        if errors:
            for error in errors:
                flash(error, "error")
        else:
            create_user(username, password, email, role)
            flash(f"Utilisateur '{username}' créé avec succès", "success")
            return redirect(url_for("admin_users"))

    return render_template("admin/user_form.html", user=None, form_action=url_for("admin_user_new"))


@app.route("/admin/users/<int:user_id>/edit", methods=["GET", "POST"])
@requires_admin
def admin_user_edit(user_id):
    """Modifier un utilisateur (admin seulement)."""
    users = load_users()
    user = next((u for u in users if u["id"] == user_id), None)
    if not user:
        flash("Utilisateur non trouvé", "error")
        return redirect(url_for("admin_users"))

    # Empêcher la modification de l'admin .env (username réservé)
    admin_username = os.environ.get("ADMIN_USERNAME", "admin")
    if user["username"] == admin_username:
        flash("Impossible de modifier l'administrateur principal (géré via .env)", "error")
        return redirect(url_for("admin_users"))

    # Empêcher la modification de soi-même (sauf pour le mot de passe)
    current_user_id = session.get("user_id")
    if user_id == current_user_id:
        flash("Vous ne pouvez pas modifier votre propre compte depuis cette page", "error")
        return redirect(url_for("admin_users"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        role = request.form.get("role", "admin")
        new_password = request.form.get("new_password", "")
        confirm_password = request.form.get("confirm_password", "")

        errors = []
        if not username:
            errors.append("Le nom d'utilisateur est requis.")
        if not email:
            errors.append("L'email est requis.")
        elif "@" not in email:
            errors.append("Email invalide.")

        # Vérifier unicité du username (sauf pour l'utilisateur actuel)
        if any(u["username"] == username and u["id"] != user_id for u in users):
            errors.append("Ce nom d'utilisateur existe déjà.")

        if new_password:
            if new_password != confirm_password:
                errors.append("Les mots de passe ne correspondent pas.")
            if len(new_password) < 8:
                errors.append("Le mot de passe doit contenir au moins 8 caractères.")

        if errors:
            for error in errors:
                flash(error, "error")
        else:
            user["username"] = username
            user["email"] = email
            user["role"] = role
            if new_password:
                user["password_hash"] = generate_password_hash(new_password)
            save_users(users)
            flash(f"Utilisateur '{username}' modifié avec succès", "success")
            return redirect(url_for("admin_users"))

    safe_user = {k: v for k, v in user.items() if k != "password_hash"}
    return render_template(
        "admin/user_form.html",
        user=safe_user,
        form_action=url_for("admin_user_edit", user_id=user_id)
    )


@app.route("/admin/users/<int:user_id>/delete", methods=["POST"])
@requires_admin
def admin_user_delete(user_id):
    """Supprimer un utilisateur (admin seulement)."""
    current_user_id = session.get("user_id")
    if user_id == current_user_id:
        flash("Vous ne pouvez pas supprimer votre propre compte", "error")
        return redirect(url_for("admin_users"))

    users = load_users()
    user = next((u for u in users if u["id"] == user_id), None)
    if not user:
        flash("Utilisateur non trouvé", "error")
        return redirect(url_for("admin_users"))

    # Empêcher la suppression de l'admin .env (username réservé)
    admin_username = os.environ.get("ADMIN_USERNAME", "admin")
    if user["username"] == admin_username:
        flash("Impossible de supprimer l'administrateur principal (géré via .env)", "error")
        return redirect(url_for("admin_users"))

    # Empêcher la suppression du dernier admin en base
    admin_count = sum(1 for u in users if u["role"] == "admin")
    if user["role"] == "admin" and admin_count <= 1:
        flash("Impossible de supprimer le dernier administrateur en base", "error")
        return redirect(url_for("admin_users"))

    users = [u for u in users if u["id"] != user_id]
    save_users(users)
    flash(f"Utilisateur '{user['username']}' supprimé", "success")
    return redirect(url_for("admin_users"))


# Mapping URL -> (endpoint_name, template_name)
PAGE_TEMPLATES = {
    "": ("index", "index"),
    "pair-aidance": ("pair_aidance", "pair_aidance"),
    "actions": ("actions", "actions"),
    "actualites": ("actualites", "actualites"),
    "association": ("association", "association"),
    "contact": ("contact", "contact"),
    "rejoindre": ("rejoindre", "rejoindre"),
    "mentions-legales": ("mentions_legales", "mentions_legales"),
    "partenaires": ("partenaires", "partenaires"),
}

# Créer dynamiquement les routes nommées pour url_for()
for url_path, (endpoint, template) in PAGE_TEMPLATES.items():
    # Créer une fonction de vue avec le bon nom d'endpoint
    def make_view(tmpl):
        def view():
            # Passer les témoignages seulement pour la page pair-aidance
            if tmpl == "pair_aidance":
                return render_template(f"{tmpl}.html", temoignages=load_temoignages())
            return render_template(f"{tmpl}.html")

        view.__name__ = endpoint
        return view

    app.add_url_rule(f"/{url_path}", endpoint=endpoint, view_func=make_view(template))


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


@app.route("/api/actions")
def get_actions():
    """Renvoie la liste structurée des actions (axes, timeline, prochaines actions)."""
    try:
        with open(ACTIONS_DB_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        data = {
            "axes_action": [],
            "timeline": [],
            "prochaines_actions": [],
            "meta": {"error": "Données non disponibles"},
        }
    return jsonify(data)


@app.route("/api/actualites")
def get_actualites():
    """Renvoie la liste des actualités."""
    actualites = load_actualites()
    # Trier par date décroissante
    actualites_sorted = sorted(
        actualites, key=lambda x: x.get("date", ""), reverse=True
    )
    return jsonify({"actualites": actualites_sorted})


@app.route("/<path:filename>")
def serve_static_file(filename: str):
    return send_from_directory(app.static_folder, filename)


# --- Admin Routes ---
@app.route("/admin")
@requires_auth
def admin_dashboard():
    actions_data = load_actions()
    temoignages = load_temoignages()
    actualites = load_actualites()
    return render_template(
        "admin/dashboard.html",
        actions_count=len(actions_data.get("actions", [])),
        temoignages_count=len(temoignages),
        actualites_count=len(actualites),
        axes_count=len(actions_data.get("axes_action", [])),
    )


@app.route("/admin/actions")
@requires_auth
def admin_actions():
    actions_data = load_actions()
    return render_template(
        "admin/actions.html",
        actions=actions_data.get("actions", []),
        axes=actions_data.get("axes_action", []),
    )


@app.route("/admin/actions/new", methods=["GET", "POST"])
@requires_auth
def admin_action_new():
    if request.method == "POST":
        actions_data = load_actions()
        new_action = {
            "id": max([a["id"] for a in actions_data.get("actions", [])], default=0)
            + 1,
            "titre": request.form.get("titre", ""),
            "date": request.form.get("date", ""),
            "date_affichage": request.form.get("date_affichage", ""),
            "description_courte": request.form.get("description_courte", ""),
            "description_longue": request.form.get("description_longue", ""),
            "type": request.form.get("type", "evenement"),
            "statut": request.form.get("statut", "a_venir"),
            "porteur": request.form.get("porteur", "EntraideS"),
            "lieu": request.form.get("lieu", ""),
            "partenaires": [
                p.strip()
                for p in request.form.get("partenaires", "").split(",")
                if p.strip()
            ],
            "images": [
                i.strip()
                for i in request.form.get("images", "").split(",")
                if i.strip()
            ],
            "documents": [],
            "annee": int(request.form.get("annee", datetime.now().year)),
            "tags": [
                t.strip() for t in request.form.get("tags", "").split(",") if t.strip()
            ],
        }
        actions_data.setdefault("actions", []).append(new_action)
        save_actions(actions_data)
        flash("Action créée avec succès", "success")
        return redirect(url_for("admin_actions"))
    return render_template(
        "admin/action_form.html", action=None, form_action=url_for("admin_action_new")
    )


@app.route("/admin/actions/<int:action_id>/edit", methods=["GET", "POST"])
@requires_auth
def admin_action_edit(action_id):
    actions_data = load_actions()
    action = next(
        (a for a in actions_data.get("actions", []) if a["id"] == action_id), None
    )
    if not action:
        flash("Action non trouvée", "error")
        return redirect(url_for("admin_actions"))

    if request.method == "POST":
        action.update(
            {
                "titre": request.form.get("titre", ""),
                "date": request.form.get("date", ""),
                "date_affichage": request.form.get("date_affichage", ""),
                "description_courte": request.form.get("description_courte", ""),
                "description_longue": request.form.get("description_longue", ""),
                "type": request.form.get("type", "evenement"),
                "statut": request.form.get("statut", "a_venir"),
                "porteur": request.form.get("porteur", "EntraideS"),
                "lieu": request.form.get("lieu", ""),
                "partenaires": [
                    p.strip()
                    for p in request.form.get("partenaires", "").split(",")
                    if p.strip()
                ],
                "images": [
                    i.strip()
                    for i in request.form.get("images", "").split(",")
                    if i.strip()
                ],
                "annee": int(request.form.get("annee", datetime.now().year)),
                "tags": [
                    t.strip()
                    for t in request.form.get("tags", "").split(",")
                    if t.strip()
                ],
            }
        )
        save_actions(actions_data)
        flash("Action modifiée avec succès", "success")
        return redirect(url_for("admin_actions"))
    return render_template(
        "admin/action_form.html",
        action=action,
        form_action=url_for("admin_action_edit", action_id=action_id),
    )


@app.route("/admin/actions/<int:action_id>/delete", methods=["POST"])
@requires_auth
def admin_action_delete(action_id):
    actions_data = load_actions()
    actions_data["actions"] = [
        a for a in actions_data.get("actions", []) if a["id"] != action_id
    ]
    save_actions(actions_data)
    flash("Action supprimée", "success")
    return redirect(url_for("admin_actions"))


@app.route("/admin/temoignages")
@requires_auth
def admin_temoignages():
    temoignages = load_temoignages()
    return render_template("admin/temoignages.html", temoignages=temoignages)


@app.route("/admin/temoignages/new", methods=["GET", "POST"])
@requires_auth
def admin_temoignage_new():
    if request.method == "POST":
        temoignages = load_temoignages()
        new_temoignage = {
            "id": max([t["id"] for t in temoignages], default=0) + 1,
            "prenom": request.form.get("prenom", ""),
            "role": request.form.get("role", ""),
            "contexte": request.form.get("contexte", ""),
            "texte": request.form.get("texte", ""),
            "date": request.form.get("date", ""),
        }
        temoignages.append(new_temoignage)
        save_temoignages(temoignages)
        flash("Témoignage créé avec succès", "success")
        return redirect(url_for("admin_temoignages"))
    return render_template(
        "admin/temoignage_form.html",
        temoignage=None,
        form_action=url_for("admin_temoignage_new"),
    )


@app.route("/admin/temoignages/<int:temoignage_id>/edit", methods=["GET", "POST"])
@requires_auth
def admin_temoignage_edit(temoignage_id):
    temoignages = load_temoignages()
    temoignage = next((t for t in temoignages if t["id"] == temoignage_id), None)
    if not temoignage:
        flash("Témoignage non trouvé", "error")
        return redirect(url_for("admin_temoignages"))

    if request.method == "POST":
        temoignage.update(
            {
                "prenom": request.form.get("prenom", ""),
                "role": request.form.get("role", ""),
                "contexte": request.form.get("contexte", ""),
                "texte": request.form.get("texte", ""),
                "date": request.form.get("date", ""),
            }
        )
        save_temoignages(temoignages)
        flash("Témoignage modifié avec succès", "success")
        return redirect(url_for("admin_temoignages"))
    return render_template(
        "admin/temoignage_form.html",
        temoignage=temoignage,
        form_action=url_for("admin_temoignage_edit", temoignage_id=temoignage_id),
    )


@app.route("/admin/temoignages/<int:temoignage_id>/delete", methods=["POST"])
@requires_auth
def admin_temoignage_delete(temoignage_id):
    temoignages = load_temoignages()
    temoignages = [t for t in temoignages if t["id"] != temoignage_id]
    save_temoignages(temoignages)
    flash("Témoignage supprimé", "success")
    return redirect(url_for("admin_temoignages"))


# --- Admin Actualités ---
@app.route("/admin/actualites")
@requires_auth
def admin_actualites():
    actualites = load_actualites()
    return render_template("admin/actualites.html", actualites=actualites)


@app.route("/admin/actualites/new", methods=["GET", "POST"])
@requires_auth
def admin_actualite_new():
    if request.method == "POST":
        actualites = load_actualites()
        lien_action_val = request.form.get("lien_action", "")
        new_actualite = {
            "id": max([a["id"] for a in actualites], default=0) + 1,
            "titre": request.form.get("titre", ""),
            "date": request.form.get("date", ""),
            "date_affichage": request.form.get("date_affichage", ""),
            "resume": request.form.get("resume", ""),
            "contenu": request.form.get("contenu", ""),
            "type": request.form.get("type", "evenement"),
            "statut": request.form.get("statut", "a_venir"),
            "image": request.form.get("image", ""),
            "lien_action": int(lien_action_val) if lien_action_val else None,
        }
        actualites.append(new_actualite)
        save_actualites(actualites)
        flash("Actualité créée avec succès", "success")
        return redirect(url_for("admin_actualites"))
    return render_template(
        "admin/actualite_form.html",
        actualite=None,
        form_action=url_for("admin_actualite_new"),
    )


@app.route("/admin/actualites/<int:actualite_id>/edit", methods=["GET", "POST"])
@requires_auth
def admin_actualite_edit(actualite_id):
    actualites = load_actualites()
    actualite = next((a for a in actualites if a["id"] == actualite_id), None)
    if not actualite:
        flash("Actualité non trouvée", "error")
        return redirect(url_for("admin_actualites"))

    if request.method == "POST":
        lien_action_val = request.form.get("lien_action", "")
        actualite.update(
            {
                "titre": request.form.get("titre", ""),
                "date": request.form.get("date", ""),
                "date_affichage": request.form.get("date_affichage", ""),
                "resume": request.form.get("resume", ""),
                "contenu": request.form.get("contenu", ""),
                "type": request.form.get("type", "evenement"),
                "statut": request.form.get("statut", "a_venir"),
                "image": request.form.get("image", ""),
                "lien_action": int(lien_action_val) if lien_action_val else None,
            }
        )
        save_actualites(actualites)
        flash("Actualité modifiée avec succès", "success")
        return redirect(url_for("admin_actualites"))
    return render_template(
        "admin/actualite_form.html",
        actualite=actualite,
        form_action=url_for("admin_actualite_edit", actualite_id=actualite_id),
    )


@app.route("/admin/actualites/<int:actualite_id>/delete", methods=["POST"])
@requires_auth
def admin_actualite_delete(actualite_id):
    actualites = load_actualites()
    actualites = [a for a in actualites if a["id"] != actualite_id]
    save_actualites(actualites)
    flash("Actualité supprimée", "success")
    return redirect(url_for("admin_actualites"))


# --- API Admin pour actualités ---
@app.route("/api/admin/actualites", methods=["GET"])
@requires_auth
def api_admin_actualites():
    return jsonify({"actualites": load_actualites()})


@app.route("/api/admin/actualites", methods=["POST"])
@requires_auth
def api_admin_actualite_create():
    actualites = load_actualites()
    data = request.get_json()
    new_actualite = {
        "id": max([a["id"] for a in actualites], default=0) + 1,
        **data,
    }
    actualites.append(new_actualite)
    save_actualites(actualites)
    return jsonify(new_actualite), 201


@app.route("/api/admin/actualites/<int:actualite_id>", methods=["PATCH"])
@requires_auth
def api_admin_actualite_update(actualite_id):
    actualites = load_actualites()
    actualite = next((a for a in actualites if a["id"] == actualite_id), None)
    if not actualite:
        return jsonify({"error": "Actualité non trouvée"}), 404
    data = request.get_json()
    actualite.update(data)
    save_actualites(actualites)
    return jsonify(actualite)


@app.route("/api/admin/actualites/<int:actualite_id>", methods=["DELETE"])
@requires_auth
def api_admin_actualite_delete(actualite_id):
    actualites = load_actualites()
    actualites = [a for a in actualites if a["id"] != actualite_id]
    save_actualites(actualites)
    return "", 204


# --- API Admin pour actions (pour intégration future) ---
@app.route("/api/admin/actions", methods=["GET"])
@requires_auth
def api_admin_actions():
    return jsonify(load_actions())


@app.route("/api/admin/actions", methods=["POST"])
@requires_auth
def api_admin_action_create():
    actions_data = load_actions()
    data = request.get_json()
    new_action = {
        "id": max([a["id"] for a in actions_data.get("actions", [])], default=0) + 1,
        **data,
    }
    actions_data.setdefault("actions", []).append(new_action)
    save_actions(actions_data)
    return jsonify(new_action), 201


@app.route("/api/admin/actions/<int:action_id>", methods=["PATCH"])
@requires_auth
def api_admin_action_update(action_id):
    actions_data = load_actions()
    action = next(
        (a for a in actions_data.get("actions", []) if a["id"] == action_id), None
    )
    if not action:
        return jsonify({"error": "Action non trouvée"}), 404
    data = request.get_json()
    action.update(data)
    save_actions(actions_data)
    return jsonify(action)


@app.route("/api/admin/actions/<int:action_id>", methods=["DELETE"])
@requires_auth
def api_admin_action_delete(action_id):
    actions_data = load_actions()
    actions_data["actions"] = [
        a for a in actions_data.get("actions", []) if a["id"] != action_id
    ]
    save_actions(actions_data)
    return "", 204


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
