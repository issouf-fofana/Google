from django.contrib import admin
from .models import Fidele, HistoriqueModification
from .models_formulaires import CategorieFormulaire, ChampFormulaire, ReponseFormulaire
from .admin_formulaires import (
    CategorieFormulaireAdmin,
    ChampFormulaireAdmin,
    ReponseFormulaireAdmin
)

# Enregistrer les admins de formulaires
admin.site.register(CategorieFormulaire, CategorieFormulaireAdmin)
admin.site.register(ChampFormulaire, ChampFormulaireAdmin)
admin.site.register(ReponseFormulaire, ReponseFormulaireAdmin)


@admin.register(Fidele)
class FideleAdmin(admin.ModelAdmin):
    list_display = ('id_unique', 'nom', 'prenom', 'sexe', 'statut', 'date_inscription', 'cree_par')
    list_filter = ('sexe', 'statut', 'date_inscription')
    search_fields = ('id_unique', 'nom', 'prenom', 'telephone', 'email')
    readonly_fields = ('id_unique', 'date_inscription', 'date_modification')
    fieldsets = (
        ('Identifiant', {
            'fields': ('id_unique',)
        }),
        ('Informations personnelles', {
            'fields': ('nom', 'prenom', 'date_naissance', 'lieu_naissance', 'sexe', 'photo')
        }),
        ('Coordonnées', {
            'fields': ('adresse', 'telephone', 'email')
        }),
        ('Informations additionnelles', {
            'fields': ('profession', 'statut', 'notes')
        }),
        ('Métadonnées', {
            'fields': ('cree_par', 'date_inscription', 'date_modification')
        }),
    )


@admin.register(HistoriqueModification)
class HistoriqueModificationAdmin(admin.ModelAdmin):
    list_display = ('fidele', 'action', 'utilisateur', 'date_modification')
    list_filter = ('action', 'date_modification')
    search_fields = ('fidele__nom', 'fidele__prenom', 'fidele__id_unique')
    readonly_fields = ('fidele', 'utilisateur', 'action', 'champ_modifie', 'ancienne_valeur', 'nouvelle_valeur', 'date_modification')


