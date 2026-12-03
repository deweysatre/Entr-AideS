#!/usr/bin/env bash
# launch-prod.sh — Lance l'app en mode production (gunicorn)
# Usage: ./launch-prod.sh [--daemon]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

DAEMON_MODE=false
if [[ "${1:-}" == "--daemon" ]]; then
    DAEMON_MODE=true
fi

# Charger variables d'env production
if [[ -f ".env.prod" ]]; then
    set -a
    source .env.prod
    set +a
else
    echo "❌ Fichier .env.prod manquant. Lancez setup-prod.sh d'abord."
    exit 1
fi

# Validation secrets production
if [[ "${FLASK_ENV}" != "production" ]]; then
    echo "❌ FLASK_ENV doit être 'production' en prod"
    exit 1
fi
if [[ "${FLASK_DEBUG}" != "0" ]]; then
    echo "❌ FLASK_DEBUG doit être '0' en prod"
    exit 1
fi
if [[ ${#SECRET_KEY} -lt 32 ]]; then
    echo "❌ SECRET_KEY trop courte (min 32 caractères)"
    exit 1
fi
if [[ ${#ADMIN_PASSWORD} -lt 16 ]]; then
    echo "❌ ADMIN_PASSWORD trop court (min 16 caractères)"
    exit 1
fi
echo "✅ Validation configuration production OK"

# Vérifier venv
if [[ ! -d ".venv" ]]; then
    echo "❌ Venv absent. Lancez setup-dev.sh ou setup-prod.sh"
    exit 1
fi

source .venv/bin/activate

export FLASK_ENV=production
export FLASK_DEBUG=0

GUNICORN_ARGS=(
    --workers 4
    --worker-class sync
    --worker-connections 1000
    --bind 127.0.0.1:5000
    --timeout 60
    --keep-alive 5
    --max-requests 1000
    --max-requests-jitter 100
    --access-logfile -
    --error-logfile -
    --log-level info
    app:app
)

if [[ "$DAEMON_MODE" == true ]]; then
    GUNICORN_ARGS+=(--daemon --pid /tmp/entraides.pid)
    echo "🚀 Démarrage production en daemon (PID: /tmp/entraides.pid)"
    gunicorn "${GUNICORN_ARGS[@]}"
    echo "✅ Démarré. Arrêter avec: kill \$(cat /tmp/entraides.pid)"
else
    echo "🚀 Démarrage production sur http://127.0.0.1:5000 (Ctrl+C pour arrêter)"
    exec gunicorn "${GUNICORN_ARGS[@]}"
fi