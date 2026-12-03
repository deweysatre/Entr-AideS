#!/usr/bin/env bash
# setup-dev.sh — Configuration environnement de développement local
# Usage: ./setup-dev.sh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

echo "🔧 Setup développement local - Entr'AideS"

# 1. Vérifier Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 non trouvé. Installez-le d'abord."
    exit 1
fi
echo "✅ Python3: $(python3 --version)"

# 2. Créer venv si absent
if [[ ! -d ".venv" ]]; then
    echo "📦 Création venv..."
    python3 -m venv .venv
fi

# 3. Activer venv et installer deps
echo "📥 Installation dépendances..."
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt 2>/dev/null || pip install flask gunicorn werkzeug

# 4. mkcert pour HTTPS local (optionnel)
if ! command -v mkcert &> /dev/null; then
    echo "ℹ️  mkcert non installé. Pour HTTPS local :"
    echo "   macOS: brew install mkcert nss"
    echo "   Linux: apt install libnss3-tools && curl -JLO https://dl.filippo.io/mkcert/latest?for=linux/amd64 && chmod +x mkcert && sudo mv mkcert /usr/local/bin/"
else
    echo "🔐 Génération certificats locaux..."
    mkdir -p certs
    mkcert -install 2>/dev/null || true
    mkcert -cert-file certs/localhost.pem -key-file certs/localhost-key.pem localhost 127.0.0.1 ::1 2>/dev/null || true
    echo "✅ Certificats: certs/localhost.pem / certs/localhost-key.pem"
fi

# 5. Fichier .env.dev si absent - Génère des secrets uniques
if [[ ! -f ".env.dev" ]]; then
    SECRET_KEY=$(openssl rand -hex 32)
    ADMIN_PASSWORD=$(openssl rand -base64 16 | tr -d "=+/" | cut -c1-16)
    cat > .env.dev <<EOF
SECRET_KEY=${SECRET_KEY}
ADMIN_USERNAME=admin
ADMIN_PASSWORD=${ADMIN_PASSWORD}
FLASK_ENV=development
FLASK_DEBUG=1
EOF
    echo "✅ Créé .env.dev avec secrets générés"
    echo "   ADMIN_PASSWORD: ${ADMIN_PASSWORD}"
fi

# 6. Dossiers static/templates
mkdir -p static/templates static/css static/js static/images database

echo ""
echo "✅ Setup dev terminé !"
echo ""
echo "Pour lancer :"
echo "  source .venv/bin/activate"
echo "  source .env.dev"
echo "  ./launch-dev.sh"
echo ""
echo "Ou en une commande :"
echo "  ./launch-dev.sh"
