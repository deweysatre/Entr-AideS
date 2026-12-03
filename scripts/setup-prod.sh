#!/usr/bin/env bash
# setup-prod.sh — Configuration production sur VPS (Ubuntu/Debian)
# Usage: sudo ./setup-prod.sh votre-domaine.fr

set -euo pipefail

DOMAIN="${1:-}"
if [[ -z "$DOMAIN" ]]; then
    echo "Usage: sudo $0 votre-domaine.fr"
    exit 1
fi

PROJECT_DIR="/opt/entraides"
SERVICE_USER="www-data"
REPO_URL="https://github.com/deweysatre/Entr-AideS.git"  # À adapter

echo "🔧 Setup production VPS pour $DOMAIN"
echo "📁 Répertoire: $PROJECT_DIR"

# 1. Mise à jour système + paquets de base
echo "📦 Installation paquets système..."
apt update && apt install -y \
    python3 python3-venv python3-pip \
    nginx certbot python3-certbot-nginx \
    git curl

# 2. Créer utilisateur service si absent
if ! id "$SERVICE_USER" &>/dev/null; then
    useradd --system --shell /bin/false --home-dir "$PROJECT_DIR" "$SERVICE_USER"
fi

# 3. Cloner / mettre à jour le repo
if [[ -d "$PROJECT_DIR/.git" ]]; then
    echo "🔄 Mise à jour repo existant..."
    cd "$PROJECT_DIR"
    sudo -u "$SERVICE_USER" git pull
else
    echo "📥 Clonage repo..."
    sudo -u "$SERVICE_USER" git clone "$REPO_URL" "$PROJECT_DIR"
fi

cd "$PROJECT_DIR"

# 4. Venv + deps
echo "🐍 Setup Python..."
sudo -u "$SERVICE_USER" python3 -m venv .venv
sudo -u "$SERVICE_USER" .venv/bin/pip install --upgrade pip
sudo -u "$SERVICE_USER" .venv/bin/pip install -r requirements.txt 2>/dev/null || \
    sudo -u "$SERVICE_USER" .venv/bin/pip install flask gunicorn werkzeug

# 5. Fichier .env.prod - Génère des secrets forts et impose modification
if [[ ! -f ".env.prod" ]]; then
    SECRET_KEY=$(openssl rand -hex 32)
    ADMIN_PASSWORD=$(openssl rand -base64 32 | tr -d "=+/" | cut -c1-24)
    cat > .env.prod <<EOF
SECRET_KEY=${SECRET_KEY}
ADMIN_USERNAME=admin
ADMIN_PASSWORD=${ADMIN_PASSWORD}
FLASK_ENV=production
FLASK_DEBUG=0
EOF
    chown "$SERVICE_USER:$SERVICE_USER" .env.prod
    chmod 600 .env.prod
    echo ""
    echo "✅ Créé .env.prod avec secrets générés :"
    echo "   SECRET_KEY: ${SECRET_KEY}"
    echo "   ADMIN_PASSWORD: ${ADMIN_PASSWORD}"
    echo ""
    echo "⚠️  IMPORTANT : Sauvegardez ces identifiants !"
    echo "   Le mot de passe admin ne sera plus affiché."
fi

# Vérifier que .env.prod a été personnalisé (pas les valeurs par défaut)
if grep -q "votre-cle-secrete-ici\|votre-mot-de-passe" .env.prod 2>/dev/null; then
    echo "❌ ERREUR: .env.prod contient encore des valeurs par défaut !"
    echo "   Éditez .env.prod avec de vrais secrets avant de continuer."
    exit 1
fi

# 6. Dossiers données
sudo -u "$SERVICE_USER" mkdir -p database static/templates static/css static/js static/images

# 7. Config Nginx
echo "🌐 Config Nginx..."
cat > /etc/nginx/sites-available/"$DOMAIN" <<EOF
server {
    server_name $DOMAIN www.$DOMAIN;

    # Redirection HTTP -> HTTPS gérée par Certbot après
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_set_header X-Forwarded-Host \$host;
        proxy_set_header X-Forwarded-Port \$server_port;

        # Timeouts
        proxy_connect_timeout 30s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;

        # Buffers
        proxy_buffering on;
        proxy_buffer_size 4k;
        proxy_buffers 8 4k;
    }

    # Static files servis par Nginx (plus rapide)
    location /static/ {
        alias $PROJECT_DIR/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Sécurité headers
    add_header X-Frame-Options "SAMEORIGIN";
    add_header X-Content-Type-Options "nosniff";
    add_header Referrer-Policy "strict-origin-when-cross-origin";
}
EOF

ln -sf /etc/nginx/sites-available/"$DOMAIN" /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

nginx -t && systemctl reload nginx

# 8. Certificat SSL (Let's Encrypt)
echo "🔐 Demande certificat SSL..."
certbot --nginx -d "$DOMAIN" -d "www.$DOMAIN" --non-interactive --agree-tos --email "admin@$DOMAIN" --redirect

# 9. Service systemd
echo "⚙️  Service systemd..."
cat > /etc/systemd/system/entraides.service <<EOF
[Unit]
Description=EntraideS Flask App (Gunicorn)
After=network.target nginx.service
Requires=nginx.service

[Service]
Type=notify
User=$SERVICE_USER
Group=$SERVICE_USER
WorkingDirectory=$PROJECT_DIR
EnvironmentFile=$PROJECT_DIR/.env.prod
ExecStart=$PROJECT_DIR/.venv/bin/gunicorn \\
    --workers 4 \\
    --worker-class sync \\
    --worker-connections 1000 \\
    --bind 127.0.0.1:5000 \\
    --timeout 60 \\
    --keep-alive 5 \\
    --max-requests 1000 \\
    --max-requests-jitter 100 \\
    --access-logfile - \\
    --error-logfile - \\
    --log-level info \\
    app:app
ExecReload=/bin/kill -s HUP \$MAINPID
Restart=always
RestartSec=3

# Sécurité
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=$PROJECT_DIR/database $PROJECT_DIR/static

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable entraides

# 10. Logrotate
cat > /etc/logrotate.d/entraides <<EOF
/var/log/entraides/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 640 $SERVICE_USER $SERVICE_USER
    sharedscripts
    postrotate
        systemctl reload entraides > /dev/null 2>&1 || true
    endscript
}
EOF

mkdir -p /var/log/entraides
chown "$SERVICE_USER:$SERVICE_USER" /var/log/entraides

echo ""
echo "✅ Setup production terminé !"
echo ""
echo "📋 Prochaines étapes :"
echo "1. Éditer $PROJECT_DIR/.env.prod (SECRET_KEY, ADMIN_PASSWORD)"
echo "2. Lancer : systemctl start entraides"
echo "3. Vérifier : systemctl status entraides"
echo "4. Logs : journalctl -u entraides -f"
echo ""
echo "🌐 Site : https://$DOMAIN"
echo "🔧 Admin : https://$DOMAIN/admin (user: admin, pass: voir .env.prod)"