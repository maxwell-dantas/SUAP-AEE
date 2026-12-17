from django.core.exceptions import PermissionDenied

from ..models import Acompanhamento, Estudante


class AcompanhamentoService:
    @staticmethod
    def listar_estudantes(usuario):
        if usuario.groups.filter(name="equipe_aee").exists():
            return Estudante.objects.order_by("nome")
        if usuario.groups.filter(name="docente").exists():
            return usuario.estudantes.order_by("nome")
        raise PermissionDenied

    @staticmethod
    def listar_para_estudante(estudante, usuario):
        acompanhamentos = Acompanhamento.objects.filter(
            estudante=estudante,
        ).order_by("-data", "-pk")

        if usuario.groups.filter(name="equipe_aee").exists():
            return acompanhamentos.select_related("autor"), False

        if usuario.groups.filter(name="docente").exists():
            if not estudante.docentes.filter(pk=usuario.pk).exists():
                raise PermissionDenied
            return acompanhamentos.values("data", "orientacao_pedagogica"), True

        raise PermissionDenied
