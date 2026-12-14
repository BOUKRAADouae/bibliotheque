from datetime import date, timedelta
from django.contrib.auth.models import User
from django.db import models

DUREE_EMPRUNT = 14   # jours
TARIF_PENALITE = 1   # DH par jour de retard


class Categorie(models.Model):
    nom = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nom


class Auteur(models.Model):
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.prenom} {self.nom}"


class Livre(models.Model):
    titre = models.CharField(max_length=200)
    auteur = models.ForeignKey(Auteur, on_delete=models.PROTECT)
    categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT)
    exemplaires = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.titre

    @property
    def disponibles(self):
        en_cours = self.emprunt_set.filter(date_retour_reelle__isnull=True).count()
        return self.exemplaires - en_cours

    @property
    def disponible(self):
        return self.disponibles > 0


class Adherent(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    telephone = models.CharField(max_length=20, blank=True)
    date_inscription = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Emprunt(models.Model):
    livre = models.ForeignKey(Livre, on_delete=models.PROTECT)
    adherent = models.ForeignKey(Adherent, on_delete=models.PROTECT)
    date_emprunt = models.DateField(default=date.today)
    date_retour_prevue = models.DateField(blank=True)
    date_retour_reelle = models.DateField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.date_retour_prevue:
            self.date_retour_prevue = self.date_emprunt + timedelta(days=DUREE_EMPRUNT)
        super().save(*args, **kwargs)

    @property
    def jours_retard(self):
        fin = self.date_retour_reelle or date.today()
        return max(0, (fin - self.date_retour_prevue).days)

    @property
    def penalite(self):
        return self.jours_retard * TARIF_PENALITE


class Reservation(models.Model):
    livre = models.ForeignKey(Livre, on_delete=models.CASCADE)
    adherent = models.ForeignKey(Adherent, on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)
