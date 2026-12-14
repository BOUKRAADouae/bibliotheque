from datetime import date, timedelta
from django.contrib.auth.models import User
from django.test import TestCase
from .models import Adherent, Auteur, Categorie, Emprunt, Livre


class BibliothequeTests(TestCase):
    def setUp(self):
        self.biblio = User.objects.create_user('biblio', password='x', is_staff=True)
        u = User.objects.create_user('adh', password='x')
        self.adherent = Adherent.objects.create(user=u)
        self.livre = Livre.objects.create(titre='L1', exemplaires=1,
                                          auteur=Auteur.objects.create(nom='A', prenom='B'),
                                          categorie=Categorie.objects.create(nom='C'))

    def test_pages_bibliothecaire(self):
        self.client.login(username='biblio', password='x')
        for url in ['/', '/livres/', '/auteurs/', '/categories/', '/adherents/', '/emprunts/',
                    '/emprunts/nouveau/', '/livres/ajouter/', '/livres/?q=L1']:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_adherent_interdit(self):
        self.client.login(username='adh', password='x')
        self.assertEqual(self.client.get('/adherents/').status_code, 403)
        self.assertEqual(self.client.get('/livres/').status_code, 200)

    def test_emprunt_et_penalite(self):
        self.client.login(username='biblio', password='x')
        self.client.post('/emprunts/nouveau/', {'livre': self.livre.pk, 'adherent': self.adherent.pk})
        e = Emprunt.objects.get()
        self.assertFalse(self.livre.disponible)
        # livre indisponible : un 2e emprunt est refusé
        r = self.client.post('/emprunts/nouveau/', {'livre': self.livre.pk, 'adherent': self.adherent.pk})
        self.assertEqual(Emprunt.objects.count(), 1)
        # retard de 3 jours
        e.date_retour_prevue = date.today() - timedelta(days=3)
        e.save()
        self.client.post(f'/emprunts/{e.pk}/retour/')
        e.refresh_from_db()
        self.assertEqual(e.penalite, 3)
        self.assertTrue(self.livre.disponible)

    def test_reservation(self):
        Emprunt.objects.create(livre=self.livre, adherent=self.adherent)
        self.client.login(username='adh', password='x')
        self.client.post(f'/livres/{self.livre.pk}/reserver/')
        self.assertEqual(self.livre.reservation_set.count(), 1)

    def test_historique_autre_adherent_interdit(self):
        u2 = User.objects.create_user('adh2', password='x')
        a2 = Adherent.objects.create(user=u2)
        self.client.login(username='adh', password='x')
        self.assertEqual(self.client.get(f'/adherents/{a2.pk}/historique/').status_code, 403)
        self.assertEqual(self.client.get(f'/adherents/{self.adherent.pk}/historique/').status_code, 200)

    def test_crud_adherent(self):
        self.client.login(username='biblio', password='x')
        r = self.client.post('/adherents/ajouter/', {'username': 'n1', 'password': 'abc12345',
                             'first_name': 'Ali', 'last_name': 'B', 'telephone': '06'})
        self.assertEqual(r.status_code, 302)
        a = Adherent.objects.get(user__username='n1')
        self.assertEqual(self.client.get(f'/adherents/{a.pk}/modifier/').status_code, 200)
        self.client.post(f'/adherents/{a.pk}/modifier/', {'first_name': 'Omar', 'last_name': 'B', 'telephone': '07'})
        a.refresh_from_db()
        self.assertEqual(a.user.first_name, 'Omar')
        self.client.post(f'/adherents/{a.pk}/supprimer/')
        self.assertFalse(Adherent.objects.filter(pk=a.pk).exists())
        self.assertEqual(self.client.get('/connexion/').status_code, 200)
