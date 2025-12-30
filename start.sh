#!/bin/bash

# Script de démarrage pour TRANSFIGURATION

echo "🚀 Démarrage du projet TRANSFIGURATION..."

# Vérifier si l'environnement virtuel existe
if [ ! -d "venv" ]; then
    echo "📦 Création de l'environnement virtuel..."
    python3 -m venv venv
fi

# Activer l'environnement virtuel
echo "🔧 Activation de l'environnement virtuel..."
source venv/bin/activate

# Installer les dépendances
echo "📥 Installation des dépendances..."
pip install -r requirements.txt

# Créer les migrations
echo "🗄️  Création des migrations..."
python manage.py makemigrations

# Appliquer les migrations
echo "📊 Application des migrations..."
python manage.py migrate

# Collecter les fichiers statiques
echo "📁 Collecte des fichiers statiques..."
python manage.py collectstatic --noinput

echo ""
echo "✅ Configuration terminée!"
echo ""
echo "Pour créer un superutilisateur, exécutez:"
echo "  python manage.py createsuperuser"
echo ""
echo "Pour démarrer le serveur, exécutez:"
echo "  python manage.py runserver"
echo ""
echo "L'application sera accessible à: http://127.0.0.1:8000"



