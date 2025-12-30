from django.contrib import admin
from .models_formulaires import CategorieFormulaire, ChampFormulaire, ReponseFormulaire


class CategorieFormulaireAdmin(admin.ModelAdmin):
    list_display = ('nom', 'description', 'ordre', 'actif')
    list_filter = ('actif',)
    search_fields = ('nom', 'description')
    ordering = ('ordre', 'nom')


class ChampFormulaireAdmin(admin.ModelAdmin):
    list_display = ('libelle', 'categorie', 'type_champ', 'obligatoire', 'ordre', 'actif', 'question_parent')
    list_filter = ('categorie', 'type_champ', 'obligatoire', 'actif', 'question_parent')
    search_fields = ('libelle', 'aide')
    ordering = ('categorie', 'ordre', 'libelle')
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('categorie', 'libelle', 'type_champ', 'obligatoire', 'ordre', 'actif')
        }),
        ('Aide et options', {
            'fields': ('aide', 'options'),
            'description': 'Pour les champs select/checkbox: une option par ligne. Format: A|Option 1 ou simplement Option 1'
        }),
        ('Question liée', {
            'fields': ('question_parent', 'valeur_condition', 'champ_justification'),
            'description': 'Si ce champ dépend d\'une autre question, sélectionnez la question parente et la valeur conditionnelle.'
        }),
    )
    
    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        # Filtrer les questions parentes pour éviter les références circulaires
        if obj:
            form.base_fields['question_parent'].queryset = ChampFormulaire.objects.exclude(id=obj.id)
        return form


class ReponseFormulaireAdmin(admin.ModelAdmin):
    list_display = ('fidele', 'champ', 'valeur', 'date_reponse')
    list_filter = ('champ__categorie', 'date_reponse')
    search_fields = ('fidele__nom', 'fidele__prenom', 'fidele__id_unique', 'champ__libelle', 'valeur')
    readonly_fields = ('date_reponse',)
    ordering = ('-date_reponse',)

