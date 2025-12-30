from django.core.management.base import BaseCommand
from fideles.models_formulaires import CategorieFormulaire, ChampFormulaire


class Command(BaseCommand):
    help = 'Crée les formulaires prédéfinis pour membre, enfant et modifier'

    def handle(self, *args, **options):
        # Récupérer les catégories
        try:
            cat_membre = CategorieFormulaire.objects.get(nom__iexact='membre')
            cat_enfant = CategorieFormulaire.objects.get(nom__iexact='enfant')
            cat_autre = CategorieFormulaire.objects.get(nom__iexact='autre')
            cat_modifier = CategorieFormulaire.objects.get(nom__iexact='modifier')
        except CategorieFormulaire.DoesNotExist:
            self.stdout.write(self.style.ERROR('Les catégories n\'existent pas. Exécutez d\'abord: python manage.py create_categories'))
            return
        
        # ========== FORMULAIRE MEMBRE ==========
        champs_membre = [
            {'libelle': 'Nom', 'type': 'texte', 'obligatoire': True, 'ordre': 1},
            {'libelle': 'Prénoms', 'type': 'texte', 'obligatoire': True, 'ordre': 2},
            {'libelle': 'Genre', 'type': 'select', 'obligatoire': True, 'ordre': 3, 
             'options': 'M|Masculin\nF|Féminin'},
            {'libelle': 'Date de naissance', 'type': 'date', 'obligatoire': True, 'ordre': 4},
            {'libelle': 'Lieu de naissance', 'type': 'texte', 'obligatoire': True, 'ordre': 5},
            {'libelle': 'Photo', 'type': 'fichier', 'obligatoire': True, 'ordre': 6, 'aide': 'Téléchargez votre photo (format JPG, PNG, taille max 5MB)'},
            {'libelle': 'Nationalité', 'type': 'texte', 'obligatoire': True, 'ordre': 7},
            {'libelle': 'Ethnie', 'type': 'texte', 'obligatoire': True, 'ordre': 8},
            {'libelle': 'Lieu de résidence (ville, commune, quartier)', 'type': 'textarea', 'obligatoire': True, 'ordre': 9},
            {'libelle': 'Contact', 'type': 'telephone', 'obligatoire': True, 'ordre': 10},
            {'libelle': 'Numéro whatsapp', 'type': 'telephone', 'obligatoire': False, 'ordre': 11},
            {'libelle': 'E-mail', 'type': 'email', 'obligatoire': False, 'ordre': 12},
            {'libelle': 'Situation matrimoniale', 'type': 'select', 'obligatoire': True, 'ordre': 13,
             'options': 'A|Célibataire\nB|Concubin(e)\nC|Marié(e)\nD|Fiancé\nE|Veuf(veuve)'},
            {'libelle': 'Avez-vous des enfants ?', 'type': 'boolean', 'obligatoire': True, 'ordre': 14},
            {'libelle': 'Autres personnes à charge ?', 'type': 'boolean', 'obligatoire': True, 'ordre': 15},
        ]
        
        # Créer les champs pour membre
        for champ_data in champs_membre:
            champ, created = ChampFormulaire.objects.get_or_create(
                categorie=cat_membre,
                libelle=champ_data['libelle'],
                defaults={
                    'type_champ': champ_data['type'],
                    'obligatoire': champ_data['obligatoire'],
                    'ordre': champ_data['ordre'],
                    'options': champ_data.get('options', ''),
                    'actif': True
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Champ "{champ.libelle}" créé pour membre'))
        
        # Créer les questions liées pour membre
        # Question liée: Justifier situation si Concubin(e)
        try:
            champ_situation = ChampFormulaire.objects.get(categorie=cat_membre, libelle='Situation matrimoniale')
            champ_justif, created = ChampFormulaire.objects.get_or_create(
                categorie=cat_membre,
                libelle='Justifier votre situation',
                defaults={
                    'type_champ': 'textarea',
                    'obligatoire': False,
                    'ordre': 16,
                    'question_parent': champ_situation,
                    'valeur_condition': 'Concubin(e)',
                    'champ_justification': True,
                    'actif': True
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Champ lié "{champ_justif.libelle}" créé pour membre'))
        except ChampFormulaire.DoesNotExist:
            pass
        
        # ========== FORMULAIRE ENFANT ==========
        champs_enfant = [
            {'libelle': 'Nom', 'type': 'texte', 'obligatoire': True, 'ordre': 1},
            {'libelle': 'Prénoms', 'type': 'texte', 'obligatoire': True, 'ordre': 2},
            {'libelle': 'Genre', 'type': 'select', 'obligatoire': True, 'ordre': 3,
             'options': 'M|Masculin\nF|Féminin'},
            {'libelle': 'Date de naissance', 'type': 'date', 'obligatoire': True, 'ordre': 4},
            {'libelle': 'Lieu de naissance', 'type': 'texte', 'obligatoire': True, 'ordre': 5},
            {'libelle': 'Photo', 'type': 'fichier', 'obligatoire': True, 'ordre': 6, 'aide': 'Téléchargez la photo de l\'enfant (format JPG, PNG, taille max 5MB)'},
            {'libelle': 'Nom du parent/tuteur', 'type': 'texte', 'obligatoire': True, 'ordre': 7},
            {'libelle': 'Contact du parent/tuteur', 'type': 'telephone', 'obligatoire': True, 'ordre': 8},
            {'libelle': 'E-mail du parent/tuteur', 'type': 'email', 'obligatoire': False, 'ordre': 9},
            {'libelle': 'Adresse', 'type': 'textarea', 'obligatoire': True, 'ordre': 10},
        ]
        
        for champ_data in champs_enfant:
            champ, created = ChampFormulaire.objects.get_or_create(
                categorie=cat_enfant,
                libelle=champ_data['libelle'],
                defaults={
                    'type_champ': champ_data['type'],
                    'obligatoire': champ_data['obligatoire'],
                    'ordre': champ_data['ordre'],
                    'options': champ_data.get('options', ''),
                    'actif': True
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Champ "{champ.libelle}" créé pour enfant'))
        
        # ========== FORMULAIRE AUTRE ==========
        champs_autre = [
            {'libelle': 'Nom', 'type': 'texte', 'obligatoire': True, 'ordre': 1},
            {'libelle': 'Prénoms', 'type': 'texte', 'obligatoire': True, 'ordre': 2},
            {'libelle': 'Genre', 'type': 'select', 'obligatoire': True, 'ordre': 3,
             'options': 'M|Masculin\nF|Féminin'},
            {'libelle': 'Date de naissance', 'type': 'date', 'obligatoire': False, 'ordre': 4},
            {'libelle': 'Lieu de naissance', 'type': 'texte', 'obligatoire': False, 'ordre': 5},
            {'libelle': 'Photo', 'type': 'fichier', 'obligatoire': True, 'ordre': 6, 'aide': 'Téléchargez votre photo (format JPG, PNG, taille max 5MB)'},
            {'libelle': 'Contact', 'type': 'telephone', 'obligatoire': True, 'ordre': 7},
            {'libelle': 'E-mail', 'type': 'email', 'obligatoire': False, 'ordre': 8},
            {'libelle': 'Adresse', 'type': 'textarea', 'obligatoire': False, 'ordre': 9},
        ]
        
        for champ_data in champs_autre:
            champ, created = ChampFormulaire.objects.get_or_create(
                categorie=cat_autre,
                libelle=champ_data['libelle'],
                defaults={
                    'type_champ': champ_data['type'],
                    'obligatoire': champ_data['obligatoire'],
                    'ordre': champ_data['ordre'],
                    'options': champ_data.get('options', ''),
                    'aide': champ_data.get('aide', ''),
                    'actif': True
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Champ "{champ.libelle}" créé pour autre'))
        
        # ========== FORMULAIRE MODIFIER ==========
        champs_modifier = [
            {'libelle': 'Téléphone', 'type': 'telephone', 'obligatoire': False, 'ordre': 1},
            {'libelle': 'E-mail', 'type': 'email', 'obligatoire': False, 'ordre': 2},
            {'libelle': 'Adresse', 'type': 'textarea', 'obligatoire': False, 'ordre': 3},
            {'libelle': 'Profession', 'type': 'texte', 'obligatoire': False, 'ordre': 4},
            {'libelle': 'Souhaitez-vous mettre à jour votre situation familiale ?', 'type': 'boolean', 'obligatoire': False, 'ordre': 5},
        ]
        
        for champ_data in champs_modifier:
            champ, created = ChampFormulaire.objects.get_or_create(
                categorie=cat_modifier,
                libelle=champ_data['libelle'],
                defaults={
                    'type_champ': champ_data['type'],
                    'obligatoire': champ_data['obligatoire'],
                    'ordre': champ_data['ordre'],
                    'options': champ_data.get('options', ''),
                    'actif': True
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Champ "{champ.libelle}" créé pour modifier'))
        
        # Question liée pour modifier
        try:
            champ_situation_fam = ChampFormulaire.objects.get(categorie=cat_modifier, libelle='Souhaitez-vous mettre à jour votre situation familiale ?')
            champ_situation_det, created = ChampFormulaire.objects.get_or_create(
                categorie=cat_modifier,
                libelle='Nouvelle situation familiale',
                defaults={
                    'type_champ': 'select',
                    'obligatoire': False,
                    'ordre': 6,
                    'options': 'A|Célibataire\nB|Concubin(e)\nC|Marié(e)\nD|Fiancé\nE|Veuf(veuve)',
                    'question_parent': champ_situation_fam,
                    'valeur_condition': 'Oui',
                    'actif': True
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Champ lié "{champ_situation_det.libelle}" créé pour modifier'))
        except ChampFormulaire.DoesNotExist:
            pass
        
        self.stdout.write(self.style.SUCCESS('\n✅ Formulaires prédéfinis créés avec succès!'))


