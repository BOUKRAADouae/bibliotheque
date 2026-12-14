from datetime import date
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q, ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, FormView, ListView, UpdateView

from .forms import AdherentForm, AdherentModifForm, EmpruntForm, LivreForm
from .models import Adherent, Auteur, Categorie, Emprunt, Livre, Reservation


class Bibliothecaire(LoginRequiredMixin, UserPassesTestMixin):
    """Accès réservé au bibliothécaire (utilisateur 'staff')."""
    def test_func(self):
        return self.request.user.is_staff


class Suppression(Bibliothecaire, DeleteView):
    template_name = 'gestion/confirm_delete.html'

    def form_valid(self, form):
        try:
            reponse = super().form_valid(form)
            messages.success(self.request, "Supprimé.")
            return reponse
        except ProtectedError:
            messages.error(self.request, "Suppression impossible : élément utilisé ailleurs.")
            return redirect(self.success_url)


# ---------- Accueil / tableau de bord ----------
@login_required
def accueil(request):
    if request.user.is_staff:
        ctx = {
            'nb_livres': Livre.objects.count(),
            'nb_adherents': Adherent.objects.count(),
            'nb_en_cours': Emprunt.objects.filter(date_retour_reelle__isnull=True).count(),
            'top': Livre.objects.annotate(n=Count('emprunt')).filter(n__gt=0).order_by('-n')[:5],
            'retards': Emprunt.objects.filter(date_retour_reelle__isnull=True,
                                              date_retour_prevue__lt=date.today()),
        }
    else:
        ctx = {'adherent': getattr(request.user, 'adherent', None)}
    return render(request, 'gestion/accueil.html', ctx)


# ---------- Livres ----------
@login_required
def livres(request):
    q = request.GET.get('q', '').strip()
    liste = Livre.objects.select_related('auteur', 'categorie')
    if q:
        liste = liste.filter(Q(titre__icontains=q) | Q(auteur__nom__icontains=q) |
                             Q(auteur__prenom__icontains=q) | Q(categorie__nom__icontains=q))
    return render(request, 'gestion/livres.html', {'livres': liste, 'q': q})


class LivreAjout(Bibliothecaire, CreateView):
    form_class = LivreForm
    template_name = 'gestion/form.html'
    success_url = reverse_lazy('livres')
    extra_context = {'titre': 'Ajouter un livre'}


class LivreModif(Bibliothecaire, UpdateView):
    model = Livre
    form_class = LivreForm
    template_name = 'gestion/form.html'
    success_url = reverse_lazy('livres')
    extra_context = {'titre': 'Modifier un livre'}


class LivreSuppr(Suppression):
    model = Livre
    success_url = reverse_lazy('livres')


# ---------- Auteurs et catégories ----------
class AuteurListe(Bibliothecaire, ListView):
    model = Auteur
    template_name = 'gestion/simple_liste.html'
    extra_context = {'titre': 'Auteurs', 'ajout': 'auteur_ajouter', 'suppr': 'auteur_supprimer'}


class AuteurAjout(Bibliothecaire, CreateView):
    model = Auteur
    fields = ['prenom', 'nom']
    template_name = 'gestion/form.html'
    success_url = reverse_lazy('auteurs')
    extra_context = {'titre': 'Ajouter un auteur'}


class AuteurSuppr(Suppression):
    model = Auteur
    success_url = reverse_lazy('auteurs')


class CategorieListe(Bibliothecaire, ListView):
    model = Categorie
    template_name = 'gestion/simple_liste.html'
    extra_context = {'titre': 'Catégories', 'ajout': 'categorie_ajouter', 'suppr': 'categorie_supprimer'}


class CategorieAjout(Bibliothecaire, CreateView):
    model = Categorie
    fields = ['nom']
    template_name = 'gestion/form.html'
    success_url = reverse_lazy('categories')
    extra_context = {'titre': 'Ajouter une catégorie'}


class CategorieSuppr(Suppression):
    model = Categorie
    success_url = reverse_lazy('categories')


# ---------- Adhérents ----------
class AdherentListe(Bibliothecaire, ListView):
    model = Adherent
    template_name = 'gestion/adherents.html'


class AdherentAjout(Bibliothecaire, FormView):
    form_class = AdherentForm
    template_name = 'gestion/form.html'
    success_url = reverse_lazy('adherents')
    extra_context = {'titre': 'Ajouter un adhérent'}

    def form_valid(self, form):
        form.save()
        return redirect(self.success_url)


class AdherentModif(Bibliothecaire, UpdateView):
    model = Adherent
    form_class = AdherentModifForm
    template_name = 'gestion/form.html'
    success_url = reverse_lazy('adherents')
    extra_context = {'titre': 'Modifier un adhérent'}

    def get_initial(self):
        u = self.object.user
        return {'first_name': u.first_name, 'last_name': u.last_name,
                'telephone': self.object.telephone}

    def get_form_kwargs(self):
        kw = super().get_form_kwargs()
        kw.pop('instance', None)
        return kw

    def form_valid(self, form):
        d = form.cleaned_data
        u = self.object.user
        u.first_name, u.last_name = d['first_name'], d['last_name']
        u.save()
        self.object.telephone = d['telephone']
        self.object.save()
        return redirect(self.success_url)


class AdherentSuppr(Suppression):
    model = Adherent
    success_url = reverse_lazy('adherents')

    def form_valid(self, form):
        try:
            self.object.delete()
            self.object.user.delete()
            messages.success(self.request, "Adhérent supprimé.")
        except ProtectedError:
            messages.error(self.request, "Suppression impossible : cet adhérent a des emprunts.")
        return redirect(self.success_url)


@login_required
def historique(request, pk):
    adherent = get_object_or_404(Adherent, pk=pk)
    if not request.user.is_staff and adherent.user_id != request.user.id:
        raise PermissionDenied
    emprunts = adherent.emprunt_set.select_related('livre').order_by('-date_emprunt')
    return render(request, 'gestion/historique.html', {'adherent': adherent, 'emprunts': emprunts})


# ---------- Emprunts / retours ----------
class EmpruntListe(Bibliothecaire, ListView):
    template_name = 'gestion/emprunts.html'

    def get_queryset(self):
        qs = Emprunt.objects.select_related('livre', 'adherent__user').order_by('-date_emprunt')
        if self.request.GET.get('en_cours'):
            qs = qs.filter(date_retour_reelle__isnull=True)
        return qs


class EmpruntAjout(Bibliothecaire, CreateView):
    form_class = EmpruntForm
    template_name = 'gestion/form.html'
    success_url = reverse_lazy('emprunts')
    extra_context = {'titre': 'Nouvel emprunt'}


@require_POST
@login_required
def retour(request, pk):
    if not request.user.is_staff:
        raise PermissionDenied
    emprunt = get_object_or_404(Emprunt, pk=pk, date_retour_reelle__isnull=True)
    emprunt.date_retour_reelle = date.today()
    emprunt.save()
    if emprunt.jours_retard:
        messages.error(request, f"Retour en retard de {emprunt.jours_retard} jour(s) : "
                                f"pénalité de {emprunt.penalite} DH.")
    else:
        messages.success(request, "Retour enregistré, sans retard.")
    return redirect('emprunts')


# ---------- Réservation ----------
@require_POST
@login_required
def reserver(request, pk):
    livre = get_object_or_404(Livre, pk=pk)
    adherent = getattr(request.user, 'adherent', None)
    if request.user.is_staff or adherent is None:
        raise PermissionDenied
    if livre.disponible:
        messages.error(request, "Ce livre est disponible, pas besoin de le réserver.")
    else:
        Reservation.objects.get_or_create(livre=livre, adherent=adherent)
        messages.success(request, "Livre réservé.")
    return redirect('livres')
