from django.contrib import admin
from .models import Adherent, Auteur, Categorie, Emprunt, Livre, Reservation

for m in (Adherent, Auteur, Categorie, Emprunt, Livre, Reservation):
    admin.site.register(m)
