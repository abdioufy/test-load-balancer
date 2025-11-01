FROM python:3.11-alpine

# Installer les dépendances système
RUN apk add --no-cache bash

# Créer le répertoire de travail
WORKDIR /app

# Copier les fichiers requirements
COPY requirements.txt .

# Installer les dépendances Python
RUN pip install --no-cache-dir -r requirements.txt

# Copier les fichiers de l'application
COPY app.py .
COPY websocket_server.py .

# Créer le script de démarrage
COPY start.sh /start.sh
RUN chmod +x /start.sh

# Exposer les ports
EXPOSE 8501 8765

# Lancer le script de démarrage
CMD ["/start.sh"]
