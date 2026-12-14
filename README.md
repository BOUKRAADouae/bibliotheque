# Gestion de bibliothèque

Application web (Django) pour gérer les livres, auteurs, catégories, adhérents,
emprunts, retours, retards, pénalités et réservations.

**Projet réalisé par :** Douae Boukraa, Houda Bouyanchouch

## Deux profils

- **Bibliothécaire** (utilisateur "staff") : gère tout.
- **Adhérent** : cherche des livres, réserve un livre indisponible, voit son historique.

## Installation (Windows, PowerShell)

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py donnees_demo
python manage.py runserver
```

Ouvrir http://127.0.0.1:8000/ puis se connecter avec le compte créé par `createsuperuser`
(c'est le compte bibliothécaire). Les adhérents se créent ensuite depuis le menu **Adhérents**.

## Tests

```
python manage.py test
```

## Règles

- Durée d'un emprunt : 14 jours. Pénalité : 1 DH par jour de retard
  (modifiable dans `gestion/models.py`).
- Un livre sans exemplaire disponible ne peut pas être emprunté, mais peut être réservé.

## Déploiement sur Render

1. Pousser le projet sur GitHub.
2. Render > New > Web Service > choisir le dépôt.
3. Build Command : `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
4. Start Command : `gunicorn config.wsgi`
5. Variables d'environnement : `SECRET_KEY` (une valeur aléatoire), `DEBUG` = `0`.

Remarque : la base SQLite de Render gratuit est effacée à chaque redéploiement.
Créer le compte bibliothécaire via l'onglet Shell de Render :
`python manage.py createsuperuser`.

## Importer des livres depuis un CSV (Kaggle)

Un petit extrait (`books.csv`, 40 livres) est fourni :

```
python manage.py importer_livres livres_exemple.csv
```

Le jeu de données complet (Goodbooks-10k, fichier `books.csv`) s'importe de la même façon
(`--max 500` pour limiter le nombre de livres). Sans colonne de catégorie, les livres vont dans « Divers ».
