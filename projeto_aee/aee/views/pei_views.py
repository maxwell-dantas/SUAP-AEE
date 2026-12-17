from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView, View

from ..models import PEI
from ..pei_forms import PEIForm, PEITransitionForm
from ..services.pei_service import PEIService
from .mixins import GroupRequiredMixin


class EquipeAEERequiredMixin(GroupRequiredMixin):
    allowed_groups = ("equipe_aee",)


class PEIAccessRequiredMixin(GroupRequiredMixin):
    allowed_groups = ("equipe_aee", "coordenacao_aee")


class PEIListView(PEIAccessRequiredMixin, ListView):
    model = PEI
    template_name = "aee/pei_list.html"
    context_object_name = "peis"
    queryset = PEI.objects.select_related("estudante", "autor").order_by(
        "-periodo",
        "estudante__nome",
        "-versao",
    )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["pode_criar"] = self.request.user.groups.filter(
            name="equipe_aee"
        ).exists()
        return context


class PEICreateView(EquipeAEERequiredMixin, CreateView):
    model = PEI
    form_class = PEIForm
    template_name = "aee/pei_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = "Criar PEI"
        return context

    def form_valid(self, form):
        form.instance.autor = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, "PEI criado como rascunho.")
        return response

    def get_success_url(self):
        return reverse_lazy("aee:pei_detail", kwargs={"pk": self.object.pk})


class PEIUpdateView(EquipeAEERequiredMixin, UpdateView):
    model = PEI
    form_class = PEIForm
    template_name = "aee/pei_form.html"

    def get_object(self, queryset=None):
        pei = super().get_object(queryset)
        if pei.situacao == PEI.Situacao.APROVADO:
            raise PermissionDenied
        return pei

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = "Editar PEI"
        return context

    def form_valid(self, form):
        form.instance.autor = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, "PEI atualizado com sucesso.")
        return response

    def get_success_url(self):
        return reverse_lazy("aee:pei_detail", kwargs={"pk": self.object.pk})


class PEIDetailView(PEIAccessRequiredMixin, DetailView):
    model = PEI
    template_name = "aee/pei_detail.html"
    context_object_name = "pei"

    def get_queryset(self):
        return PEI.objects.select_related("estudante", "autor")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        pei = self.object
        is_equipe = self.request.user.groups.filter(name="equipe_aee").exists()
        transicao_form = context.get("transicao_form")
        if transicao_form is None:
            transicao_form = PEITransitionForm(
                pei=pei,
                usuario=self.request.user,
            )
        context.update(
            {
                "historicos": pei.historicos.select_related("usuario").order_by(
                    "-data_hora"
                ),
                "transicao_form": transicao_form,
                "pode_editar": is_equipe and pei.situacao != PEI.Situacao.APROVADO,
                "pode_criar_versao": (
                    is_equipe and pei.situacao == PEI.Situacao.APROVADO
                ),
            }
        )
        return context


class PEITransitionView(PEIAccessRequiredMixin, View):
    http_method_names = ["post"]

    def post(self, request, pk):
        pei = get_object_or_404(PEI, pk=pk)
        form = PEITransitionForm(request.POST, pei=pei, usuario=request.user)
        try:
            PEIService.transicionar(
                pei=pei,
                situacao_nova=request.POST.get("situacao_nova", ""),
                usuario=request.user,
                justificativa=request.POST.get("justificativa", ""),
            )
        except PermissionDenied:
            raise
        except ValidationError as error:
            form.is_valid()
            if not form.errors:
                form.add_error(None, error)
        else:
            messages.success(request, "Situação do PEI atualizada.")
            return redirect("aee:pei_detail", pk=pei.pk)

        view = PEIDetailView()
        view.setup(request, pk=pk)
        view.object = pei
        context = view.get_context_data(transicao_form=form)
        return render(request, view.template_name, context, status=400)


class PEINewVersionView(EquipeAEERequiredMixin, View):
    http_method_names = ["post"]

    def post(self, request, pk):
        pei = get_object_or_404(PEI, pk=pk)
        try:
            nova_versao = PEIService.criar_nova_versao(pei, request.user)
        except ValidationError as error:
            for mensagem in error.messages:
                messages.error(request, mensagem)
            return redirect("aee:pei_detail", pk=pei.pk)

        messages.success(request, f"Versão {nova_versao.versao} criada como rascunho.")
        return redirect("aee:pei_detail", pk=nova_versao.pk)
