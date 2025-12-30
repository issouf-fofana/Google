from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta
from fideles.models import Fidele
import json


def accueil_public(request):
    """Page d'accueil publique pour le recensement"""
    return render(request, 'dashboard/accueil_public.html')


@login_required
def index(request):
    """Dashboard principal avec KPIs et graphiques"""
    
    # KPIs
    total_fideles = Fidele.objects.count()
    
    # Inscriptions aujourd'hui
    aujourdhui = timezone.now().date()
    inscriptions_aujourdhui = Fidele.objects.filter(date_inscription__date=aujourdhui).count()
    
    # Inscriptions ce mois
    debut_mois = timezone.now().replace(day=1).date()
    inscriptions_mois = Fidele.objects.filter(date_inscription__date__gte=debut_mois).count()
    
    # Inscriptions cette année
    debut_annee = timezone.now().replace(month=1, day=1).date()
    inscriptions_annee = Fidele.objects.filter(date_inscription__date__gte=debut_annee).count()
    
    # Répartition par sexe
    repartition_sexe = Fidele.objects.values('sexe').annotate(count=Count('id'))
    sexe_data = {
        'labels': [],
        'data': []
    }
    for item in repartition_sexe:
        sexe_data['labels'].append('Masculin' if item['sexe'] == 'M' else 'Féminin')
        sexe_data['data'].append(item['count'])
    
    # Répartition par statut
    repartition_statut = Fidele.objects.values('statut').annotate(count=Count('id'))
    statut_data = {
        'labels': [],
        'data': []
    }
    for item in repartition_statut:
        statut_data['labels'].append(item['statut'].capitalize())
        statut_data['data'].append(item['count'])
    
    # Répartition par tranche d'âge
    tranches_age = {
        '0-17 ans': 0,
        '18-29 ans': 0,
        '30-49 ans': 0,
        '50-69 ans': 0,
        '70+ ans': 0,
        'Non spécifié': 0
    }
    
    for fidele in Fidele.objects.all():
        tranche = fidele.get_tranche_age()
        tranches_age[tranche] = tranches_age.get(tranche, 0) + 1
    
    tranche_age_data = {
        'labels': list(tranches_age.keys()),
        'data': list(tranches_age.values())
    }
    
    # Inscriptions par jour (30 derniers jours)
    date_debut = timezone.now().date() - timedelta(days=30)
    inscriptions_par_jour = Fidele.objects.filter(
        date_inscription__date__gte=date_debut
    ).extra(
        select={'day': 'date(date_inscription)'}
    ).values('day').annotate(count=Count('id')).order_by('day')
    
    jours_data = {
        'labels': [],
        'data': []
    }
    for item in inscriptions_par_jour:
        # item['day'] peut être une chaîne ou un objet date
        day_value = item['day']
        if isinstance(day_value, str):
            # Si c'est une chaîne, essayer de la convertir
            try:
                from datetime import datetime
                day_value = datetime.strptime(day_value, '%Y-%m-%d').date()
            except:
                pass
        if hasattr(day_value, 'strftime'):
            jours_data['labels'].append(day_value.strftime('%d/%m'))
        else:
            jours_data['labels'].append(str(day_value))
        jours_data['data'].append(item['count'])
    
    # Inscriptions par mois (12 derniers mois)
    inscriptions_par_mois = []
    for i in range(11, -1, -1):
        mois_date = timezone.now().replace(day=1) - timedelta(days=30*i)
        mois_debut = mois_date.replace(day=1).date()
        if mois_date.month == 12:
            mois_fin = mois_date.replace(year=mois_date.year+1, month=1, day=1).date() - timedelta(days=1)
        else:
            mois_fin = mois_date.replace(month=mois_date.month+1, day=1).date() - timedelta(days=1)
        
        count = Fidele.objects.filter(
            date_inscription__date__gte=mois_debut,
            date_inscription__date__lte=mois_fin
        ).count()
        
        inscriptions_par_mois.append({
            'mois': mois_date.strftime('%b %Y'),
            'count': count
        })
    
    mois_data = {
        'labels': [item['mois'] for item in inscriptions_par_mois],
        'data': [item['count'] for item in inscriptions_par_mois]
    }
    
    # Activité récente (10 derniers fidèles)
    activite_recente = Fidele.objects.all()[:10]
    
    context = {
        'total_fideles': total_fideles,
        'inscriptions_aujourdhui': inscriptions_aujourdhui,
        'inscriptions_mois': inscriptions_mois,
        'inscriptions_annee': inscriptions_annee,
        'sexe_data': json.dumps(sexe_data),
        'statut_data': json.dumps(statut_data),
        'tranche_age_data': json.dumps(tranche_age_data),
        'jours_data': json.dumps(jours_data),
        'mois_data': json.dumps(mois_data),
        'activite_recente': activite_recente,
    }
    
    return render(request, 'dashboard/index.html', context)


