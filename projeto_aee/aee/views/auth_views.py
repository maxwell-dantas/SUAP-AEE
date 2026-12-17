from django.contrib.auth.views import LoginView
from django.urls import reverse

from ..forms import AEEAuthenticationForm


class AEELoginView(LoginView):
    template_name = "aee/login.html"
    authentication_form = AEEAuthenticationForm

    def form_valid(self, form):
        if not form.get_user().groups.filter(
            name__in=("equipe_aee", "coordenacao_aee", "docente")
        ).exists():
            form.add_error(None, "Esta conta não possui um perfil autorizado.")
            return self.form_invalid(form)
        return super().form_valid(form)

    def get_default_redirect_url(self):
        grupos = set(self.request.user.groups.values_list("name", flat=True))
        if "equipe_aee" in grupos:
            return reverse("aee:estudante_list")
        if "coordenacao_aee" in grupos:
            return reverse("aee:painel")
        return reverse("aee:meus_estudantes")
