#!/usr/bin/env python
"""
Script d'initialisation de la base de données
Crée un superutilisateur par défaut si aucun n'existe
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'transfiguration.settings')
django.setup()

from accounts.models import CustomUser

def create_default_superuser():
    """Crée un superutilisateur par défaut si aucun n'existe"""
    if not CustomUser.objects.filter(role='super_admin').exists():
        print("Création du superutilisateur par défaut...")
        user = CustomUser.objects.create_user(
            username='admin',
            email='admin@transfiguration.local',
            password='admin123',
            role='super_admin',
            first_name='Administrateur',
            last_name='Système',
            is_staff=True,
            is_superuser=True
        )
        print(f"✅ Superutilisateur créé:")
        print(f"   Username: admin")
        print(f"   Password: admin123")
        print(f"   ⚠️  Changez le mot de passe après la première connexion!")
    else:
        print("Un superutilisateur existe déjà.")

if __name__ == '__main__':
    create_default_superuser()



