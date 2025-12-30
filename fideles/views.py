from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_http_methods
from django.urls import reverse
from django import forms
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from .models import Fidele, HistoriqueModification
from .models_formulaires import CategorieFormulaire, ChampFormulaire, ReponseFormulaire
from .forms import FideleForm, RechercheFideleForm
from .utils import generate_carte_pdf, generate_qr_code
import json
import base64
from io import BytesIO


@login_required
def liste_fideles(request):
    """Liste des fidèles avec recherche et filtres"""
    form = RechercheFideleForm(request.GET)
    fideles = Fidele.objects.all()
    
    # Recherche
    if form.is_valid():
        recherche = form.cleaned_data.get('recherche')
        if recherche:
            fideles = fideles.filter(
                Q(nom__icontains=recherche) |
                Q(prenom__icontains=recherche) |
                Q(id_unique__icontains=recherche) |
                Q(telephone__icontains=recherche) |
                Q(email__icontains=recherche)
            )
        
        # Filtres
        sexe = form.cleaned_data.get('sexe')
        if sexe:
            fideles = fideles.filter(sexe=sexe)
        
        statut = form.cleaned_data.get('statut')
        if statut:
            fideles = fideles.filter(statut=statut)
        
        date_debut = form.cleaned_data.get('date_debut')
        date_fin = form.cleaned_data.get('date_fin')
        if date_debut:
            fideles = fideles.filter(date_inscription__date__gte=date_debut)
        if date_fin:
            fideles = fideles.filter(date_inscription__date__lte=date_fin)
    
    # Pagination
    paginator = Paginator(fideles, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'form': form,
        'total': fideles.count(),
    }
    return render(request, 'fideles/liste.html', context)


@login_required
def creer_fidele(request):
    """Créer un nouveau fidèle"""
    if not request.user.can_create():
        messages.error(request, 'Vous n\'avez pas la permission de créer un fidèle.')
        return redirect('fideles:liste')
    
    if request.method == 'POST':
        form = FideleForm(request.POST, request.FILES)
        if form.is_valid():
            fidele = form.save(commit=False)
            fidele.cree_par = request.user
            fidele.save()
            
            # Créer l'historique
            HistoriqueModification.objects.create(
                fidele=fidele,
                utilisateur=request.user,
                action='Création',
                nouvelle_valeur=f'Fidèle créé: {fidele}'
            )
            
            messages.success(request, f'Fidèle {fidele} créé avec succès!')
            return redirect('fideles:detail', pk=fidele.pk)
    else:
        form = FideleForm()
    
    return render(request, 'fideles/formulaire.html', {'form': form, 'titre': 'Créer un fidèle'})


@login_required
def modifier_fidele(request, pk):
    """Modifier un fidèle existant"""
    fidele = get_object_or_404(Fidele, pk=pk)
    
    if not request.user.can_edit():
        messages.error(request, 'Vous n\'avez pas la permission de modifier un fidèle.')
        return redirect('fideles:detail', pk=pk)
    
    if request.method == 'POST':
        form = FideleForm(request.POST, request.FILES, instance=fidele)
        if form.is_valid():
            # Enregistrer les anciennes valeurs pour l'historique
            anciennes_valeurs = {}
            for field in form.changed_data:
                anciennes_valeurs[field] = str(getattr(fidele, field))
            
            form.save()
            
            # Créer l'historique pour chaque champ modifié
            for field in form.changed_data:
                HistoriqueModification.objects.create(
                    fidele=fidele,
                    utilisateur=request.user,
                    action='Modification',
                    champ_modifie=field,
                    ancienne_valeur=anciennes_valeurs.get(field, ''),
                    nouvelle_valeur=str(getattr(fidele, field))
                )
            
            messages.success(request, f'Fidèle {fidele} modifié avec succès!')
            return redirect('fideles:detail', pk=fidele.pk)
    else:
        form = FideleForm(instance=fidele)
    
    return render(request, 'fideles/formulaire.html', {
        'form': form,
        'fidele': fidele,
        'titre': f'Modifier {fidele}'
    })


@login_required
def detail_fidele(request, pk):
    """Détails d'un fidèle"""
    fidele = get_object_or_404(Fidele, pk=pk)
    historique = fidele.historique.all()[:10]  # 10 dernières modifications
    
    context = {
        'fidele': fidele,
        'historique': historique,
    }
    return render(request, 'fideles/detail.html', context)


@login_required
@require_http_methods(["POST"])
def supprimer_fidele(request, pk):
    """Supprimer un fidèle"""
    fidele = get_object_or_404(Fidele, pk=pk)
    
    if not request.user.can_delete():
        messages.error(request, 'Vous n\'avez pas la permission de supprimer un fidèle.')
        return redirect('fideles:detail', pk=pk)
    
    nom = str(fidele)
    fidele.delete()
    messages.success(request, f'Fidèle {nom} supprimé avec succès!')
    return redirect('fideles:liste')


@login_required
def generer_carte(request, pk):
    """Générer et télécharger la carte d'un fidèle"""
    fidele = get_object_or_404(Fidele, pk=pk)
    
    try:
        pdf_buffer = generate_carte_pdf(fidele, request=request)
        response = HttpResponse(pdf_buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="carte_{fidele.id_unique}.pdf"'
        return response
    except Exception as e:
        messages.error(request, f'Erreur lors de la génération de la carte: {str(e)}')
        return redirect('fideles:detail', pk=pk)


def inscription_public(request):
    """Formulaire public d'inscription (sans authentification)"""
    if request.method == 'POST':
        form = FideleForm(request.POST, request.FILES)
        if form.is_valid():
            fidele = form.save(commit=False)
            # Pas de cree_par pour les inscriptions publiques
            fidele.cree_par = None
            # Statut par défaut pour les inscriptions publiques
            fidele.statut = 'actif'
            fidele.save()
            
            # Créer l'historique
            HistoriqueModification.objects.create(
                fidele=fidele,
                utilisateur=None,
                action='Inscription publique',
                nouvelle_valeur=f'Fidèle inscrit via formulaire public: {fidele}'
            )
            
            # Générer automatiquement la carte et rediriger vers la page de succès
            return redirect('fideles:inscription_success', id_unique=fidele.id_unique)
        else:
            # Afficher les erreurs de validation
            messages.error(request, 'Veuillez corriger les erreurs dans le formulaire.')
    else:
        form = FideleForm()
        # Masquer certains champs pour le formulaire public
        form.fields['statut'].widget = forms.HiddenInput()
        form.fields['notes'].widget = forms.HiddenInput()
        # Valeur par défaut pour statut
        form.fields['statut'].initial = 'actif'
    
    return render(request, 'fideles/inscription_public.html', {
        'form': form,
        'titre': 'Inscription - TRANSFIGURATION'
    })


def inscription_success(request, id_unique):
    """Page de succès après inscription publique avec affichage de la carte"""
    fidele = get_object_or_404(Fidele, id_unique=id_unique)
    
    # Générer le QR code pour la carte
    qr_code_url = None
    try:
        qr_img = generate_qr_code(fidele, size=100, request=request)
        buffer = BytesIO()
        qr_img.save(buffer, format='PNG')
        buffer.seek(0)
        qr_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        qr_code_url = f"data:image/png;base64,{qr_base64}"
    except Exception as e:
        # Logger l'erreur pour debug
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Erreur génération QR code: {str(e)}")
        qr_code_url = None
    
    # Préparer les données d'affichage pour la carte (depuis le modèle ou les réponses)
    display_nom = fidele.nom or ''
    display_prenom = fidele.prenom or ''
    display_commune = None
    display_sexe = fidele.sexe or ''
    display_telephone = fidele.telephone or ''
    
    # Si les champs sont vides, chercher dans les réponses du formulaire (recherche flexible)
    for reponse in fidele.reponses_formulaires.all():
        champ_libelle_lower = reponse.champ.libelle.lower()
        valeur = reponse.valeur or ''
        
        # Nom - chercher "nom" dans le libellé
        if not display_nom and ('nom' in champ_libelle_lower or 'name' in champ_libelle_lower):
            # Exclure les champs qui ne sont pas vraiment le nom (comme "nom du parent")
            if 'parent' not in champ_libelle_lower and 'tuteur' not in champ_libelle_lower:
                display_nom = valeur
        
        # Prénom - chercher "prénom" dans le libellé
        if not display_prenom and ('prénom' in champ_libelle_lower or 'prenom' in champ_libelle_lower or 'prénoms' in champ_libelle_lower or 'first name' in champ_libelle_lower):
            display_prenom = valeur
        
        # Sexe - chercher "sexe" ou "genre" dans le libellé
        if not display_sexe and ('sexe' in champ_libelle_lower or 'genre' in champ_libelle_lower or 'gender' in champ_libelle_lower):
            display_sexe = valeur
        
        # Téléphone - chercher "téléphone", "phone", "contact", "numéro" dans le libellé
        if not display_telephone and ('téléphone' in champ_libelle_lower or 'telephone' in champ_libelle_lower or 'phone' in champ_libelle_lower or 'contact' in champ_libelle_lower or ('numéro' in champ_libelle_lower and 'téléphone' not in champ_libelle_lower) or ('numero' in champ_libelle_lower and 'telephone' not in champ_libelle_lower)):
            display_telephone = valeur
        
        # Commune / Lieu d'habitation
        if not display_commune and ('commune' in champ_libelle_lower or 'lieu d\'habitation' in champ_libelle_lower or 'lieu habitation' in champ_libelle_lower or 'ville' in champ_libelle_lower or ('adresse' in champ_libelle_lower and 'email' not in champ_libelle_lower) or 'residence' in champ_libelle_lower):
            display_commune = valeur
    
    context = {
        'fidele': fidele,
        'qr_code_url': qr_code_url,
        'display_nom': display_nom,
        'display_prenom': display_prenom,
        'display_sexe': display_sexe,
        'display_telephone': display_telephone,
        'display_commune': display_commune,
    }
    return render(request, 'fideles/inscription_success.html', context)


def public_detail(request, id_unique):
    """Page publique pour afficher les infos d'un fidèle via QR code (sans authentification)"""
    fidele = get_object_or_404(Fidele, id_unique=id_unique)
    
    context = {
        'fidele': fidele,
    }
    return render(request, 'fideles/public_detail.html', context)


def generer_carte_public(request, id_unique):
    """Générer et télécharger la carte d'un fidèle (accès public)"""
    fidele = get_object_or_404(Fidele, id_unique=id_unique)
    
    try:
        pdf_buffer = generate_carte_pdf(fidele, request=request)
        response = HttpResponse(pdf_buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="badge_{fidele.id_unique}.pdf"'
        return response
    except Exception as e:
        return HttpResponse(f'Erreur lors de la génération de la carte: {str(e)}', status=500)


def apercu_carte_public(request, id_unique):
    """Aperçu de la carte dans un iframe (sans téléchargement automatique)"""
    fidele = get_object_or_404(Fidele, id_unique=id_unique)
    
    try:
        pdf_buffer = generate_carte_pdf(fidele, request=request)
        response = HttpResponse(pdf_buffer.getvalue(), content_type='application/pdf')
        # Utiliser 'inline' au lieu de 'attachment' pour afficher dans l'iframe
        response['Content-Disposition'] = f'inline; filename="badge_{fidele.id_unique}.pdf"'
        # Empêcher le cache pour éviter les téléchargements automatiques
        response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response['Pragma'] = 'no-cache'
        response['Expires'] = '0'
        # Headers pour permettre l'affichage dans iframe
        response['X-Frame-Options'] = 'SAMEORIGIN'
        return response
    except Exception as e:
        return HttpResponse(f'Erreur lors de la génération de la carte: {str(e)}', status=500)


def apercu_carte_html(request, id_unique):
    """Page HTML pour afficher la carte en template (contourne les restrictions iframe)"""
    from .utils import generate_qr_code
    import base64
    from io import BytesIO
    
    fidele = get_object_or_404(Fidele, id_unique=id_unique)
    
    # Générer le QR code
    qr_code_url = None
    try:
        qr_img = generate_qr_code(fidele, size=100, request=request)
        buffer = BytesIO()
        qr_img.save(buffer, format='PNG')
        qr_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        qr_code_url = f"data:image/png;base64,{qr_base64}"
    except Exception as e:
        pass
    
    # Préparer les données d'affichage pour la carte (depuis le modèle ou les réponses)
    display_nom = fidele.nom or ''
    display_prenom = fidele.prenom or ''
    display_commune = None
    display_sexe = fidele.sexe or ''
    display_telephone = fidele.telephone or ''
    
    # Si les champs sont vides, chercher dans les réponses du formulaire (recherche flexible)
    for reponse in fidele.reponses_formulaires.all():
        champ_libelle_lower = reponse.champ.libelle.lower()
        valeur = reponse.valeur or ''
        
        # Nom - chercher "nom" dans le libellé
        if not display_nom and ('nom' in champ_libelle_lower or 'name' in champ_libelle_lower):
            # Exclure les champs qui ne sont pas vraiment le nom (comme "nom du parent")
            if 'parent' not in champ_libelle_lower and 'tuteur' not in champ_libelle_lower:
                display_nom = valeur
        
        # Prénom - chercher "prénom" dans le libellé
        if not display_prenom and ('prénom' in champ_libelle_lower or 'prenom' in champ_libelle_lower or 'prénoms' in champ_libelle_lower or 'first name' in champ_libelle_lower):
            display_prenom = valeur
        
        # Sexe - chercher "sexe" ou "genre" dans le libellé
        if not display_sexe and ('sexe' in champ_libelle_lower or 'genre' in champ_libelle_lower or 'gender' in champ_libelle_lower):
            display_sexe = valeur
        
        # Téléphone - chercher "téléphone", "phone", "contact", "numéro" dans le libellé
        if not display_telephone and ('téléphone' in champ_libelle_lower or 'telephone' in champ_libelle_lower or 'phone' in champ_libelle_lower or 'contact' in champ_libelle_lower or ('numéro' in champ_libelle_lower and 'téléphone' not in champ_libelle_lower) or ('numero' in champ_libelle_lower and 'telephone' not in champ_libelle_lower)):
            display_telephone = valeur
        
        # Commune / Lieu d'habitation
        if not display_commune and ('commune' in champ_libelle_lower or 'lieu d\'habitation' in champ_libelle_lower or 'lieu habitation' in champ_libelle_lower or 'ville' in champ_libelle_lower or ('adresse' in champ_libelle_lower and 'email' not in champ_libelle_lower) or 'residence' in champ_libelle_lower):
            display_commune = valeur
    
    context = {
        'fidele': fidele,
        'qr_code_url': qr_code_url,
        'display_nom': display_nom,
        'display_prenom': display_prenom,
        'display_sexe': display_sexe,
        'display_telephone': display_telephone,
        'display_commune': display_commune,
    }
    return render(request, 'fideles/carte_display_v2.html', context)


def formulaire_public(request, categorie):
    """Formulaire public dynamique selon la catégorie (membre, enfant)"""
    # Récupérer ou créer la catégorie
    try:
        cat = CategorieFormulaire.objects.get(nom__iexact=categorie)
    except CategorieFormulaire.DoesNotExist:
        messages.error(request, f'Catégorie "{categorie}" non trouvée.')
        return redirect('dashboard:accueil_public')
    
    # Récupérer les champs actifs de cette catégorie
    champs = ChampFormulaire.objects.filter(
        categorie=cat,
        actif=True
    ).order_by('ordre')
    
    if request.method == 'POST':
        # Créer le fidèle de base
        fidele = Fidele()
        fidele.cree_par = None
        fidele.statut = 'actif'
        
        # Traiter les réponses
        erreurs = []
        reponses_data = {}
        
        for champ in champs:
            # Vérifier si le champ doit être affiché (question liée)
            if champ.question_parent:
                parent_valeur = request.POST.get(f'champ_{champ.question_parent.id}', '')
                if parent_valeur != champ.valeur_condition:
                    continue
            
            # Traitement spécial pour les fichiers (photos)
            if champ.type_champ == 'fichier':
                # Les fichiers sont dans request.FILES, pas dans request.POST
                if f'champ_{champ.id}' in request.FILES:
                    uploaded_file = request.FILES[f'champ_{champ.id}']
                    # Sauvegarder la photo dans le modèle Fidele
                    fidele.photo = uploaded_file
                    reponses_data[champ.id] = f'Photo: {uploaded_file.name}'
                elif champ.obligatoire:
                    erreurs.append(f'Le champ "{champ.libelle}" est obligatoire.')
                continue
            
            valeur = request.POST.get(f'champ_{champ.id}', '')
            
            # Validation
            if champ.obligatoire and not valeur:
                erreurs.append(f'Le champ "{champ.libelle}" est obligatoire.')
                continue
            
            # Traitement selon le type
            if champ.type_champ == 'boolean':
                valeur = 'Oui' if valeur == 'on' or valeur == 'true' else 'Non'
            elif champ.type_champ == 'checkbox':
                valeurs = request.POST.getlist(f'champ_{champ.id}')
                valeur = ', '.join(valeurs)
            
            reponses_data[champ.id] = valeur
            
            # Mapper les champs standards vers le modèle Fidele
            if champ.libelle.lower() in ['nom', 'name']:
                fidele.nom = valeur
            elif champ.libelle.lower() in ['prénom', 'prénoms', 'prenom', 'first name']:
                fidele.prenom = valeur
            elif champ.libelle.lower() in ['sexe', 'genre', 'gender']:
                if valeur.upper().startswith('M'):
                    fidele.sexe = 'M'
                elif valeur.upper().startswith('F'):
                    fidele.sexe = 'F'
            elif champ.libelle.lower() in ['date de naissance', 'date naissance', 'birthday']:
                try:
                    from datetime import datetime
                    fidele.date_naissance = datetime.strptime(valeur, '%Y-%m-%d').date()
                except:
                    pass
            elif champ.libelle.lower() in ['lieu de naissance', 'lieu naissance', 'birth place']:
                fidele.lieu_naissance = valeur
            elif champ.libelle.lower() in ['téléphone', 'telephone', 'phone', 'contact']:
                fidele.telephone = valeur
            elif champ.libelle.lower() in ['email', 'e-mail', 'courriel']:
                fidele.email = valeur
            elif champ.libelle.lower() in ['adresse', 'address', 'lieu de résidence']:
                fidele.adresse = valeur
        
        # Vérifier que la photo est toujours présente (obligatoire pour tous les nouveaux fidèles)
        # La photo doit être uploadée soit via un champ de type 'fichier', soit directement via 'photo'
        photo_uploaded = bool(fidele.photo)  # Vérifier si la photo a déjà été assignée dans la boucle ci-dessus
        
        # Vérifier aussi si une photo a été uploadée directement via le champ 'photo'
        if 'photo' in request.FILES:
            photo_uploaded = True
            fidele.photo = request.FILES['photo']
        
        # La photo est obligatoire pour tous les nouveaux fidèles
        if not photo_uploaded:
            erreurs.append('La photo est obligatoire. Veuillez télécharger une photo.')
        
        if erreurs:
            for erreur in erreurs:
                messages.error(request, erreur)
        else:
            # Sauvegarder la catégorie du formulaire avec le fidèle
            fidele.categorie_formulaire = cat
            
            # Sauvegarder le fidèle
            fidele.save()
            
            # Sauvegarder les réponses
            for champ_id, valeur in reponses_data.items():
                champ = ChampFormulaire.objects.get(id=champ_id)
                ReponseFormulaire.objects.update_or_create(
                    fidele=fidele,
                    champ=champ,
                    defaults={'valeur': valeur}
                )
            
            # Créer l'historique
            HistoriqueModification.objects.create(
                fidele=fidele,
                utilisateur=None,
                action=f'Inscription publique - {cat.nom}',
                nouvelle_valeur=f'Fidèle inscrit via formulaire {cat.nom}: {fidele}'
            )
            
            messages.success(request, f'Inscription réussie ! Votre ID unique est : {fidele.id_unique}')
            return redirect('fideles:inscription_success', id_unique=fidele.id_unique)
    
    context = {
        'categorie': cat,
        'champs': champs,
    }
    return render(request, 'fideles/formulaire_dynamique.html', context)


def modifier_info(request):
    """Page pour saisir l'ID et modifier les informations"""
    if request.method == 'POST':
        id_unique = request.POST.get('id_unique', '').strip()
        if id_unique:
            try:
                fidele = Fidele.objects.get(id_unique=id_unique)
                return redirect('fideles:modifier_info_form', id_unique=id_unique)
            except Fidele.DoesNotExist:
                messages.error(request, 'ID unique non trouvé. Vérifiez votre ID et réessayez.')
        else:
            messages.error(request, 'Veuillez entrer votre ID unique.')
    
    return render(request, 'fideles/modifier_info_id.html')


def modifier_info_form(request, id_unique):
    """Formulaire de modification des informations avec ID"""
    from .utils import generate_qr_code
    import base64
    from io import BytesIO
    
    fidele = get_object_or_404(Fidele, id_unique=id_unique)
    
    # Récupérer les informations depuis les réponses du formulaire si elles ne sont pas dans le modèle
    # et les mettre à jour dans le modèle Fidele pour l'affichage
    fields_to_update = []
    for reponse in fidele.reponses_formulaires.all():
        champ_libelle_lower = reponse.champ.libelle.lower()
        if champ_libelle_lower in ['nom', 'name'] and not fidele.nom:
            fidele.nom = reponse.valeur
            fields_to_update.append('nom')
        elif champ_libelle_lower in ['prénoms', 'prénom', 'prenom', 'first name'] and not fidele.prenom:
            fidele.prenom = reponse.valeur
            fields_to_update.append('prenom')
        elif champ_libelle_lower in ['date de naissance', 'date naissance'] and not fidele.date_naissance:
            try:
                from datetime import datetime
                if isinstance(reponse.valeur, str):
                    fidele.date_naissance = datetime.strptime(reponse.valeur, '%Y-%m-%d').date()
                    fields_to_update.append('date_naissance')
            except:
                pass
        elif champ_libelle_lower in ['lieu de naissance', 'lieu naissance'] and not fidele.lieu_naissance:
            fidele.lieu_naissance = reponse.valeur
            fields_to_update.append('lieu_naissance')
        elif champ_libelle_lower in ['téléphone', 'telephone', 'phone', 'contact'] and not fidele.telephone:
            fidele.telephone = reponse.valeur
            fields_to_update.append('telephone')
        elif champ_libelle_lower in ['email', 'e-mail'] and not fidele.email:
            fidele.email = reponse.valeur
            fields_to_update.append('email')
        elif champ_libelle_lower in ['adresse', 'address', 'lieu de résidence'] and not fidele.adresse:
            fidele.adresse = reponse.valeur
            fields_to_update.append('adresse')
    
    # Sauvegarder les mises à jour si nécessaire
    if request.method != 'POST' and fields_to_update:
        fidele.save(update_fields=fields_to_update)
    
    # Générer le QR code pour la carte
    qr_code_url = None
    try:
        qr_img = generate_qr_code(fidele, size=100, request=request)
        buffer = BytesIO()
        qr_img.save(buffer, format='PNG')
        qr_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        qr_code_url = f"data:image/png;base64,{qr_base64}"
    except Exception as e:
        pass
    
    # Récupérer la catégorie "modifier"
    cat = None
    champs = []
    try:
        cat = CategorieFormulaire.objects.get(nom__iexact='modifier')
        champs = ChampFormulaire.objects.filter(
            categorie=cat,
            actif=True
        ).order_by('ordre')
    except CategorieFormulaire.DoesNotExist:
        pass
    
    # Récupérer les réponses existantes
    reponses_existantes = {}
    for reponse in fidele.reponses_formulaires.all():
        reponses_existantes[reponse.champ.id] = reponse.valeur
    
    # Préparer les données d'affichage pour la carte (depuis le modèle ou les réponses)
    display_nom = fidele.nom or ''
    display_prenom = fidele.prenom or ''
    display_commune = None
    display_sexe = fidele.sexe or ''
    display_telephone = fidele.telephone or ''
    
    # Si les champs sont vides, chercher dans les réponses du formulaire (recherche flexible)
    for reponse in fidele.reponses_formulaires.all():
        champ_libelle_lower = reponse.champ.libelle.lower()
        valeur = reponse.valeur or ''
        
        # Nom - chercher "nom" dans le libellé
        if not display_nom and ('nom' in champ_libelle_lower or 'name' in champ_libelle_lower):
            # Exclure les champs qui ne sont pas vraiment le nom (comme "nom du parent")
            if 'parent' not in champ_libelle_lower and 'tuteur' not in champ_libelle_lower:
                display_nom = valeur
        
        # Prénom - chercher "prénom" dans le libellé
        if not display_prenom and ('prénom' in champ_libelle_lower or 'prenom' in champ_libelle_lower or 'prénoms' in champ_libelle_lower or 'first name' in champ_libelle_lower):
            display_prenom = valeur
        
        # Sexe - chercher "sexe" ou "genre" dans le libellé
        if not display_sexe and ('sexe' in champ_libelle_lower or 'genre' in champ_libelle_lower or 'gender' in champ_libelle_lower):
            display_sexe = valeur
        
        # Téléphone - chercher "téléphone", "phone", "contact", "numéro" dans le libellé
        if not display_telephone and ('téléphone' in champ_libelle_lower or 'telephone' in champ_libelle_lower or 'phone' in champ_libelle_lower or 'contact' in champ_libelle_lower or ('numéro' in champ_libelle_lower and 'téléphone' not in champ_libelle_lower) or ('numero' in champ_libelle_lower and 'telephone' not in champ_libelle_lower)):
            display_telephone = valeur
        
        # Commune / Lieu d'habitation
        if not display_commune and ('commune' in champ_libelle_lower or 'lieu d\'habitation' in champ_libelle_lower or 'lieu habitation' in champ_libelle_lower or 'ville' in champ_libelle_lower or ('adresse' in champ_libelle_lower and 'email' not in champ_libelle_lower) or 'residence' in champ_libelle_lower):
            display_commune = valeur
    
    if request.method == 'POST':
        # Vérifier si c'est une mise à jour des informations principales
        if request.POST.get('action') == 'update_main_info':
            # Mettre à jour les champs principaux
            fidele.prenom = request.POST.get('prenom', '').strip()
            fidele.nom = request.POST.get('nom', '').strip()
            
            date_naissance = request.POST.get('date_naissance', '')
            if date_naissance:
                try:
                    from datetime import datetime
                    fidele.date_naissance = datetime.strptime(date_naissance, '%Y-%m-%d').date()
                except:
                    pass
            
            fidele.lieu_naissance = request.POST.get('lieu_naissance', '').strip()
            fidele.sexe = request.POST.get('sexe', '')
            fidele.telephone = request.POST.get('telephone', '').strip()
            fidele.email = request.POST.get('email', '').strip()
            fidele.adresse = request.POST.get('adresse', '').strip()
            fidele.profession = request.POST.get('profession', '').strip()
            fidele.notes = request.POST.get('notes', '').strip()
            
            fidele.save()
            
            # Créer l'historique
            HistoriqueModification.objects.create(
                fidele=fidele,
                utilisateur=None,
                action='Modification des informations principales',
                nouvelle_valeur=f'Informations principales mises à jour: {fidele}'
            )
            
            messages.success(request, 'Vos informations principales ont été mises à jour avec succès !')
            return redirect('fideles:modifier_info_form', id_unique=id_unique)
        
        # Vérifier si c'est une mise à jour des informations complémentaires
        if request.POST.get('action') == 'update_complementary':
            # Mettre à jour les réponses aux formulaires dynamiques
            for reponse in fidele.reponses_formulaires.all():
                champ_id = reponse.champ.id
                valeur = request.POST.get(f'complementary_{champ_id}', '').strip()
                if valeur:
                    reponse.valeur = valeur
                    reponse.save()
            
            messages.success(request, 'Vos informations complémentaires ont été mises à jour avec succès !')
            return redirect('fideles:modifier_info_form', id_unique=id_unique)
        
        # Vérifier si c'est une mise à jour de photo
        if request.POST.get('action') == 'update_photo':
            if 'photo' in request.FILES:
                photo_file = request.FILES['photo']
                # Valider le type de fichier
                if photo_file.content_type.startswith('image/'):
                    # Valider la taille (max 5MB)
                    if photo_file.size <= 5 * 1024 * 1024:  # 5MB
                        # Supprimer l'ancienne photo si elle existe
                        if fidele.photo:
                            try:
                                import os
                                if os.path.isfile(fidele.photo.path):
                                    os.remove(fidele.photo.path)
                            except:
                                pass
                        # Sauvegarder la nouvelle photo
                        fidele.photo = photo_file
                        fidele.save()
                        
                        # Créer l'historique
                        HistoriqueModification.objects.create(
                            fidele=fidele,
                            utilisateur=None,
                            action='Modification de la photo',
                            nouvelle_valeur=f'Photo mise à jour pour {fidele}'
                        )
                        
                        messages.success(request, 'Votre photo a été mise à jour avec succès !')
                    else:
                        messages.error(request, 'La photo est trop volumineuse. Taille maximale: 5MB')
                else:
                    messages.error(request, 'Format de fichier invalide. Veuillez sélectionner une image.')
            else:
                messages.error(request, 'Aucune photo n\'a été sélectionnée.')
            
            return redirect('fideles:modifier_info_form', id_unique=id_unique)
        
        # Mettre à jour les réponses
        for champ in champs:
            valeur = request.POST.get(f'champ_{champ.id}', '')
            
            if champ.question_parent:
                parent_valeur = request.POST.get(f'champ_{champ.question_parent.id}', '')
                if parent_valeur != champ.valeur_condition:
                    continue
            
            if champ.type_champ == 'boolean':
                valeur = 'Oui' if valeur == 'on' or valeur == 'true' else 'Non'
            elif champ.type_champ == 'checkbox':
                valeurs = request.POST.getlist(f'champ_{champ.id}')
                valeur = ', '.join(valeurs)
            
            # Mettre à jour ou créer la réponse
            ReponseFormulaire.objects.update_or_create(
                fidele=fidele,
                champ=champ,
                defaults={'valeur': valeur}
            )
            
            # Mettre à jour les champs standards si nécessaire
            if champ.libelle.lower() in ['nom', 'name']:
                fidele.nom = valeur
            elif champ.libelle.lower() in ['prénom', 'prénoms', 'prenom']:
                fidele.prenom = valeur
            elif champ.libelle.lower() in ['téléphone', 'telephone', 'phone']:
                fidele.telephone = valeur
            elif champ.libelle.lower() in ['email', 'e-mail']:
                fidele.email = valeur
            elif champ.libelle.lower() in ['adresse', 'address']:
                fidele.adresse = valeur
        
        fidele.save()
        
        # Créer l'historique
        HistoriqueModification.objects.create(
            fidele=fidele,
            utilisateur=None,
            action='Modification via formulaire public',
            nouvelle_valeur=f'Informations mises à jour: {fidele}'
        )
        
        messages.success(request, 'Vos informations ont été mises à jour avec succès !')
        return redirect('fideles:modifier_info_form', id_unique=id_unique)
    
    # Régénérer le QR code après modification (si POST) ou utiliser celui déjà généré
    if request.method != 'POST':
        qr_code_url = None
        try:
            qr_img = generate_qr_code(fidele, size=100, request=request)
            buffer = BytesIO()
            qr_img.save(buffer, format='PNG')
            qr_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
            qr_code_url = f"data:image/png;base64,{qr_base64}"
        except Exception as e:
            pass
    
    context = {
        'fidele': fidele,
        'categorie': cat,
        'champs': champs,
        'reponses_existantes': reponses_existantes,
        'qr_code_url': qr_code_url,
        'display_nom': display_nom,
        'display_prenom': display_prenom,
        'display_sexe': display_sexe,
        'display_telephone': display_telephone,
        'display_commune': display_commune,
    }
    return render(request, 'fideles/modifier_info_form.html', context)


@login_required
def export_excel(request):
    """Exporter les fidèles en Excel"""
    if not request.user.is_admin():
        messages.error(request, 'Vous n\'avez pas la permission d\'exporter les données.')
        return redirect('fideles:liste')
    
    # Récupérer les filtres de recherche
    form = RechercheFideleForm(request.GET)
    fideles = Fidele.objects.all()
    
    if form.is_valid():
        recherche = form.cleaned_data.get('recherche')
        if recherche:
            fideles = fideles.filter(
                Q(nom__icontains=recherche) |
                Q(prenom__icontains=recherche) |
                Q(id_unique__icontains=recherche)
            )
        
        sexe = form.cleaned_data.get('sexe')
        if sexe:
            fideles = fideles.filter(sexe=sexe)
        
        statut = form.cleaned_data.get('statut')
        if statut:
            fideles = fideles.filter(statut=statut)
    
    # Créer le workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Fidèles"
    
    # En-têtes
    headers = ['ID Unique', 'Nom', 'Prénom', 'Date de naissance', 'Sexe', 'Téléphone', 'Email', 'Statut', 'Date d\'inscription']
    ws.append(headers)
    
    # Style des en-têtes
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    
    # Données
    for fidele in fideles:
        ws.append([
            fidele.id_unique,
            fidele.nom,
            fidele.prenom,
            fidele.date_naissance.strftime('%d/%m/%Y') if fidele.date_naissance else '',
            fidele.get_sexe_display(),
            fidele.telephone,
            fidele.email,
            fidele.get_statut_display(),
            fidele.date_inscription.strftime('%d/%m/%Y %H:%M')
        ])
    
    # Ajuster la largeur des colonnes
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # Réponse
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="fideles_export.xlsx"'
    wb.save(response)
    
    return response

