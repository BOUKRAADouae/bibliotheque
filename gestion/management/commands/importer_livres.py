import csv
import re
from django.core.management.base import BaseCommand
from gestion.models import Auteur, Categorie, Livre

TITRE = ['titre', 'title', 'book_title', 'original_title']
AUTEUR = ['auteur', 'author', 'authors', 'book_author']
CATEGORIE = ['categorie', 'category', 'categories', 'genre', 'genres']


def trouver(ligne, noms):
    # on respecte l'ordre de priorité de la liste "noms"
    valeurs = {(c or '').strip().lower(): (v or '').strip() for c, v in ligne.items()}
    for nom in noms:
        if valeurs.get(nom):
            return valeurs[nom]
    return ''


class Command(BaseCommand):
    help = "Importe des livres depuis un fichier CSV (Kaggle)"

    def add_arguments(self, parser):
        parser.add_argument('fichier')
        parser.add_argument('--max', type=int, default=300)
        parser.add_argument('--sep', default=',')
        parser.add_argument('--encoding', default='utf-8-sig')

    def handle(self, *args, **o):
        n = 0
        with open(o['fichier'], encoding=o['encoding'], newline='') as f:
            for ligne in csv.DictReader(f, delimiter=o['sep']):
                if n >= o['max']:
                    break
                titre = trouver(ligne, TITRE)[:200]
                if not titre:
                    continue
                auteur_txt = re.split(r'[;/,]', trouver(ligne, AUTEUR) or 'Inconnu')[0].strip()
                mots = auteur_txt.split()
                nom = mots[-1][:100] if mots else 'Inconnu'
                prenom = ' '.join(mots[:-1])[:100]
                cat_txt = re.split(r'[;/,|]', trouver(ligne, CATEGORIE) or 'Divers')[0].strip()[:100]

                auteur, _ = Auteur.objects.get_or_create(nom=nom, prenom=prenom)
                categorie, _ = Categorie.objects.get_or_create(nom=cat_txt or 'Divers')
                Livre.objects.get_or_create(titre=titre, auteur=auteur, categorie=categorie,
                                            defaults={'exemplaires': 2})
                n += 1
        self.stdout.write(f'{n} livres importés.')
