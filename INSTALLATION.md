# Guide d'installation - TRANSFIGURATION

## Installation rapide

### Option 1 : Script automatique (Linux/Mac)

```bash
chmod +x start.sh
./start.sh
```

### Option 2 : Installation manuelle

#### 1. Créer l'environnement virtuel

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows
```

#### 2. Installer les dépendances

```bash
pip install -r requirements.txt
```

#### 3. Configurer la base de données

```bash
python manage.py makemigrations
python manage.py migrate
```

#### 4. Créer un superutilisateur

**Option A : Via le script d'initialisation**
```bash
python init_db.py
```
Cela créera un utilisateur admin avec :
- Username: `admin`
- Password: `admin123`

**Option B : Via Django**
```bash
python manage.py createsuperuser
```

#### 5. Collecter les fichiers statiques

```bash
python manage.py collectstatic --noinput
```

#### 6. Lancer le serveur

```bash
python manage.py runserver
```

L'application sera accessible à : **http://127.0.0.1:8000**

## Première connexion

1. Allez sur http://127.0.0.1:8000
2. Connectez-vous avec :
   - Username: `admin`
   - Password: `admin123`
3. **Important** : Changez le mot de passe après la première connexion !

## Structure des dossiers

```
transfiguration/
├── accounts/          # Gestion utilisateurs
├── dashboard/         # Tableau de bord
├── fideles/           # Gestion fidèles
├── templates/         # Templates HTML
├── static/            # Fichiers statiques
├── media/             # Fichiers uploadés
└── transfiguration/   # Configuration
```

## Commandes utiles

### Créer un nouvel utilisateur
```bash
python manage.py createsuperuser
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

### Vider la base de données
```bash
python manage.py flush
```

## Dépannage

### Erreur : "No module named 'django'"
- Vérifiez que l'environnement virtuel est activé
- Réinstallez les dépendances : `pip install -r requirements.txt`

### Erreur : "Table doesn't exist"
- Exécutez les migrations : `python manage.py migrate`

### Erreur : "Permission denied" sur media/
- Donnez les permissions : `chmod -R 755 media/`

### Le serveur ne démarre pas
- Vérifiez que le port 8000 n'est pas utilisé
- Utilisez un autre port : `python manage.py runserver 8080`

## Production

Pour la production, modifiez `transfiguration/settings.py` :

1. Changez `DEBUG = False`
2. Configurez `ALLOWED_HOSTS`
3. Changez le `SECRET_KEY`
4. Utilisez une base de données de production (PostgreSQL recommandé)
5. Configurez HTTPS
6. Utilisez un serveur web (Nginx + Gunicorn)



