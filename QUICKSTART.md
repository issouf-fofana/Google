# Guide de démarrage rapide - TRANSFIGURATION

## 🚀 Démarrage en 5 minutes

### 1. Installation

```bash
# Créer l'environnement virtuel
python3 -m venv venv
source venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt

# Configurer la base de données
python manage.py makemigrations
python manage.py migrate

# Créer un superutilisateur (optionnel - utilise init_db.py pour un admin par défaut)
python init_db.py

# Lancer le serveur
python manage.py runserver
```

### 2. Accès à l'application

- **Application** : http://127.0.0.1:8000
- **Admin Django** : http://127.0.0.1:8000/admin

### 3. Connexion par défaut (si init_db.py a été exécuté)

- **Username** : `admin`
- **Password** : `admin123`

⚠️ **Changez le mot de passe après la première connexion !**

## 📋 Fonctionnalités principales

### Dashboard
- KPIs en temps réel
- Graphiques interactifs (Chart.js)
- Activité récente

### Gestion des fidèles
- Créer un fidèle : Menu "Fidèles" > "Nouveau fidèle"
- Rechercher : Utilisez le formulaire de recherche avancée
- Modifier : Cliquez sur l'icône crayon dans la liste
- Générer une carte : Cliquez sur l'icône carte dans la liste ou sur la page de détail

### Export
- Export Excel : Bouton "Exporter Excel" dans la liste des fidèles (Admin uniquement)

### Gestion des utilisateurs
- Créer un utilisateur : Menu "Nouvel utilisateur" (Admin uniquement)
- Gérer les rôles : Via l'admin Django ou lors de la création

## 🔐 Rôles

- **Super Admin** : Accès complet (création, modification, suppression)
- **Admin** : Création et modification (pas de suppression)
- **Utilisateur** : Consultation uniquement

## 📝 Notes importantes

1. Les photos des fidèles sont stockées dans `media/fideles/photos/`
2. Les cartes PDF sont générées à la demande
3. L'historique des modifications est automatiquement enregistré
4. L'ID unique est généré automatiquement lors de la création

## 🆘 Besoin d'aide ?

Consultez le fichier `README.md` pour plus de détails ou `INSTALLATION.md` pour l'installation complète.



