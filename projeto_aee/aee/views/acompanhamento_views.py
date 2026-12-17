from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView

from ..acompanhamento_forms import AcompanhamentoForm
from ..models import Estudante
from ..services.acompanhamento_service import AcompanhamentoService
from .mixins import GroupRequiredMixin


class AEEOrDocenteRequiredMixin(GroupRequiredMixin):
    allowed_groups = ("equipe_aee", "docente")


class MeusEstudantesView(AEEOrDocenteRequiredMixin, ListView):
    model = Estudante
    template_name = "aee/meus_estudantes.html"
    context_object_name = "estudantes"

    def get_queryset(self):
        return AcompanhamentoService.listar_estudantes(self.request.user)


class AcompanhamentoListView(AEEOrDocenteRequiredMixin, ListView):
    template_name = "aee/acompanhamento_list.html"
    context_object_name = "acompanhamentos"

    def get_queryset(self):
        self.estudante = get_object_or_404(
            Estudante,
            pk=self.kwargs["estudante_pk"],
        )
        acompanhamentos, self.is_docente = (
            AcompanhamentoService.listar_para_estudante(
                self.estudante,
                self.request.user,
            )
        )
        return acompanhamentos

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "estudante": self.estudante,
                "is_docente": self.is_docente,
            }
        )
        return context


class AcompanhamentoCreateView(GroupRequiredMixin, CreateView):
    allowed_groups = ("equipe_aee",)
    form_class = AcompanhamentoForm
    template_name = "aee/acompanhamento_form.html"

    def get_estudante(self):
        if not hasattr(self, "_estudante"):
            self._estudante = get_object_or_404(
                Estudante,
                pk=self.kwargs["estudante_pk"],
            )
        return self._estudante

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["estudante"] = self.get_estudante()
        return context

    def form_valid(self, form):
        form.instance.estudante = self.get_estudante()
        form.instance.autor = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, "Acompanhamento registrado com sucesso.")
        return response

    def get_success_url(self):
        return reverse_lazy(
            "aee:acompanhamento_list",
            kwargs={"estudante_pk": self.get_estudante().pk},
        )
