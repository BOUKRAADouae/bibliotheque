from django import forms
from django.contrib.auth.models import User
from .models import Adherent, Emprunt, Livre


class LivreForm(forms.ModelForm):
    class Meta:
        model = Livre
        fields = ['titre', 'auteur', 'categorie', 'exemplaires']


class EmpruntForm(forms.ModelForm):
    class Meta:
        model = Emprunt
        fields = ['livre', 'adherent']

    def clean_livre(self):
        livre = self.cleaned_data['livre']
        if not livre.disponible:
            raise forms.ValidationError("Ce livre n'est pas disponible (il peut être réservé).")
        return livre


class AdherentForm(forms.Form):
    username = forms.CharField(label="Identifiant", max_length=150)
    password = forms.CharField(label="Mot de passe", widget=forms.PasswordInput)
    first_name = forms.CharField(label="Prénom", max_length=100)
    last_name = forms.CharField(label="Nom", max_length=100)
    telephone = forms.CharField(label="Téléphone", max_length=20, required=False)

    def clean_username(self):
        u = self.cleaned_data['username']
        if User.objects.filter(username=u).exists():
            raise forms.ValidationError("Cet identifiant existe déjà.")
        return u

    def save(self):
        d = self.cleaned_data
        user = User.objects.create_user(d['username'], password=d['password'],
                                        first_name=d['first_name'], last_name=d['last_name'])
        return Adherent.objects.create(user=user, telephone=d['telephone'])


class AdherentModifForm(forms.Form):
    first_name = forms.CharField(label="Prénom", max_length=100)
    last_name = forms.CharField(label="Nom", max_length=100)
    telephone = forms.CharField(label="Téléphone", max_length=20, required=False)
