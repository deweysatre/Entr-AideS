from pathlib import Path
from flask import Flask, send_from_directory

app = Flask(__name__, static_folder="static", static_url_path="/static")


@app.route("/")
def index():
  index_path = Path(app.static_folder) / "index.html"
  if index_path.is_file():
    return send_from_directory(app.static_folder, "index.html")
  return "Le serveur Flask fonctionne. Placez vos fichiers dans le dossier static/."


@app.route("/<path:filename>")
def serve_static_file(filename: str):
  return send_from_directory(app.static_folder, filename)


if __name__ == "__main__":
  app.run(debug=True, host="127.0.0.1", port=5000)
