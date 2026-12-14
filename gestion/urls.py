from django.contrib.auth import views as auth
from django.urls import path
from . import views as v

urlpatterns = [
    path('connexion/', auth.LoginView.as_view(template_name='gestion/connexion.html'), name='connexion'),
    path('deconnexion/', auth.LogoutView.as_view(), name='deconnexion'),
    path('', v.accueil, name='accueil'),
    path('livres/', v.livres, name='livres'),
    path('livres/ajouter/', v.LivreAjout.as_view(), name='livre_ajouter'),
    path('livres/<int:pk>/modifier/', v.LivreModif.as_view(), name='livre_modifier'),
    path('livres/<int:pk>/supprimer/', v.LivreSuppr.as_view(), name='livre_supprimer'),
    path('livres/<int:pk>/reserver/', v.reserver, name='reserver'),
    path('auteurs/', v.AuteurListe.as_view(), name='auteurs'),
    path('auteurs/ajouter/', v.AuteurAjout.as_view(), name='auteur_ajouter'),
    path('auteurs/<int:pk>/supprimer/', v.AuteurSuppr.as_view(), name='auteur_supprimer'),
    path('categories/', v.CategorieListe.as_view(), name='categories'),
    path('categories/ajouter/', v.CategorieAjout.as_view(), name='categorie_ajouter'),
    path('categories/<int:pk>/supprimer/', v.CategorieSuppr.as_view(), name='categorie_supprimer'),
    path('adherents/', v.AdherentListe.as_view(), name='adherents'),
    path('adherents/ajouter/', v.AdherentAjout.as_view(), name='adherent_ajouter'),
    path('adherents/<int:pk>/modifier/', v.AdherentModif.as_view(), name='adherent_modifier'),
    path('adherents/<int:pk>/supprimer/', v.AdherentSuppr.as_view(), name='adherent_supprimer'),
    path('adherents/<int:pk>/historique/', v.historique, name='historique'),
    path('emprunts/', v.EmpruntListe.as_view(), name='emprunts'),
    path('emprunts/nouveau/', v.EmpruntAjout.as_view(), name='emprunt_nouveau'),
    path('emprunts/<int:pk>/retour/', v.retour, name='retour'),
]
