import json
import os
from datetime import datetime
from functools import wraps
from pathlib import Path

from flask import (
    Flask,
    Response,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)
from werkzeug.middleware.proxy_fix import ProxyFix

app = Flask(
    __name__,
    static_folder="static",
    static_url_path="/static",
    template_folder="static/templates",
)
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)
app.config['PREFERRED_URL_SCHEME'] = 'https'

# Configuration admin
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "dev-secret-change-in-production"
)
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "changeme")

# Chemin vers les fichiers de données
BASE_DIR = Path(__file__).parent
ACTIONS_DB_PATH = BASE_DIR / "database" / "actions.json"
TEMOIGNAGES_DB_PATH = BASE_DIR / "database" / "temoignages.json"
ACTUALITES_DB_PATH = BASE_DIR / "database" / "actualites.json"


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


# --- Admin Auth ---
def check_auth(username, password):
    return username == ADMIN_USERNAME and password == ADMIN_PASSWORD


def requires_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.authorization
        if not auth or not check_auth(auth.username, auth.password):
            return Response(
                "Authentification requise",
                401,
                {"WWW-Authenticate": 'Basic realm="Admin"'},
            )
        return f(*args, **kwargs)

    return decorated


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
