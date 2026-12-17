from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import Estudante


class AEEAuthenticationForm(AuthenticationForm):
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Usuário ou senha inválidos.",
        "inactive": "Esta conta está inativa.",
    }


class EstudanteForm(forms.ModelForm):
    necessidade = forms.MultipleChoiceField(
        choices=Estudante.Necessidade.choices,
        required=True,
        widget=forms.CheckboxSelectMultiple,
        label="Necessidades",
    )

    class Meta:
        model = Estudante
        fields = [
            "matricula",
            "nome",
            "data_nascimento",
            "curso",
            "necessidade",
            "ativo",
            "docentes",
        ]
        widgets = {
            "data_nascimento": forms.DateInput(
                attrs={"type": "date"},
                format="%Y-%m-%d",
            ),
            "docentes": forms.SelectMultiple(attrs={"size": 8}),
        }

    def clean_necessidade(self):
        return list(self.cleaned_data["necessidade"])
