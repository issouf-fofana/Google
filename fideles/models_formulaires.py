from django.db import models
from django.core.validators import RegexValidator


class CategorieFormulaire(models.Model):
    """Catégories de formulaires (Membre, Enfant, Modifier)"""
    
    nom = models.CharField(max_length=50, unique=True, verbose_name='Nom de la catégorie')
    description = models.TextField(blank=True, verbose_name='Description')
    ordre = models.IntegerField(default=0, verbose_name='Ordre d\'affichage')
    actif = models.BooleanField(default=True, verbose_name='Actif')
    
    class Meta:
        verbose_name = 'Catégorie de formulaire'
        verbose_name_plural = 'Catégories de formulaires'
        ordering = ['ordre', 'nom']
    
    def __str__(self):
        return self.nom


class ChampFormulaire(models.Model):
    """Champs de formulaire dynamiques créés par l'admin"""
    
    TYPE_CHOICES = [
        ('texte', 'Texte'),
        ('nombre', 'Nombre'),
        ('email', 'Email'),
        ('telephone', 'Téléphone'),
        ('date', 'Date'),
        ('boolean', 'Oui/Non'),
        ('select', 'Sélection unique'),
        ('checkbox', 'Cases à cocher (plusieurs choix)'),
        ('textarea', 'Texte long'),
        ('fichier', 'Fichier (Photo)'),
    ]
    
    categorie = models.ForeignKey(
        CategorieFormulaire,
        on_delete=models.CASCADE,
        related_name='champs',
        verbose_name='Catégorie'
    )
    libelle = models.CharField(max_length=200, verbose_name='Libellé de la question')
    type_champ = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name='Type de champ')
    obligatoire = models.BooleanField(default=False, verbose_name='Obligatoire')
    ordre = models.IntegerField(default=0, verbose_name='Ordre d\'affichage')
    aide = models.TextField(blank=True, verbose_name='Texte d\'aide')
    
    # Pour les champs de type select ou checkbox
    options = models.TextField(
        blank=True,
        verbose_name='Options (une par ligne)',
        help_text='Pour select/checkbox: une option par ligne. Format: A|Option 1'
    )
    
    # Pour les questions liées
    question_parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='questions_enfants',
        verbose_name='Question parente'
    )
    valeur_condition = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Valeur conditionnelle',
        help_text='Si la question parente a cette valeur, afficher ce champ'
    )
    champ_justification = models.BooleanField(
        default=False,
        verbose_name='Champ de justification',
        help_text='Si oui, afficher un champ texte pour justifier'
    )
    
    actif = models.BooleanField(default=True, verbose_name='Actif')
    
    class Meta:
        verbose_name = 'Champ de formulaire'
        verbose_name_plural = 'Champs de formulaires'
        ordering = ['categorie', 'ordre', 'libelle']
    
    def __str__(self):
        return f"{self.categorie.nom} - {self.libelle}"
    
    def get_options_list(self):
        """Retourne les options sous forme de liste"""
        if self.options:
            return [opt.strip() for opt in self.options.split('\n') if opt.strip()]
        return []


class ReponseFormulaire(models.Model):
    """Réponses aux formulaires dynamiques"""
    
    fidele = models.ForeignKey(
        'Fidele',
        on_delete=models.CASCADE,
        related_name='reponses_formulaires',
        verbose_name='Fidèle'
    )
    champ = models.ForeignKey(
        ChampFormulaire,
        on_delete=models.CASCADE,
        related_name='reponses',
        verbose_name='Champ'
    )
    valeur = models.TextField(verbose_name='Valeur de la réponse')
    date_reponse = models.DateTimeField(auto_now_add=True, verbose_name='Date de réponse')
    
    class Meta:
        verbose_name = 'Réponse au formulaire'
        verbose_name_plural = 'Réponses aux formulaires'
        unique_together = ['fidele', 'champ']
        ordering = ['champ__ordre']
    
    def __str__(self):
        return f"{self.fidele} - {self.champ.libelle}: {self.valeur[:50]}"


