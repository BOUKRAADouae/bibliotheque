from django.core.management.base import BaseCommand
from gestion.models import Auteur, Categorie, Livre


class Command(BaseCommand):
    help = "Ajoute quelques livres d'exemple"

    def handle(self, *args, **kwargs):
        roman, _ = Categorie.objects.get_or_create(nom='Roman')
        sci, _ = Categorie.objects.get_or_create(nom='Science')
        hugo, _ = Auteur.objects.get_or_create(prenom='Victor', nom='Hugo')
        saint, _ = Auteur.objects.get_or_create(prenom='Antoine', nom='de Saint-Exupéry')
        Livre.objects.get_or_create(titre='Les Misérables', auteur=hugo, categorie=roman, exemplaires=2)
        Livre.objects.get_or_create(titre='Le Petit Prince', auteur=saint, categorie=roman, exemplaires=1)
        self.stdout.write('Données de démonstration ajoutées.')
