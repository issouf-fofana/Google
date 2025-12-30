from django.urls import path
from . import views

app_name = 'fideles'

urlpatterns = [
    # Routes publiques (sans authentification)
    path('inscription/', views.inscription_public, name='inscription_public'),
    path('inscription/success/<str:id_unique>/', views.inscription_success, name='inscription_success'),
    path('public/<str:id_unique>/', views.public_detail, name='public_detail'),
    path('badge/<str:id_unique>/', views.generer_carte_public, name='generer_carte_public'),
    path('badge/<str:id_unique>/apercu/', views.apercu_carte_public, name='apercu_carte_public'),
    path('badge/<str:id_unique>/apercu-html/', views.apercu_carte_html, name='apercu_carte_html'),
    
    # Routes formulaires dynamiques
    path('formulaire/<str:categorie>/', views.formulaire_public, name='formulaire_public'),
    path('modifier-info/', views.modifier_info, name='modifier_info'),
    path('modifier-info/<str:id_unique>/', views.modifier_info_form, name='modifier_info_form'),
    
    # Routes privées (avec authentification)
    path('', views.liste_fideles, name='liste'),
    path('creer/', views.creer_fidele, name='creer'),
    path('<int:pk>/', views.detail_fidele, name='detail'),
    path('<int:pk>/modifier/', views.modifier_fidele, name='modifier'),
    path('<int:pk>/supprimer/', views.supprimer_fidele, name='supprimer'),
    path('<int:pk>/carte/', views.generer_carte, name='carte'),
    path('export/', views.export_excel, name='export'),
]

