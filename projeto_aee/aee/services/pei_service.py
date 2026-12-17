from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Max

from ..models import HistoricoPEI, PEI


class PEIService:
    SITUACOES_LABELS = dict(PEI.Situacao.choices)
    TRANSICOES = {
        (PEI.Situacao.RASCUNHO, PEI.Situacao.EM_ANALISE): "equipe_aee",
        (PEI.Situacao.DEVOLVIDO, PEI.Situacao.EM_ANALISE): "equipe_aee",
        (PEI.Situacao.EM_ANALISE, PEI.Situacao.APROVADO): "coordenacao_aee",
        (PEI.Situacao.EM_ANALISE, PEI.Situacao.DEVOLVIDO): "coordenacao_aee",
    }

    @classmethod
    def transicoes_disponiveis(cls, pei, usuario):
        grupos = set(usuario.groups.values_list("name", flat=True))
        return [
            (situacao_nova, cls.SITUACOES_LABELS[situacao_nova])
            for (situacao_atual, situacao_nova), grupo in cls.TRANSICOES.items()
            if situacao_atual == pei.situacao and grupo in grupos
        ]

    @classmethod
    @transaction.atomic
    def transicionar(cls, pei, situacao_nova, usuario, justificativa=""):
        pei = PEI.objects.select_for_update().get(pk=pei.pk)
        situacao_anterior = pei.situacao
        grupo_necessario = cls.TRANSICOES.get((situacao_anterior, situacao_nova))
        if grupo_necessario is None:
            raise ValidationError("Transição de situação inválida.")
        if not usuario.groups.filter(name=grupo_necessario).exists():
            raise PermissionDenied

        justificativa = (justificativa or "").strip()
        if situacao_nova == PEI.Situacao.DEVOLVIDO and not justificativa:
            raise ValidationError(
                {"justificativa": "A devolução exige uma justificativa."}
            )

        historico = HistoricoPEI(
            pei=pei,
            situacao_anterior=situacao_anterior,
            situacao_nova=situacao_nova,
            usuario=usuario,
            justificativa=justificativa,
        )
        historico.full_clean()

        pei.situacao = situacao_nova
        pei.full_clean()
        pei.save(update_fields=["situacao"])
        historico.save()
        return pei

    @classmethod
    @transaction.atomic
    def criar_nova_versao(cls, pei, usuario):
        pei = PEI.objects.select_for_update().get(pk=pei.pk)
        if not usuario.groups.filter(name="equipe_aee").exists():
            raise PermissionDenied
        if pei.situacao != PEI.Situacao.APROVADO:
            raise ValidationError("Só é possível criar uma nova versão de um PEI aprovado.")

        maior_versao = PEI.objects.filter(
            estudante=pei.estudante,
            periodo=pei.periodo,
        ).aggregate(maior=Max("versao"))["maior"]
        nova_versao = PEI(
            estudante=pei.estudante,
            periodo=pei.periodo,
            objetivos=pei.objetivos,
            adaptacoes=pei.adaptacoes,
            situacao=PEI.Situacao.RASCUNHO,
            versao=(maior_versao or pei.versao) + 1,
            autor=usuario,
        )
        nova_versao.full_clean()
        nova_versao.save()
        return nova_versao
