import json
from pathlib import Path

from flask import Flask, jsonify, send_from_directory

app = Flask(__name__, static_folder="static", static_url_path="/static")

# Chemin vers le fichier de données des actions
BASE_DIR = Path(__file__).parent
ACTIONS_DB_PATH = BASE_DIR / "database" / "actions.json"


@app.route("/")
def index():
    index_path = Path(app.static_folder) / "index.html"
    if index_path.is_file():
        return send_from_directory(app.static_folder, "index.html")
    return "Le serveur Flask fonctionne. Placez vos fichiers dans le dossier static/."


@app.errorhandler(404)
def page_not_found(error):
    return send_from_directory(app.static_folder, "404.html"), 404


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
