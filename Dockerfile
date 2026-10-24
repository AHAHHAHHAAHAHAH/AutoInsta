FROM python:3.11-slim

# Aggiunti x11vnc, fluxbox, novnc, websockify per la LIVE STREAMING
RUN apt-get update && apt-get install -y --no-install-recommends \
    xvfb \
    x11vnc \
    fluxbox \
    novnc \
    websockify \
    libnss3 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libcups2 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxrandr2 \
    libgbm1 \
    libpango-1.0-0 \
    libcairo2 \
    libasound2 \
    libdbus-1-3 \
    libexpat1 \
    libx11-6 \
    libxcb1 \
    libxext6 \
    libxkbcommon0 \
    fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Installa dipendenze Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Installa il browser Chromium tramite Playwright
RUN playwright install chromium

# Copia tutto il codice sorgente
COPY . .

# Avvia Schermo Virtuale + Window Manager + VNC Broadcaster + Web Server + Script Python
CMD bash -c "rm -f /tmp/.X99-lock && Xvfb :99 -screen 0 1280x720x24 & fluxbox & x11vnc -display :99 -forever -nopw -bg & websockify --web /usr/share/novnc 8080 localhost:5900 & python -u main.py"