from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from aee.models import Estudante, HistoricoPEI, PEI


class PEIViewTests(TestCase):
    def setUp(self):
        self.equipe = User.objects.create_user("equipe", password="senha")
        self.equipe.groups.add(Group.objects.create(name="equipe_aee"))
        self.coordenador = User.objects.create_user("coordenador", password="senha")
        self.coordenador.groups.add(Group.objects.create(name="coordenacao_aee"))
        self.estudante = Estudante.objects.create(
            matricula="12345678901234",
            nome="Ana Silva",
            data_nascimento="2010-01-01",
            curso="Análise e Desenvolvimento de Sistemas",
            necessidade=["TEA"],
        )

    def criar_pei(self, situacao=PEI.Situacao.RASCUNHO, versao=1):
        return PEI.objects.create(
            estudante=self.estudante,
            periodo="2026.1",
            objetivos="Desenvolver autonomia.",
            adaptacoes="Material ampliado.",
            situacao=situacao,
            versao=versao,
            autor=self.equipe,
        )

    def test_equipe_cria_pei_como_rascunho_na_versao_um(self):
        self.client.force_login(self.equipe)

        resposta = self.client.post(
            reverse("aee:pei_create"),
            {
                "estudante": self.estudante.pk,
                "periodo": "2026.1",
                "objetivos": "Desenvolver autonomia.",
                "adaptacoes": "Material ampliado.",
            },
        )

        pei = PEI.objects.get(estudante=self.estudante)
        self.assertRedirects(resposta, reverse("aee:pei_detail", args=[pei.pk]))
        self.assertEqual(pei.situacao, PEI.Situacao.RASCUNHO)
        self.assertEqual(pei.versao, 1)
        self.assertEqual(pei.autor, self.equipe)

    def test_formulario_mostra_exemplo_de_formato_para_periodo(self):
        self.client.force_login(self.equipe)

        resposta = self.client.get(reverse("aee:pei_create"))

        self.assertContains(resposta, 'placeholder="Ex.: 2026.1"')

    def test_segundo_pei_inicial_para_mesmo_estudante_e_periodo_e_rejeitado(self):
        self.criar_pei()
        self.client.force_login(self.equipe)

        resposta = self.client.post(
            reverse("aee:pei_create"),
            {
                "estudante": self.estudante.pk,
                "periodo": "2026.1",
                "objetivos": "Outros objetivos.",
                "adaptacoes": "Outras adaptações.",
            },
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertIn("periodo", resposta.context["form"].errors)
        self.assertEqual(PEI.objects.filter(estudante=self.estudante).count(), 1)

    def test_get_na_rota_de_transicao_nao_altera_situacao(self):
        pei = self.criar_pei()
        self.client.force_login(self.equipe)

        resposta = self.client.get(reverse("aee:pei_transition", args=[pei.pk]))

        pei.refresh_from_db()
        self.assertEqual(resposta.status_code, 405)
        self.assertEqual(pei.situacao, PEI.Situacao.RASCUNHO)
        self.assertFalse(HistoricoPEI.objects.exists())

    def test_coordenacao_nao_pode_enviar_rascunho_para_analise(self):
        pei = self.criar_pei()
        self.client.force_login(self.coordenador)

        resposta = self.client.post(
            reverse("aee:pei_transition", args=[pei.pk]),
            {"situacao_nova": PEI.Situacao.EM_ANALISE},
        )

        pei.refresh_from_db()
        self.assertEqual(resposta.status_code, 403)
        self.assertEqual(pei.situacao, PEI.Situacao.RASCUNHO)
        self.assertFalse(HistoricoPEI.objects.exists())

    def test_equipe_nao_pode_aprovar_pei_por_post_direto(self):
        pei = self.criar_pei(situacao=PEI.Situacao.EM_ANALISE)
        self.client.force_login(self.equipe)

        resposta = self.client.post(
            reverse("aee:pei_transition", args=[pei.pk]),
            {"situacao_nova": PEI.Situacao.APROVADO},
        )

        pei.refresh_from_db()
        self.assertEqual(resposta.status_code, 403)
        self.assertEqual(pei.situacao, PEI.Situacao.EM_ANALISE)
        self.assertFalse(HistoricoPEI.objects.exists())

    def test_devolucao_sem_justificativa_nao_altera_situacao(self):
        pei = self.criar_pei(situacao=PEI.Situacao.EM_ANALISE)
        self.client.force_login(self.coordenador)

        resposta = self.client.post(
            reverse("aee:pei_transition", args=[pei.pk]),
            {"situacao_nova": PEI.Situacao.DEVOLVIDO},
        )

        pei.refresh_from_db()
        self.assertEqual(resposta.status_code, 400)
        self.assertContains(resposta, "A devolução exige uma justificativa.", status_code=400)
        self.assertEqual(pei.situacao, PEI.Situacao.EM_ANALISE)
        self.assertFalse(HistoricoPEI.objects.exists())

    def test_pei_aprovado_nao_pode_ser_editado(self):
        pei = self.criar_pei(situacao=PEI.Situacao.APROVADO)
        self.client.force_login(self.equipe)

        resposta = self.client.post(
            reverse("aee:pei_update", args=[pei.pk]),
            {
                "estudante": self.estudante.pk,
                "periodo": "2026.1",
                "objetivos": "Alteração não permitida.",
                "adaptacoes": "Alteração não permitida.",
            },
        )

        self.assertEqual(resposta.status_code, 403)
        pei.refresh_from_db()
        self.assertEqual(pei.objetivos, "Desenvolver autonomia.")

    def test_nova_versao_cria_rascunho_e_preserva_aprovada(self):
        pei = self.criar_pei(situacao=PEI.Situacao.APROVADO)
        self.client.force_login(self.equipe)

        resposta = self.client.post(reverse("aee:pei_new_version", args=[pei.pk]))

        nova_versao = PEI.objects.get(estudante=self.estudante, versao=2)
        self.assertRedirects(
            resposta,
            reverse("aee:pei_detail", args=[nova_versao.pk]),
        )
        self.assertEqual(nova_versao.situacao, PEI.Situacao.RASCUNHO)
        self.assertEqual(PEI.objects.get(pk=pei.pk).situacao, PEI.Situacao.APROVADO)

    def test_transicao_autorizada_cria_historico(self):
        pei = self.criar_pei()
        self.client.force_login(self.equipe)

        resposta = self.client.post(
            reverse("aee:pei_transition", args=[pei.pk]),
            {"situacao_nova": PEI.Situacao.EM_ANALISE},
        )

        self.assertRedirects(resposta, reverse("aee:pei_detail", args=[pei.pk]))
        historico = HistoricoPEI.objects.get(pei=pei)
        self.assertEqual(historico.usuario, self.equipe)
        self.assertEqual(historico.situacao_anterior, PEI.Situacao.RASCUNHO)
        self.assertEqual(historico.situacao_nova, PEI.Situacao.EM_ANALISE)
