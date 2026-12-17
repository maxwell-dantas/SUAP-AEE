from django.views.generic import ListView

from ..services.painel_service import PainelService
from .mixins import GroupRequiredMixin


class PainelView(GroupRequiredMixin, ListView):
    allowed_groups = ("equipe_aee", "coordenacao_aee")
    template_name = "aee/painel.html"
    context_object_name = "estudantes"

    def get_queryset(self):
        return PainelService.listar_estudantes_com_acompanhamentos()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total_estudantes"] = len(context["estudantes"])
        context["is_equipe"] = self.request.user.groups.filter(
            name="equipe_aee"
        ).exists()
        return context
