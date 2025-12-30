from django.core.management.base import BaseCommand
from fideles.models_formulaires import CategorieFormulaire


class Command(BaseCommand):
    help = 'Crée les catégories de formulaires initiales (membre, enfant, modifier)'

    def handle(self, *args, **options):
        categories = [
            {'nom': 'membre', 'description': 'Formulaire d\'enregistrement pour les membres', 'ordre': 1},
            {'nom': 'enfant', 'description': 'Formulaire d\'enregistrement pour les enfants', 'ordre': 2},
            {'nom': 'autre', 'description': 'Formulaire d\'enregistrement pour autres catégories', 'ordre': 3},
            {'nom': 'modifier', 'description': 'Formulaire de modification des informations', 'ordre': 4},
        ]
        
        for cat_data in categories:
            cat, created = CategorieFormulaire.objects.get_or_create(
                nom=cat_data['nom'],
                defaults={
                    'description': cat_data['description'],
                    'ordre': cat_data['ordre'],
                    'actif': True
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Catégorie "{cat.nom}" créée avec succès'))
            else:
                self.stdout.write(self.style.WARNING(f'Catégorie "{cat.nom}" existe déjà'))
        
        self.stdout.write(self.style.SUCCESS('Catégories initialisées avec succès!'))


