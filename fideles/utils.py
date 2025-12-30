from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from PIL import Image
from django.conf import settings
from django.urls import reverse
import qrcode
import os


def generate_qr_code(fidele, size=100, request=None):
    """Génère un QR code pour un fidèle"""
    from django.urls import reverse
    from django.conf import settings
    
    # Construire l'URL complète
    url = reverse('fideles:public_detail', kwargs={'id_unique': fidele.id_unique})
    
    # Si on a la requête, construire l'URL absolue
    if request:
        full_url = request.build_absolute_uri(url)
        # Forcer HTTP pour les URLs locales (127.0.0.1, localhost) pour éviter les erreurs SSL
        if '127.0.0.1' in full_url or 'localhost' in full_url:
            full_url = full_url.replace('https://', 'http://')
    else:
        # Sinon, utiliser une URL relative (sera complétée par le client)
        # Ou construire une URL basique avec HTTP
        try:
            from django.contrib.sites.models import Site
            current_site = Site.objects.get_current()
            domain = current_site.domain
            # Forcer HTTP pour les domaines locaux
            if '127.0.0.1' in domain or 'localhost' in domain:
                scheme = 'http'
            else:
                scheme = 'https' if getattr(settings, 'USE_HTTPS', False) else 'http'
            full_url = f"{scheme}://{domain}{url}"
        except:
            # Fallback: utiliser HTTP par défaut
            full_url = f"http://127.0.0.1:8000{url}"
    
    # Créer le QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=2,
    )
    qr.add_data(full_url)
    qr.make(fit=True)
    
    # Créer l'image du QR code
    qr_img = qr.make_image(fill_color="black", back_color="white")
    qr_img = qr_img.resize((size, size), Image.Resampling.LANCZOS)
    
    return qr_img


def generate_carte_pdf(fidele, request=None):
    """Génère une carte de fidèle en PDF - Style moderne avec couleurs selon la catégorie"""
    buffer = BytesIO()
    # Format identique à la carte HTML (380px x 240px)
    # Conversion: 1px = 0.264583mm à 96 DPI
    # 380px = 100.54mm, 240px = 63.5mm
    card_width_mm = 100.54
    card_height_mm = 63.5
    c = canvas.Canvas(buffer, pagesize=(card_width_mm*mm, card_height_mm*mm))
    
    # Déterminer la catégorie du formulaire
    categorie_nom = None
    if fidele.categorie_formulaire:
        categorie_nom = fidele.categorie_formulaire.nom.lower()
    
    # Couleurs selon la catégorie
    if categorie_nom == 'enfant':
        # Enfant : Gradient vert/orange (joyeux et dynamique)
        gradient_start = HexColor('#2E7D32')  # Vert foncé
        gradient_mid = HexColor('#4CAF50')    # Vert
        gradient_end = HexColor('#81C784')   # Vert clair
    elif categorie_nom == 'membre':
        # Membre : Gradient bleu (professionnel et sérieux)
        gradient_start = HexColor('#1E3A8A')  # Bleu royal foncé
        gradient_mid = HexColor('#4169E1')   # Bleu royal
        gradient_end = HexColor('#87CEEB')   # Bleu ciel
    else:
        # Autre : Gradient violet/rose (créatif et distinctif)
        gradient_start = HexColor('#6A1B9A')  # Violet foncé
        gradient_mid = HexColor('#9C27B0')   # Violet
        gradient_end = HexColor('#CE93D8')   # Violet clair/rose
    
    white = HexColor('#FFFFFF')
    text_white = HexColor('#FFFFFF')
    text_light = HexColor('#F0F0F0')
    badge_bg = HexColor('#FFFFFF')
    
    # Récupérer les données d'affichage (depuis le modèle ou les réponses)
    display_nom = fidele.nom or ''
    display_prenom = fidele.prenom or ''
    display_sexe = fidele.sexe or ''
    display_telephone = fidele.telephone or ''
    display_commune = None
    
    # Chercher dans les réponses du formulaire si les champs sont vides
    # Utiliser une recherche plus flexible (chercher "nom" dans le libellé, pas seulement correspondance exacte)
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
    
    # Nom complet pour affichage (même logique que le template HTML)
    # D'abord chercher dans les réponses si les champs du modèle sont vides
    full_name_prenom = ''
    if display_prenom and display_prenom.strip():
        full_name_prenom = display_prenom.upper().strip()
    elif fidele.prenom and fidele.prenom.strip():
        full_name_prenom = fidele.prenom.upper().strip()
    else:
        # Chercher dans les réponses
        for reponse in fidele.reponses_formulaires.all():
            champ_libelle_lower = reponse.champ.libelle.lower()
            if champ_libelle_lower in ['prénoms', 'prénom', 'prenom', 'first name']:
                if reponse.valeur and reponse.valeur.strip():
                    full_name_prenom = reponse.valeur.upper().strip()
                    break
    
    full_name_nom = ''
    if display_nom and display_nom.strip():
        full_name_nom = display_nom.upper().strip()
    elif fidele.nom and fidele.nom.strip():
        full_name_nom = fidele.nom.upper().strip()
    else:
        # Chercher dans les réponses
        for reponse in fidele.reponses_formulaires.all():
            champ_libelle_lower = reponse.champ.libelle.lower()
            if champ_libelle_lower in ['nom', 'name']:
                if reponse.valeur and reponse.valeur.strip():
                    full_name_nom = reponse.valeur.upper().strip()
                    break
    
    # Construire le nom complet
    name_parts = []
    if full_name_prenom:
        name_parts.append(full_name_prenom)
    if full_name_nom:
        name_parts.append(full_name_nom)
    
    full_name = ' '.join(name_parts) if name_parts else 'NON RENSEIGNÉ'
    
    # ========== FOND GRADIENT SELON CATÉGORIE ==========
    # Simuler un gradient avec des rectangles de couleurs différentes
    # Augmenter le nombre de steps pour un gradient plus fluide et éviter les lignes
    num_steps = 100  # Encore plus de steps = gradient très fluide, pas de lignes visibles
    step_height_mm = card_height_mm / num_steps
    
    # Définir les couleurs RGB selon la catégorie - Gradients améliorés avec 4 points
    if categorie_nom == 'enfant':
        # Enfant : Gradient vert amélioré (plus profond et vibrant)
        start_rgb = (27, 94, 32)    # #1B5E20 (vert très foncé)
        mid1_rgb = (46, 125, 50)    # #2E7D32 (vert foncé)
        mid2_rgb = (76, 175, 80)    # #4CAF50 (vert moyen)
        end_rgb = (102, 187, 106)   # #66BB6A (vert clair)
    elif categorie_nom == 'membre':
        # Membre : Gradient bleu amélioré (plus profond et professionnel)
        start_rgb = (13, 71, 161)   # #0D47A1 (bleu très foncé)
        mid1_rgb = (21, 101, 192)  # #1565C0 (bleu foncé)
        mid2_rgb = (25, 118, 210)  # #1976D2 (bleu moyen)
        end_rgb = (66, 165, 245)   # #42A5F5 (bleu clair)
    else:
        # Autre : Gradient violet amélioré (plus riche et élégant)
        start_rgb = (74, 20, 140)   # #4A148C (violet très foncé)
        mid1_rgb = (106, 27, 154)   # #6A1B9A (violet foncé)
        mid2_rgb = (142, 36, 170)   # #8E24AA (violet moyen)
        end_rgb = (186, 104, 200)   # #BA68C8 (violet clair)
    
    # Désactiver complètement les bordures par défaut pour éviter les traits noirs
    # Utiliser la couleur blanche au lieu du noir pour éviter les traits visibles
    c.setStrokeColor(white)
    c.setLineWidth(0)
    
    for i in range(num_steps):
        ratio = i / (num_steps - 1.0)
        if ratio < 0.33:
            # Premier tiers : start -> mid1
            local_ratio = ratio / 0.33
            r = int(start_rgb[0] + (mid1_rgb[0] - start_rgb[0]) * local_ratio)
            g = int(start_rgb[1] + (mid1_rgb[1] - start_rgb[1]) * local_ratio)
            b = int(start_rgb[2] + (mid1_rgb[2] - start_rgb[2]) * local_ratio)
        elif ratio < 0.66:
            # Deuxième tiers : mid1 -> mid2
            local_ratio = (ratio - 0.33) / 0.33
            r = int(mid1_rgb[0] + (mid2_rgb[0] - mid1_rgb[0]) * local_ratio)
            g = int(mid1_rgb[1] + (mid2_rgb[1] - mid1_rgb[1]) * local_ratio)
            b = int(mid1_rgb[2] + (mid2_rgb[2] - mid1_rgb[2]) * local_ratio)
        else:
            # Dernier tiers : mid2 -> end
            local_ratio = (ratio - 0.66) / 0.34
            r = int(mid2_rgb[0] + (end_rgb[0] - mid2_rgb[0]) * local_ratio)
            g = int(mid2_rgb[1] + (end_rgb[1] - mid2_rgb[1]) * local_ratio)
            b = int(mid2_rgb[2] + (end_rgb[2] - mid2_rgb[2]) * local_ratio)
        color = HexColor(f'#{r:02x}{g:02x}{b:02x}')
        c.setFillColor(color)
        # Calculer la position exacte pour éviter les chevauchements et les espaces
        y_pos = i * step_height_mm*mm
        height = step_height_mm*mm
        
        # Pour le dernier rectangle, aller jusqu'au bout exactement
        if i == num_steps - 1:
            height = card_height_mm*mm - y_pos
        
        # Dessiner sans bordure pour éviter les traits noirs
        c.rect(0, y_pos, card_width_mm*mm, height, fill=1, stroke=0)
    
    # ========== EN-TÊTE ==========
    # Dimensions basées sur le template HTML (380px x 240px)
    # Padding: 20px = 5.29mm
    padding_mm = 5.29
    
    # Logo circulaire avec T (50px = 13.23mm)
    logo_x_mm = padding_mm
    logo_size_mm = 13.23
    # Logo positionné en haut à gauche du header
    logo_y_mm = card_height_mm - padding_mm - logo_size_mm
    
    c.setFillColor(white)
    c.circle(logo_x_mm*mm + logo_size_mm*mm/2, logo_y_mm*mm + logo_size_mm*mm/2, logo_size_mm*mm/2, fill=1, stroke=0)
    c.setFillColor(gradient_start)
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(logo_x_mm*mm + logo_size_mm*mm/2, logo_y_mm*mm + logo_size_mm*mm/2 - 3*mm, "T")
    
    # Texte TRANSFIGURATION (margin-left: 15px = 3.97mm, font-size réduit à 14px pour style pièce d'identité)
    text_x_mm = logo_x_mm + logo_size_mm + 3.97
    text_y_mm = logo_y_mm + logo_size_mm/2
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 14)  # Réduit de 18px à 14px
    # Calculer la largeur du texte TRANSFIGURATION pour éviter le chevauchement
    transfig_width_mm = c.stringWidth("TRANSFIGURATION", "Helvetica-Bold", 14) / mm
    c.drawString(text_x_mm*mm, text_y_mm*mm + 2*mm, "TRANSFIGURATION")
    c.setFont("Helvetica", 9)  # Réduit de 11px à 9px
    c.drawString(text_x_mm*mm, text_y_mm*mm - 1.5*mm, "Gestion des Fidèles")
    
    # Badge FIDÈLE à droite (padding: 6px 12px = 1.59mm 3.18mm, font-size: 10px)
    # Calculer la largeur exacte du texte pour éviter les débordements
    badge_text = "FIDÈLE"
    c.setFont("Helvetica-Bold", 10)  # Réduit de 12px à 10px
    text_width_mm = c.stringWidth(badge_text, "Helvetica-Bold", 10) / mm
    badge_width_mm = text_width_mm + 6.36  # Padding 12px de chaque côté = 3.18mm * 2
    badge_height_mm = 5.5  # Réduit de 7mm
    # Positionner le badge à droite avec un espace minimum depuis TRANSFIGURATION
    # S'assurer qu'il y a au moins 15px (3.97mm) d'espace entre TRANSFIGURATION et le badge
    min_gap_mm = 3.97  # Augmenté pour plus d'espace
    badge_x_mm = card_width_mm - padding_mm - badge_width_mm
    # Vérifier qu'il n'y a pas de chevauchement avec TRANSFIGURATION
    transfig_end_x_mm = text_x_mm + transfig_width_mm
    if badge_x_mm < transfig_end_x_mm + min_gap_mm:
        # Ajuster la position du badge pour éviter le chevauchement
        badge_x_mm = transfig_end_x_mm + min_gap_mm
        # Si le badge dépasse, réduire sa largeur
        if badge_x_mm + badge_width_mm > card_width_mm - padding_mm:
            badge_width_mm = card_width_mm - padding_mm - badge_x_mm
    badge_y_mm = text_y_mm
    
    # Fond semi-transparent pour le badge (background: rgba(255,255,255,0.25), border-radius: 20px = 5.29mm)
    # S'assurer que le badge reste dans les limites
    badge_x_final = max(padding_mm, min(badge_x_mm, card_width_mm - padding_mm - badge_width_mm))
    badge_width_final = min(badge_width_mm, card_width_mm - padding_mm - badge_x_final)
    
    c.setFillColor(HexColor('#FFFFFF'))
    c.setFillAlpha(0.25)
    c.roundRect(badge_x_final*mm, badge_y_mm*mm - 1*mm, badge_width_final*mm, badge_height_mm*mm, 5.29*mm, fill=1, stroke=0)
    c.setFillAlpha(1.0)
    
    # Bordure blanche (border: 1px solid rgba(255,255,255,0.3))
    c.setStrokeColor(white)
    c.setLineWidth(0.5)  # Réduire l'épaisseur pour éviter les débordements
    c.setStrokeAlpha(0.3)
    c.roundRect(badge_x_final*mm, badge_y_mm*mm - 1*mm, badge_width_final*mm, badge_height_mm*mm, 5.29*mm, fill=0, stroke=1)
    c.setStrokeAlpha(1.0)
    
    # Texte FIDÈLE (font-size: 10px)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(badge_x_final*mm + badge_width_final*mm/2, badge_y_mm*mm + 0.8*mm, badge_text)
    
    # ========== CORPS DE LA CARTE ==========
    # Calculer la position du body pour correspondre exactement au HTML
    # Carte HTML: 380px x 240px = 100.54mm x 63.5mm
    # Structure: padding-top 20px (5.29mm) + header ~50px (13.23mm) + margin-bottom 15px (3.97mm) 
    #            + body photo 100px (26.46mm) + margin-top footer 15px (3.97mm) + footer ~40px (10.58mm) + padding-bottom 20px (5.29mm)
    # Total vertical: 5.29 + 13.23 + 3.97 + 26.46 + 3.97 + 10.58 + 5.29 = 68.79mm (mais carte = 63.5mm)
    # Ajustement: body_y depuis le haut = padding + header + gap
    gap_header_body_mm = 3.97  # 15px gap (margin-bottom du header dans CSS)
    footer_space_mm = 10.58  # Footer space
    # Calcul depuis le haut: padding + header + gap
    body_y_mm = padding_mm + 13.23 + gap_header_body_mm
    # Mais vérifier que ça ne dépasse pas
    if body_y_mm + 26.46 + 3.97 + footer_space_mm + padding_mm > card_height_mm:
        # Ajuster pour que tout rentre
        body_y_mm = card_height_mm - padding_mm - footer_space_mm - 3.97 - 26.46
    
    # Photo à gauche (80px x 100px dans le template HTML = 21.17mm x 26.46mm)
    photo_x_mm = padding_mm
    photo_y_mm = body_y_mm
    photo_width_mm = 21.17
    photo_height_mm = 26.46
    
    if fidele.photo:
        try:
            photo_path = fidele.photo.path
            if os.path.exists(photo_path):
                img = Image.open(photo_path)
                # Améliorer la qualité de l'image en utilisant resize au lieu de thumbnail
                # Calculer la taille cible en pixels pour une meilleure qualité (300 DPI)
                target_width_px = int(photo_width_mm * 11.81)  # 11.81 = 300 DPI / 25.4mm
                target_height_px = int(photo_height_mm * 11.81)
                # Utiliser LANCZOS pour une meilleure qualité
                img = img.resize((target_width_px, target_height_px), Image.Resampling.LANCZOS)
                from tempfile import NamedTemporaryFile
                with NamedTemporaryFile(suffix='.jpg', delete=False) as tmp_file:
                    # Sauvegarder avec une meilleure qualité JPEG
                    img.save(tmp_file.name, 'JPEG', quality=95)
                    # Bordure blanche pour la photo (border: 3px solid white = 0.79mm, border-radius: 10px = 2.65mm)
                    # Dessiner d'abord le fond blanc sans bordure pour éviter les traits noirs
                    c.setFillColor(white)
                    c.setStrokeColor(white)
                    c.setLineWidth(0)  # Pas de bordure sur le fond
                    c.roundRect(photo_x_mm*mm, photo_y_mm*mm, photo_width_mm*mm, photo_height_mm*mm, 2.65*mm, fill=1, stroke=0)
                    # Puis dessiner l'image avec un petit padding pour créer l'effet de bordure blanche
                    c.drawImage(tmp_file.name, photo_x_mm*mm + 0.8*mm, photo_y_mm*mm + 0.8*mm, width=photo_width_mm*mm - 1.6*mm, height=photo_height_mm*mm - 1.6*mm, mask='auto')
                    os.unlink(tmp_file.name)
        except Exception:
            # Placeholder si erreur
            c.setFillColor(HexColor('#FFFFFF'))
            c.setFillAlpha(0.2)
            c.roundRect(photo_x_mm*mm, photo_y_mm*mm, photo_width_mm*mm, photo_height_mm*mm, 2.65*mm, fill=1, stroke=0)
            c.setFillAlpha(1.0)
            c.setStrokeColor(white)
            c.setLineWidth(2.5)
            # Dessiner la bordure blanche (stroke=1 mais couleur blanche définie)
            c.roundRect(photo_x_mm*mm, photo_y_mm*mm, photo_width_mm*mm, photo_height_mm*mm, 2.65*mm, fill=0, stroke=1)
            c.setFillColor(white)
            c.setFont("Helvetica", 9)
            c.drawCentredString(photo_x_mm*mm + photo_width_mm*mm/2, photo_y_mm*mm + photo_height_mm*mm/2 - 2*mm, "PHOTO")
    else:
        # Placeholder
        c.setFillColor(HexColor('#FFFFFF'))
        c.setFillAlpha(0.2)
        c.roundRect(photo_x_mm*mm, photo_y_mm*mm, photo_width_mm*mm, photo_height_mm*mm, 2.65*mm, fill=1, stroke=0)
        c.setFillAlpha(1.0)
        c.setStrokeColor(white)
        c.setLineWidth(2.5)
        # Dessiner la bordure blanche sans fond pour le placeholder
        c.roundRect(photo_x_mm*mm, photo_y_mm*mm, photo_width_mm*mm, photo_height_mm*mm, 2.65*mm, fill=0, stroke=1)
        c.setFillColor(white)
        c.setFont("Helvetica", 9)
        c.drawCentredString(photo_x_mm*mm + photo_width_mm*mm/2, photo_y_mm*mm + photo_height_mm*mm/2 - 2*mm, "PHOTO")
    
    # QR Code à droite (80px = 21.17mm dans le template HTML) - définir d'abord pour les calculs
    qr_size_mm = 21.17
    qr_x_mm = card_width_mm - padding_mm - qr_size_mm
    qr_y_mm = photo_y_mm
    
    # Informations au centre (gap de 12px = 3.18mm pour correspondre au HTML)
    info_x_mm = photo_x_mm + photo_width_mm + 3.18
    # Commencer en haut de la section info (aligné avec le haut de la photo)
    info_y_mm = photo_y_mm + photo_height_mm - 0.3*mm
    
    # ID Unique (font-size: 9px, padding: 4px 8px = 1.06mm 2.12mm)
    id_text = f"ID: {fidele.id_unique}"
    c.setFillColor(white)
    c.setFont("Helvetica", 9)
    c.setFillAlpha(0.9)
    # Fond pour ID - limiter la largeur pour éviter les débordements
    id_text_width = c.stringWidth(id_text, "Helvetica", 9) / mm
    id_bg_width_mm = min(id_text_width + 4.24, card_width_mm - info_x_mm - padding_mm - qr_size_mm - 3.18)
    id_bg_height_mm = 3.2  # Légèrement réduit
    c.setFillColor(HexColor('#FFFFFF'))
    c.setFillAlpha(0.15)
    c.roundRect(info_x_mm*mm, info_y_mm*mm, id_bg_width_mm*mm, id_bg_height_mm*mm, 1.32*mm, fill=1, stroke=0)
    c.setFillAlpha(1.0)
    c.setFillColor(white)
    c.drawString(info_x_mm*mm + 2.12*mm, info_y_mm*mm + 0.9*mm, id_text)
    
    # Nom (font-size uniformisé: 9px pour label, 10px pour value - style pièce d'identité)
    info_y_mm -= 4.5  # Espacement augmenté
    nom_text = ''
    if display_nom and display_nom.strip():
        nom_text = display_nom.upper().strip()
    elif fidele.nom and fidele.nom.strip():
        nom_text = fidele.nom.upper().strip()
    else:
        # Chercher dans les réponses
        for reponse in fidele.reponses_formulaires.all():
            champ_libelle_lower = reponse.champ.libelle.lower()
            if ('nom' in champ_libelle_lower or 'name' in champ_libelle_lower):
                if 'parent' not in champ_libelle_lower and 'tuteur' not in champ_libelle_lower:
                    if reponse.valeur and reponse.valeur.strip():
                        nom_text = reponse.valeur.upper().strip()
                        break
        if not nom_text:
            nom_text = 'Non renseigné'
    
    c.setFillColor(white)
    c.setFont("Helvetica", 9)  # Uniformisé à 9px
    c.setFillAlpha(0.8)
    c.drawString(info_x_mm*mm, info_y_mm*mm, "Nom:")
    c.setFillAlpha(1.0)
    c.setFont("Helvetica", 10)  # Sans gras (Helvetica au lieu de Helvetica-Bold)
    # Calculer la largeur réelle du label "Nom:" pour positionner correctement la valeur
    nom_label_width_mm = c.stringWidth("Nom:", "Helvetica", 9) / mm
    nom_x = info_x_mm + nom_label_width_mm + 2.0  # 2mm d'espace après le label
    # Limiter la largeur pour éviter les débordements
    max_nom_width_mm = card_width_mm - nom_x - padding_mm - qr_size_mm - 3.18
    nom_text_width = c.stringWidth(nom_text, "Helvetica", 10) / mm
    if nom_text_width > max_nom_width_mm:
        while c.stringWidth(nom_text + "...", "Helvetica", 10) / mm > max_nom_width_mm and len(nom_text) > 0:
            nom_text = nom_text[:-1]
        nom_text = nom_text + "..."
    c.drawString(nom_x*mm, info_y_mm*mm, nom_text)
    
    # Prénom (font-size uniformisé: 9px pour label, 10px pour value - style pièce d'identité)
    info_y_mm -= 4.5  # Espacement augmenté
    prenom_text = ''
    if display_prenom and display_prenom.strip():
        prenom_text = display_prenom.upper().strip()
    elif fidele.prenom and fidele.prenom.strip():
        prenom_text = fidele.prenom.upper().strip()
    else:
        # Chercher dans les réponses
        for reponse in fidele.reponses_formulaires.all():
            champ_libelle_lower = reponse.champ.libelle.lower()
            if ('prénom' in champ_libelle_lower or 'prenom' in champ_libelle_lower or 'prénoms' in champ_libelle_lower or 'first name' in champ_libelle_lower):
                if reponse.valeur and reponse.valeur.strip():
                    prenom_text = reponse.valeur.upper().strip()
                    break
        if not prenom_text:
            prenom_text = 'Non renseigné'
    
    c.setFillColor(white)
    c.setFont("Helvetica", 9)  # Uniformisé à 9px
    c.setFillAlpha(0.8)
    c.drawString(info_x_mm*mm, info_y_mm*mm, "Prénom:")
    c.setFillAlpha(1.0)
    c.setFont("Helvetica", 10)  # Sans gras (Helvetica au lieu de Helvetica-Bold)
    # Calculer la largeur réelle du label "Prénom:" pour positionner correctement la valeur
    prenom_label_width_mm = c.stringWidth("Prénom:", "Helvetica", 9) / mm
    prenom_x = info_x_mm + prenom_label_width_mm + 2.0  # 2mm d'espace après le label
    # Limiter la largeur pour éviter les débordements
    max_prenom_width_mm = card_width_mm - prenom_x - padding_mm - qr_size_mm - 3.18
    prenom_text_width = c.stringWidth(prenom_text, "Helvetica", 10) / mm
    if prenom_text_width > max_prenom_width_mm:
        while c.stringWidth(prenom_text + "...", "Helvetica", 10) / mm > max_prenom_width_mm and len(prenom_text) > 0:
            prenom_text = prenom_text[:-1]
        prenom_text = prenom_text + "..."
    c.drawString(prenom_x*mm, info_y_mm*mm, prenom_text)
    
    # Sexe (font-size uniformisé: 9px pour label, 10px pour value - style pièce d'identité)
    info_y_mm -= 4.5  # Espacement augmenté
    sexe_text = ''
    if display_sexe:
        if display_sexe.upper() in ['M', 'MASCULIN', 'M']:
            sexe_text = 'Masculin'
        elif display_sexe.upper() in ['F', 'FÉMININ', 'FEMININ', 'F']:
            sexe_text = 'Féminin'
        else:
            sexe_text = display_sexe
    elif fidele.sexe == 'M':
        sexe_text = 'Masculin'
    elif fidele.sexe == 'F':
        sexe_text = 'Féminin'
    else:
        sexe_text = 'Non renseigné'
    
    c.setFillColor(white)
    c.setFont("Helvetica", 9)  # Uniformisé à 9px
    c.setFillAlpha(0.8)
    c.drawString(info_x_mm*mm, info_y_mm*mm, "Sexe:")
    c.setFillAlpha(1.0)
    c.setFont("Helvetica", 10)  # Sans gras (Helvetica au lieu de Helvetica-Bold)
    # Position du sexe (min-width: 55px = 14.55mm pour le label)
    sexe_x = info_x_mm + 14.55
    c.drawString(sexe_x*mm, info_y_mm*mm, sexe_text)
    
    # Commune / Lieu d'habitation
    commune_text = ''
    if display_commune and display_commune.strip():
        commune_text = display_commune.strip()
    else:
        # Chercher dans les réponses
        for reponse in fidele.reponses_formulaires.all():
            champ_libelle_lower = reponse.champ.libelle.lower()
            if ('commune' in champ_libelle_lower or 'lieu d\'habitation' in champ_libelle_lower or 'lieu habitation' in champ_libelle_lower or 'ville' in champ_libelle_lower or ('adresse' in champ_libelle_lower and 'email' not in champ_libelle_lower) or 'residence' in champ_libelle_lower):
                if reponse.valeur and reponse.valeur.strip():
                    commune_text = reponse.valeur.strip()
                    break
    
    if commune_text:
        info_y_mm -= 4.5  # Espacement augmenté
        c.setFillColor(white)
        c.setFont("Helvetica", 9)  # Uniformisé à 9px
        c.setFillAlpha(0.8)
        c.drawString(info_x_mm*mm, info_y_mm*mm, "Commune:")
        c.setFillAlpha(1.0)
        c.setFont("Helvetica", 10)  # Sans gras (Helvetica au lieu de Helvetica-Bold)
        # Calculer la largeur réelle du label "Commune:" pour positionner correctement la valeur
        commune_label_width_mm = c.stringWidth("Commune:", "Helvetica", 9) / mm
        commune_x = info_x_mm + commune_label_width_mm + 2.0  # 2mm d'espace après le label
        # Limiter la largeur pour éviter les débordements
        max_commune_width_mm = card_width_mm - commune_x - padding_mm - qr_size_mm - 3.18
        commune_text_width = c.stringWidth(commune_text, "Helvetica", 10) / mm
        if commune_text_width > max_commune_width_mm:
            while c.stringWidth(commune_text + "...", "Helvetica", 10) / mm > max_commune_width_mm and len(commune_text) > 0:
                commune_text = commune_text[:-1]
            commune_text = commune_text + "..."
        c.drawString(commune_x*mm, info_y_mm*mm, commune_text)
    
    # Téléphone - avec espacement augmenté
    if display_telephone or fidele.telephone:
        info_y_mm -= 5  # Espacement augmenté de 4.2 à 5mm pour ne pas coller
        tel_text = str(display_telephone if display_telephone else fidele.telephone).strip()
        # Nettoyer le texte du téléphone (enlever les caractères bizarres)
        if tel_text and len(tel_text) > 0:
            # Garder seulement les caractères valides pour un téléphone
            import re
            tel_text = re.sub(r'[^\d\+\s\-\(\)]', '', tel_text)
            if not tel_text:
                tel_text = "Non renseigné"
        else:
            tel_text = "Non renseigné"
        
        # Calculer la largeur réelle du label "Téléphone:" pour positionner correctement le numéro
        c.setFont("Helvetica", 9)  # Uniformisé à 9px
        tel_label = "Téléphone:"
        tel_label_width_mm = c.stringWidth(tel_label, "Helvetica", 9) / mm
        
        c.setFillColor(white)
        c.setFillAlpha(0.8)
        c.drawString(info_x_mm*mm, info_y_mm*mm, tel_label)
        c.setFillAlpha(1.0)
        c.setFont("Helvetica", 10)  # Sans gras (Helvetica au lieu de Helvetica-Bold)
        # Positionner le numéro après le label avec un petit espace (2mm)
        tel_x = info_x_mm + tel_label_width_mm + 2.0
        # Vérifier la largeur du texte avec la nouvelle taille
        max_tel_width_mm = card_width_mm - tel_x - padding_mm - qr_size_mm - 3.18
        tel_text_width = c.stringWidth(tel_text, "Helvetica", 10) / mm
        if tel_text_width > max_tel_width_mm:
            while c.stringWidth(tel_text + "...", "Helvetica", 10) / mm > max_tel_width_mm and len(tel_text) > 0:
                tel_text = tel_text[:-1]
            tel_text = tel_text + "..."
        c.drawString(tel_x*mm, info_y_mm*mm, tel_text)
    
    # Générer et afficher le QR Code
    try:
        qr_img = generate_qr_code(fidele, size=int(qr_size_mm*mm), request=request)
        from tempfile import NamedTemporaryFile
        with NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
            qr_img.save(tmp_file.name, 'PNG')
            # Fond blanc pour QR code (border-radius: 8px = 2.12mm)
            c.setFillColor(white)
            c.roundRect(qr_x_mm*mm, qr_y_mm*mm, qr_size_mm*mm, qr_size_mm*mm, 2.12*mm, fill=1, stroke=0)
            # Dessiner le QR code avec un petit padding
            c.drawImage(tmp_file.name, qr_x_mm*mm + 1*mm, qr_y_mm*mm + 1*mm, width=qr_size_mm*mm - 2*mm, height=qr_size_mm*mm - 2*mm, mask='auto')
            os.unlink(tmp_file.name)
    except Exception as e:
        # En cas d'erreur, afficher un placeholder
        import traceback
        traceback.print_exc()
        c.setFillColor(white)
        c.roundRect(qr_x_mm*mm, qr_y_mm*mm, qr_size_mm*mm, qr_size_mm*mm, 2.12*mm, fill=1, stroke=0)
        c.setFillColor(gradient_start)
        c.setFont("Helvetica", 7)
        c.drawCentredString(qr_x_mm*mm + qr_size_mm*mm/2, qr_y_mm*mm + qr_size_mm*mm/2 - 2*mm, "QR CODE")
    
    # Badge ACTIF juste en bas du QR code (margin-top: 8px = 2.12mm)
    # IMPORTANT: Le badge doit être en BAS du QR code, pas en haut
    # Le QR code se termine à qr_y_mm + qr_size_mm, donc le badge commence après
    statut_colors = {
        'actif': HexColor('#28A745'),      # rgba(40, 167, 69, ...)
        'inactif': HexColor('#DC3545'),    # rgba(220, 53, 69, ...)
        'suspendu': HexColor('#FFC107'),   # rgba(255, 193, 7, ...)
    }
    statut_color = statut_colors.get(fidele.statut, white)
    statut_text = 'ACTIF' if fidele.statut == 'actif' else ('INACTIF' if fidele.statut == 'inactif' else 'SUSPENDU')
    
    # Badge statut (padding: 5px 12px = 1.32mm 3.18mm, border-radius: 15px = 3.97mm, font-size: 11px)
    c.setFont("Helvetica-Bold", 11)
    statut_text_width_mm = c.stringWidth(statut_text, "Helvetica-Bold", 11) / mm
    statut_width_mm = statut_text_width_mm + 6.36  # Padding 12px de chaque côté = 3.18mm * 2
    statut_height_mm = 5.5  # Hauteur approximative
    # Positionner centré SOUS le QR code (margin-top: 8px = 2.12mm depuis le bas du QR code)
    # Le QR code se termine à qr_y_mm + qr_size_mm, donc le badge commence après
    # Calculer la position Y en bas du QR code (pas en haut)
    qr_bottom_y_mm = qr_y_mm + qr_size_mm  # Bas du QR code
    statut_x_mm = qr_x_mm + (qr_size_mm - statut_width_mm) / 2  # Centré sous le QR code
    statut_y_mm = qr_bottom_y_mm + 2.12  # EN BAS du QR code avec 8px de marge (margin-top: 8px = 2.12mm)
    
    # S'assurer que le badge reste dans les limites de la carte
    statut_x_final = max(padding_mm, min(statut_x_mm, card_width_mm - padding_mm - statut_width_mm))
    statut_width_final = min(statut_width_mm, card_width_mm - padding_mm - statut_x_final)
    
    # Si le badge est trop large, le centrer quand même sous le QR code
    if statut_width_final < statut_width_mm:
        statut_x_final = qr_x_mm + (qr_size_mm - statut_width_final) / 2
    
    # Fond du badge (background: rgba(40, 167, 69, 0.3) pour actif)
    c.setFillColor(statut_color)
    c.setFillAlpha(0.3)  # Opacité 0.3 comme dans le HTML
    c.roundRect(statut_x_final*mm, statut_y_mm*mm, statut_width_final*mm, statut_height_mm*mm, 3.97*mm, fill=1, stroke=0)
    c.setFillAlpha(1.0)
    
    # Bordure (border: 1px solid rgba(40, 167, 69, 0.5))
    c.setStrokeColor(statut_color)
    c.setLineWidth(0.26)  # 1px
    c.setStrokeAlpha(0.5)  # Opacité 0.5 comme dans le HTML
    c.roundRect(statut_x_final*mm, statut_y_mm*mm, statut_width_final*mm, statut_height_mm*mm, 3.97*mm, fill=0, stroke=1)
    c.setStrokeAlpha(1.0)
    
    # Texte ACTIF (color: white, font-size: 11px, font-weight: bold)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(statut_x_final*mm + statut_width_final*mm/2, statut_y_mm*mm + statut_height_mm*mm/2 - 0.5*mm, statut_text)
    
    # ========== PIED DE PAGE ==========
    # Correspondre exactement au HTML : margin-top: 15px = 3.97mm, padding-top: 15px = 3.97mm, padding-bottom: 5px = 1.32mm
    # Calculer la position du footer depuis le bas de la carte
    footer_margin_top_mm = 3.97  # 15px margin-top
    footer_padding_top_mm = 3.97  # 15px padding-top
    footer_padding_bottom_mm = 1.32  # 5px padding-bottom
    footer_content_height_mm = 3  # Hauteur approximative du contenu (texte seulement maintenant)
    footer_total_height_mm = footer_padding_top_mm + footer_content_height_mm + footer_padding_bottom_mm
    # Position depuis le bas : padding-bottom + contenu
    footer_y_mm = padding_mm + footer_padding_bottom_mm
    
    # Ligne de séparation (border-top: 1px solid rgba(255,255,255,0.2))
    separator_y_mm = footer_y_mm + footer_total_height_mm - footer_padding_bottom_mm
    c.setStrokeColor(white)
    c.setLineWidth(0.26)  # 1px = 0.264583mm
    c.setStrokeAlpha(0.2)  # Opacité 0.2 comme dans le HTML
    c.line(padding_mm*mm, separator_y_mm*mm, (card_width_mm - padding_mm)*mm, separator_y_mm*mm)
    c.setStrokeAlpha(1.0)
    c.setLineWidth(0)
    
    # Texte copyright (font-size: 10px, opacity: 0.8)
    copyright_y_mm = footer_y_mm + footer_padding_bottom_mm + 1.5
    c.setFillColor(white)
    c.setFont("Helvetica", 10)
    c.setFillAlpha(0.8)
    c.drawString(padding_mm*mm, copyright_y_mm*mm, "© 2025 TRANSFIGURATION")
    
    # ========== FINALISER ==========
    c.save()
    buffer.seek(0)
    return buffer
