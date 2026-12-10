
# 1. Utiliser une image Python officielle
FROM python:3.12-slim

# 2. Configurer Python
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 3. Définir le dossier de travail
WORKDIR /app

# 4. Copier le fichier des dépendances
COPY requirements.txt .

# 5. Installer les dépendances Python
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copier le code source du backend
COPY . .

# 7. Indiquer le port utilisé par Django
EXPOSE 8000

# 8. Démarrer Django
CMD ["python3", "manage.py", "runserver", "0.0.0.0:8000"]