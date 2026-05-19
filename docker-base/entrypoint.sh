#!/bin/bash
set -e

# Configurer Streamlit pour désactiver le formulaire d'email
mkdir -p ~/.streamlit
cat > ~/.streamlit/credentials.toml <<EOF
[general]
email = ""
EOF

# Démarrer xvfb en arrière-plan
Xvfb :99 -screen 0 1920x1080x24 > /dev/null 2>&1 &
XVFB_PID=$!

# Attendre que X server soit prêt
sleep 2

# Démarrer x11vnc sur le display :99 (sans mot de passe, en local uniquement)
x11vnc -display :99 -nopw -listen localhost -xkb -forever -shared -quiet > /dev/null 2>&1 &

# Démarrer noVNC (websockify) pour accéder au VNC via navigateur sur le port 6080
websockify --web /usr/share/novnc/ --wrap-mode=ignore 6080 localhost:5900 > /dev/null 2>&1 &

# Lancer Streamlit
exec streamlit run core/src/price_tracker/app.py \
  --server.port=8501 \
  --server.address=0.0.0.0 \
  --logger.level=error < /dev/null





