import json
from pathlib import Path

from flask import Flask, jsonify, send_from_directory

app = Flask(__name__, static_folder="static", static_url_path="/static")

# Chemin vers le fichier de données des actions
BASE_DIR = Path(__file__).parent
ACTIONS_DB_PATH = BASE_DIR / "database" / "actions.json"


def load_actions():
    """Charge les actions depuis le fichier JSON."""
    try:
        with open(ACTIONS_DB_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {
            "axes_action": [],
            "timeline": [],
            "prochaines_actions": [],
            "meta": {"error": "Données non disponibles"}
        }


@app.route("/")
def index():
    index_path = Path(app.static_folder) / "index.html"
    if index_path.is_file():
        return send_from_directory(app.static_folder, "index.html")
    return "Le serveur Flask fonctionne. Placez vos fichiers dans le dossier static/."


@app.route("/api/actions")
def get_actions():
    """Renvoie la liste structurée des actions (axes, timeline, prochaines actions)."""
    data = load_actions()
    return jsonify(data)


@app.route("/api/actions/axes")
def get_axes_action():
    """Renvoie uniquement les 8 axes d'action."""
    data = load_actions()
    return jsonify(data.get("axes_action", []))


@app.route("/api/actions/timeline")
def get_timeline():
    """Renvoie uniquement la timeline des actions passées."""
    data = load_actions()
    return jsonify(data.get("timeline", []))


@app.route("/api/actions/prochaines")
def get_prochaines_actions():
    """Renvoie uniquement les prochaines actions à venir."""
    data = load_actions()
    return jsonify(data.get("prochaines_actions", []))


@app.route("/<path:filename>")
def serve_static_file(filename: str):
    return send_from_directory(app.static_folder, filename)


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
