from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.accueil_public, name='accueil_public'),  # Page d'accueil publique
    path('dashboard/', views.index, name='index'),  # Dashboard privé
]


