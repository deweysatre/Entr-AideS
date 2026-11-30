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
elif [[ -f ".env.dev" ]]; then
    echo "⚠️  Utilisation .env.dev (pas de .env.prod trouvé)"
    set -a
    source .env.dev
    set +a
else
    echo "❌ Aucun fichier .env trouvé"
    exit 1
fi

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