from django import forms

from .models import Acompanhamento


class AcompanhamentoForm(forms.ModelForm):
    class Meta:
        model = Acompanhamento
        fields = ["data", "orientacao_pedagogica", "observacao_sigilosa"]
        widgets = {
            "data": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "orientacao_pedagogica": forms.Textarea(attrs={"rows": 5}),
            "observacao_sigilosa": forms.Textarea(attrs={"rows": 4}),
        }
