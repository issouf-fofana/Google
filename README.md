# PROJET TRANSFIGURATION

Application web Django pour le recensement, la gestion et l'analyse des informations des fidèles.

## 📋 Description

TRANSFIGURATION est une application web complète développée avec Django qui permet de :
- Recenser et gérer les fidèles
- Générer automatiquement des cartes de fidèle (PDF)
- Visualiser les données via un dashboard interactif
- Gérer les rôles et permissions (Super Admin, Admin, Utilisateur)
- Exporter les données en Excel
- Effectuer des recherches avancées

## 🚀 Installation

### Prérequis

- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)

### Étapes d'installation

1. **Cloner ou télécharger le projet**

```bash
cd /home/youssef/Bureau/google
```

2. **Créer un environnement virtuel (recommandé)**

```bash
python3 -m venv venv
source venv/bin/activate  # Sur Linux/Mac
# ou
venv\Scripts\activate  # Sur Windows
```

3. **Installer les dépendances**

```bash
pip install -r requirements.txt
```

4. **Configurer la base de données**

```bash
python manage.py makemigrations
python manage.py migrate
```

5. **Créer un superutilisateur**

```bash
python manage.py createsuperuser
```

Lors de la création du superutilisateur, vous pourrez définir son rôle (Super Admin, Admin, ou Utilisateur).

6. **Collecter les fichiers statiques**

```bash
python manage.py collectstatic --noinput
```

7. **Lancer le serveur de développement**

```bash
python manage.py runserver
```

L'application sera accessible à l'adresse : `http://127.0.0.1:8000`

## 👥 Rôles et Permissions

### Super Admin
- Accès complet à toutes les fonctionnalités
- Peut créer, modifier et supprimer des fidèles
- Peut créer et gérer les utilisateurs
- Peut exporter les données

### Admin
- Peut créer et modifier des fidèles
- Peut créer des utilisateurs
- Peut exporter les données
- Ne peut pas supprimer des fidèles

### Utilisateur
- Peut consulter les fidèles
- Peut générer les cartes de fidèle
- Accès limité en lecture

## 📁 Structure du projet

```
transfiguration/
├── accounts/          # Gestion des utilisateurs et authentification
├── dashboard/         # Tableau de bord avec KPIs et graphiques
├── fideles/           # Gestion des fidèles
├── templates/         # Templates HTML
├── static/            # Fichiers statiques (CSS, JS, images)
├── media/             # Fichiers uploadés (photos des fidèles)
├── transfiguration/   # Configuration du projet Django
├── manage.py          # Script de gestion Django
└── requirements.txt   # Dépendances Python
```

## 🎯 Fonctionnalités principales

### 1. Gestion des fidèles
- Création, modification, suppression (selon permissions)
- Recherche avancée (nom, ID, téléphone, date, statut)
- Affichage détaillé avec historique des modifications
- Upload de photos

### 2. Génération de cartes
- Génération automatique de cartes de fidèle en PDF
- Format carte de crédit
- Informations personnalisées (nom, ID, photo, statut)

### 3. Dashboard
- KPIs en temps réel (total fidèles, inscriptions par période)
- Graphiques interactifs (Chart.js) :
  - Répartition par sexe
  - Répartition par statut
  - Répartition par tranche d'âge
  - Inscriptions par jour/mois
- Activité récente

### 4. Export de données
- Export Excel avec formatage
- Filtres appliqués à l'export
- Colonnes personnalisées

### 5. Authentification et sécurité
- Système de connexion sécurisé
- Gestion des sessions
- Protection CSRF
- Permissions par rôle

## 🔧 Configuration

### Base de données

Par défaut, le projet utilise SQLite. Pour utiliser PostgreSQL ou MySQL, modifiez `transfiguration/settings.py` :

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'transfiguration',
        'USER': 'votre_user',
        'PASSWORD': 'votre_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### Variables d'environnement

Pour la production, créez un fichier `.env` et configurez :

```
SECRET_KEY=votre_secret_key
DEBUG=False
ALLOWED_HOSTS=votre_domaine.com
```

## 📝 Utilisation

### Créer un fidèle

1. Connectez-vous avec un compte ayant les permissions
2. Allez dans "Fidèles" > "Nouveau fidèle"
3. Remplissez le formulaire
4. L'ID unique est généré automatiquement
5. Cliquez sur "Enregistrer"

### Générer une carte

1. Allez sur la page de détail d'un fidèle
2. Cliquez sur "Télécharger la carte"
3. Le PDF sera généré et téléchargé automatiquement

### Exporter en Excel

1. Allez dans "Fidèles"
2. Appliquez des filtres si nécessaire
3. Cliquez sur "Exporter Excel"
4. Le fichier sera téléchargé

## 🛠️ Développement

### Tests

```bash
python manage.py test
```

### Créer des migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Accéder à l'admin Django

```
http://127.0.0.1:8000/admin
```

## 📦 Dépendances principales

- Django 4.2.7
- Pillow 10.1.0 (gestion d'images)
- reportlab 4.0.7 (génération PDF)
- openpyxl 3.1.2 (export Excel)
- django-crispy-forms 2.1 (formulaires)
- crispy-bootstrap5 0.7 (style Bootstrap)

## 🔒 Sécurité

- Authentification Django
- Protection CSRF
- Validation des formulaires
- Permissions par rôle
- Chiffrement des mots de passe

## 📄 Licence

Ce projet est développé dans le cadre d'un projet académique.

## 👨‍💻 Auteur

Projet TRANSFIGURATION - Système de gestion des fidèles

## 📞 Support

Pour toute question ou problème, consultez la documentation Django ou contactez l'administrateur du système.

---

**Note** : Ce projet est en développement. Pour la production, assurez-vous de :
- Changer le SECRET_KEY
- Désactiver DEBUG
- Configurer ALLOWED_HOSTS
- Utiliser une base de données de production
- Configurer HTTPS
- Mettre en place des sauvegardes régulières



