from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """Modèle utilisateur personnalisé avec gestion des rôles"""
    
    ROLE_CHOICES = [
        ('super_admin', 'Super Admin'),
        ('admin', 'Admin'),
        ('utilisateur', 'Utilisateur'),
    ]
    
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='utilisateur',
        verbose_name='Rôle'
    )
    phone = models.CharField(max_length=20, blank=True, verbose_name='Téléphone')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Date de modification')
    
    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    def is_super_admin(self):
        return self.role == 'super_admin'
    
    def is_admin(self):
        return self.role in ['super_admin', 'admin']
    
    def can_create(self):
        """Permission de création"""
        return self.role in ['super_admin', 'admin']
    
    def can_edit(self):
        """Permission de modification"""
        return self.role in ['super_admin', 'admin']
    
    def can_delete(self):
        """Permission de suppression"""
        return self.role == 'super_admin'



