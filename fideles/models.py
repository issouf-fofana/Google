from django.db import models
from django.core.validators import RegexValidator
from django.utils import timezone
import uuid

# Import des modèles de formulaires dynamiques
from .models_formulaires import CategorieFormulaire, ChampFormulaire, ReponseFormulaire


class Fidele(models.Model):
    """Modèle pour les fidèles"""
    
    SEXE_CHOICES = [
        ('M', 'Masculin'),
        ('F', 'Féminin'),
    ]
    
    STATUT_CHOICES = [
        ('actif', 'Actif'),
        ('inactif', 'Inactif'),
        ('suspendu', 'Suspendu'),
    ]
    
    # ID unique généré automatiquement
    id_unique = models.CharField(
        max_length=20,
        unique=True,
        editable=False,
        verbose_name='ID Unique',
        help_text='Identifiant unique généré automatiquement'
    )
    
    # Informations personnelles
    nom = models.CharField(max_length=100, verbose_name='Nom')
    prenom = models.CharField(max_length=100, verbose_name='Prénom')
    date_naissance = models.DateField(verbose_name='Date de naissance', null=True, blank=True)
    lieu_naissance = models.CharField(max_length=200, verbose_name='Lieu de naissance', blank=True)
    sexe = models.CharField(max_length=1, choices=SEXE_CHOICES, verbose_name='Sexe')
    
    # Coordonnées
    adresse = models.TextField(verbose_name='Adresse', blank=True)
    telephone = models.CharField(
        max_length=20,
        validators=[RegexValidator(regex=r'^\+?1?\d{9,15}$', message="Format de téléphone invalide")],
        blank=True,
        verbose_name='Téléphone'
    )
    email = models.EmailField(blank=True, verbose_name='Email')
    
    # Informations additionnelles
    profession = models.CharField(max_length=100, blank=True, verbose_name='Profession')
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='actif',
        verbose_name='Statut'
    )
    
    # Photo
    photo = models.ImageField(
        upload_to='fideles/photos/',
        blank=True,
        null=True,
        verbose_name='Photo'
    )
    
    # Dates
    date_inscription = models.DateTimeField(auto_now_add=True, verbose_name='Date d\'inscription')
    date_modification = models.DateTimeField(auto_now=True, verbose_name='Date de modification')
    
    # Métadonnées
    notes = models.TextField(blank=True, verbose_name='Notes')
    categorie_formulaire = models.ForeignKey(
        CategorieFormulaire,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='fideles',
        verbose_name='Catégorie de formulaire',
        help_text='Catégorie du formulaire utilisé pour l\'inscription (Membre, Enfant, Autre)'
    )
    cree_par = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        related_name='fideles_crees',
        verbose_name='Créé par'
    )
    
    class Meta:
        verbose_name = 'Fidèle'
        verbose_name_plural = 'Fidèles'
        ordering = ['-date_inscription']
        indexes = [
            models.Index(fields=['id_unique']),
            models.Index(fields=['nom', 'prenom']),
            models.Index(fields=['date_inscription']),
        ]
    
    def __str__(self):
        return f"{self.prenom} {self.nom} ({self.id_unique})"
    
    def save(self, *args, **kwargs):
        """Génère un ID unique si c'est un nouvel enregistrement"""
        if not self.id_unique:
            # Génère un ID unique basé sur l'année et un UUID court
            year = timezone.now().year
            unique_part = str(uuid.uuid4())[:8].upper()
            self.id_unique = f"FID{year}{unique_part}"
        super().save(*args, **kwargs)
    
    def get_age(self):
        """Calcule l'âge du fidèle"""
        if self.date_naissance:
            today = timezone.now().date()
            return today.year - self.date_naissance.year - (
                (today.month, today.day) < (self.date_naissance.month, self.date_naissance.day)
            )
        return None
    
    def get_tranche_age(self):
        """Retourne la tranche d'âge"""
        age = self.get_age()
        if age is None:
            return 'Non spécifié'
        if age < 18:
            return '0-17 ans'
        elif age < 30:
            return '18-29 ans'
        elif age < 50:
            return '30-49 ans'
        elif age < 70:
            return '50-69 ans'
        else:
            return '70+ ans'


class HistoriqueModification(models.Model):
    """Historique des modifications des fidèles"""
    
    fidele = models.ForeignKey(Fidele, on_delete=models.CASCADE, related_name='historique')
    utilisateur = models.ForeignKey('accounts.CustomUser', on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=50, verbose_name='Action')
    champ_modifie = models.CharField(max_length=100, blank=True, verbose_name='Champ modifié')
    ancienne_valeur = models.TextField(blank=True, verbose_name='Ancienne valeur')
    nouvelle_valeur = models.TextField(blank=True, verbose_name='Nouvelle valeur')
    date_modification = models.DateTimeField(auto_now_add=True, verbose_name='Date de modification')
    
    class Meta:
        verbose_name = 'Historique de modification'
        verbose_name_plural = 'Historiques de modifications'
        ordering = ['-date_modification']
    
    def __str__(self):
        return f"{self.action} - {self.fidele} - {self.date_modification}"


