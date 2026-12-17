from django import forms

from .models import PEI
from .services.pei_service import PEIService


class PEIForm(forms.ModelForm):
    class Meta:
        model = PEI
        fields = ["estudante", "periodo", "objetivos", "adaptacoes"]
        widgets = {
            "periodo": forms.TextInput(attrs={"placeholder": "Ex.: 2026.1"}),
            "objetivos": forms.Textarea(attrs={"rows": 5}),
            "adaptacoes": forms.Textarea(attrs={"rows": 5}),
        }


class PEITransitionForm(forms.Form):
    situacao_nova = forms.ChoiceField(label="Nova situação")
    justificativa = forms.CharField(
        required=False,
        label="Justificativa",
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    def __init__(self, *args, pei, usuario, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["situacao_nova"].choices = PEIService.transicoes_disponiveis(
            pei,
            usuario,
        )

    def clean(self):
        cleaned_data = super().clean()
        if (
            cleaned_data.get("situacao_nova") == PEI.Situacao.DEVOLVIDO
            and not cleaned_data.get("justificativa", "").strip()
        ):
            self.add_error("justificativa", "A devolução exige uma justificativa.")
        return cleaned_data
