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


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/pair-aidance")
def pair_aidance():
    return render_template("pair_aidance.html")


@app.route("/actions")
def actions():
    return render_template("actions.html")


@app.route("/actualites")
def actualites():
    return render_template("actualites.html")


@app.route("/association")
def association():
    return render_template("association.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


@app.route("/rejoindre")
def rejoindre():
    return render_template("rejoindre.html")


@app.route("/mentions-legales")
def mentions_legales():
    return render_template("mentions_legales.html")


@app.route("/partenaires")
def partenaires():
    return render_template("partenaires.html")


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
