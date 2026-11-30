#!/usr/bin/env bash
# launch-dev.sh — Lance le serveur de développement Flask
# Usage: ./launch-dev.sh [--https]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

HTTPS_MODE=false
if [[ "${1:-}" == "--https" ]]; then
    HTTPS_MODE=true
fi

# Charger variables d'env
if [[ -f ".env.dev" ]]; then
    set -a
    source .env.dev
    set +a
fi

# Activer venv
if [[ ! -d ".venv" ]]; then
    echo "❌ Venv absent. Lancez d'abord ./setup-dev.sh"
    exit 1
fi
source .venv/bin/activate

export FLASK_APP=app.py
export FLASK_ENV=development
export FLASK_DEBUG=1

echo "🚀 Démarrage serveur dev sur http://127.0.0.1:5000"
if [[ "$HTTPS_MODE" == true ]]; then
    if [[ -f "certs/localhost.pem" && -f "certs/localhost-key.pem" ]]; then
        echo "🔐 Mode HTTPS activé (https://localhost:5000)"
        flask run --cert=certs/localhost.pem --key=certs/localhost-key.pem --host=127.0.0.1 --port=5000
    else
        echo "❌ Certificats manquants. Lancez ./scripts/setup-dev.sh d'abord ou installez mkcert."
        exit 1
    fi
else
    flask run --host=127.0.0.1 --port=5000
fi
