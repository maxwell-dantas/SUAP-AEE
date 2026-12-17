from django.db.models import Exists, OuterRef, Prefetch

from ..models import Acompanhamento, Estudante


class PainelService:
    @staticmethod
    def listar_estudantes_com_acompanhamentos():
        acompanhamento_recente = (
            Acompanhamento.objects.only(
                "id",
                "estudante_id",
                "data",
                "orientacao_pedagogica",
            )
            .order_by("-data", "-pk")[:1]
        )
        return (
            Estudante.objects.filter(ativo=True)
            .filter(
                Exists(
                    Acompanhamento.objects.filter(estudante_id=OuterRef("pk"))
                )
            )
            .order_by("nome")
            .prefetch_related(
                Prefetch(
                    "acompanhamentos",
                    queryset=acompanhamento_recente,
                    to_attr="acompanhamento_mais_recente",
                )
            )
        )
