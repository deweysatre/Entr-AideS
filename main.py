import json
from pathlib import Path

from flask import Flask, jsonify, render_template, send_from_directory

app = Flask(
    __name__,
    static_folder="static",
    static_url_path="/static",
    template_folder="static/templates",
)

# Chemin vers le fichier de données des actions
BASE_DIR = Path(__file__).parent
ACTIONS_DB_PATH = BASE_DIR / "database" / "actions.json"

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
    if url_path == "":
        rule = "/"
    else:
        rule = f"/{url_path}"
    
    # Créer une fonction de vue avec le bon nom d'endpoint
    def make_view(tmpl):
        def view():
            return render_template(f"{tmpl}.html")
        view.__name__ = endpoint
        return view
    
    app.add_url_rule(rule, endpoint=endpoint, view_func=make_view(template))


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


@app.route("/<path:filename>")
def serve_static_file(filename: str):
    return send_from_directory(app.static_folder, filename)


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
