from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, HTML
from .models import Fidele


class FideleForm(forms.ModelForm):
    """Formulaire pour créer/modifier un fidèle"""
    
    class Meta:
        model = Fidele
        fields = [
            'nom', 'prenom', 'date_naissance', 'lieu_naissance', 'sexe',
            'adresse', 'telephone', 'email', 'profession', 'statut', 'photo', 'notes'
        ]
        widgets = {
            'date_naissance': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'adresse': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            HTML('<h5 class="mb-4">Informations personnelles</h5>'),
            Row(
                Column('nom', css_class='form-group col-md-6 mb-3'),
                Column('prenom', css_class='form-group col-md-6 mb-3'),
            ),
            Row(
                Column('date_naissance', css_class='form-group col-md-4 mb-3'),
                Column('lieu_naissance', css_class='form-group col-md-4 mb-3'),
                Column('sexe', css_class='form-group col-md-4 mb-3'),
            ),
            Row(
                Column('photo', css_class='form-group col-md-12 mb-3'),
            ),
            HTML('<h5 class="mb-4 mt-4">Coordonnées</h5>'),
            Row(
                Column('adresse', css_class='form-group col-md-12 mb-3'),
            ),
            Row(
                Column('telephone', css_class='form-group col-md-6 mb-3'),
                Column('email', css_class='form-group col-md-6 mb-3'),
            ),
            HTML('<h5 class="mb-4 mt-4">Informations additionnelles</h5>'),
            Row(
                Column('profession', css_class='form-group col-md-6 mb-3'),
                Column('statut', css_class='form-group col-md-6 mb-3'),
            ),
            Row(
                Column('notes', css_class='form-group col-md-12 mb-3'),
            ),
            Submit('submit', 'Enregistrer', css_class='btn-primary btn-lg')
        )
        
        # Champs obligatoires
        self.fields['nom'].required = True
        self.fields['prenom'].required = True
        self.fields['sexe'].required = True
        
        # Rendre la photo obligatoire lors de la création (pas lors de la modification)
        if not self.instance.pk:  # Si c'est une création (pas de pk)
            self.fields['photo'].required = True
            self.fields['photo'].help_text = 'La photo est obligatoire pour créer un nouveau fidèle'


class RechercheFideleForm(forms.Form):
    """Formulaire de recherche avancée"""
    
    recherche = forms.CharField(
        required=False,
        label='Recherche',
        widget=forms.TextInput(attrs={'placeholder': 'Nom, prénom, ID unique, téléphone...'})
    )
    sexe = forms.ChoiceField(
        choices=[('', 'Tous')] + Fidele.SEXE_CHOICES,
        required=False,
        label='Sexe'
    )
    statut = forms.ChoiceField(
        choices=[('', 'Tous')] + Fidele.STATUT_CHOICES,
        required=False,
        label='Statut'
    )
    date_debut = forms.DateField(
        required=False,
        label='Date début',
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    date_fin = forms.DateField(
        required=False,
        label='Date fin',
        widget=forms.DateInput(attrs={'type': 'date'})
    )


