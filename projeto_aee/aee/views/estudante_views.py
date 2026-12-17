from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, UpdateView, View
from django.shortcuts import get_object_or_404, redirect

from ..forms import EstudanteForm
from ..models import Estudante
from ..services.estudante_service import EstudanteService


class EquipeAEERequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    raise_exception = True

    def test_func(self):
        return self.request.user.groups.filter(name="equipe_aee").exists()


class EstudanteListView(EquipeAEERequiredMixin, ListView):
    model = Estudante
    template_name = "aee/estudante_list.html"
    context_object_name = "estudantes"
    paginate_by = 10

    def get_queryset(self):
        self.busca = self.request.GET.get("busca", "").strip()
        necessidades_validas = {
            valor for valor, _ in Estudante.Necessidade.choices
        }
        self.necessidades_selecionadas = [
            valor
            for valor in self.request.GET.getlist("necessidade")
            if valor in necessidades_validas
        ]
        return EstudanteService.listar_estudantes(
            busca=self.busca,
            necessidades=self.necessidades_selecionadas,
        )

    def paginate_queryset(self, queryset, page_size):
        paginator = self.get_paginator(
            queryset,
            page_size,
            orphans=self.get_paginate_orphans(),
            allow_empty_first_page=self.get_allow_empty(),
        )
        page = paginator.get_page(self.request.GET.get(self.page_kwarg, 1))
        return paginator, page, page.object_list, page.has_other_pages()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if context.get("page_obj") is not None:
            context["estudantes"] = context["page_obj"]
        context.update(
            {
                "busca": self.busca,
                "necessidades_selecionadas": self.necessidades_selecionadas,
                "necessidades": Estudante.Necessidade.choices,
            }
        )
        return context


class EstudanteCreateView(EquipeAEERequiredMixin, CreateView):
    model = Estudante
    form_class = EstudanteForm
    template_name = "aee/estudante_form.html"
    success_url = reverse_lazy("aee:estudante_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = "Cadastrar estudante"
        return context

    def form_valid(self, form):
        messages.success(self.request, "Estudante cadastrado com sucesso.")
        return super().form_valid(form)


class EstudanteUpdateView(EquipeAEERequiredMixin, UpdateView):
    model = Estudante
    form_class = EstudanteForm
    template_name = "aee/estudante_form.html"
    success_url = reverse_lazy("aee:estudante_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = "Editar estudante"
        return context

    def form_valid(self, form):
        messages.success(self.request, "Dados do estudante atualizados com sucesso.")
        return super().form_valid(form)


class EstudanteInactivateView(EquipeAEERequiredMixin, View):
    http_method_names = ["post"]

    def post(self, request, pk):
        estudante = get_object_or_404(Estudante, pk=pk)
        estudante.ativo = False
        estudante.save(update_fields=["ativo"])
        messages.success(request, "Estudante inativado com sucesso.")
        return redirect("aee:estudante_list")
