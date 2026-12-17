from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from aee.models import Acompanhamento, Estudante


class AcompanhamentoViewTests(TestCase):
    def setUp(self):
        self.equipe = User.objects.create_user("equipe", password="senha")
        self.equipe.groups.add(Group.objects.create(name="equipe_aee"))
        self.docente = User.objects.create_user("docente", password="senha")
        grupo_docente = Group.objects.create(name="docente")
        self.docente.groups.add(grupo_docente)
        self.docente_nao_vinculado = User.objects.create_user(
            "docente2",
            password="senha",
        )
        self.docente_nao_vinculado.groups.add(grupo_docente)
        self.estudante = Estudante.objects.create(
            matricula="12345678901234",
            nome="Ana Silva",
            data_nascimento="2010-01-01",
            curso="Análise e Desenvolvimento de Sistemas",
            necessidade=["TEA"],
        )
        self.estudante.docentes.add(self.docente)

    def criar_acompanhamento(self, data, orientacao, observacao):
        return Acompanhamento.objects.create(
            estudante=self.estudante,
            data=data,
            autor=self.equipe,
            orientacao_pedagogica=orientacao,
            observacao_sigilosa=observacao,
        )

    def test_equipe_registra_acompanhamento_com_autor_automatico(self):
        self.client.force_login(self.equipe)

        resposta = self.client.post(
            reverse(
                "aee:acompanhamento_create",
                args=[self.estudante.pk],
            ),
            {
                "data": "2026-11-01",
                "orientacao_pedagogica": "Dividir as atividades em etapas.",
                "observacao_sigilosa": "Conversa com a família.",
            },
        )

        acompanhamento = Acompanhamento.objects.get(estudante=self.estudante)
        self.assertRedirects(
            resposta,
            reverse("aee:acompanhamento_list", args=[self.estudante.pk]),
        )
        self.assertEqual(acompanhamento.autor, self.equipe)

    def test_docente_nao_pode_registrar_acompanhamento(self):
        self.client.force_login(self.docente)

        resposta = self.client.post(
            reverse(
                "aee:acompanhamento_create",
                args=[self.estudante.pk],
            ),
            {
                "data": "2026-11-01",
                "orientacao_pedagogica": "Orientação.",
                "observacao_sigilosa": "Restrito.",
            },
        )

        self.assertEqual(resposta.status_code, 403)
        self.assertFalse(Acompanhamento.objects.exists())

    def test_data_futura_e_rejeitada_no_formulario(self):
        self.client.force_login(self.equipe)

        resposta = self.client.post(
            reverse(
                "aee:acompanhamento_create",
                args=[self.estudante.pk],
            ),
            {
                "data": "2099-01-01",
                "orientacao_pedagogica": "Orientação.",
                "observacao_sigilosa": "Restrito.",
            },
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertIn("data", resposta.context["form"].errors)
        self.assertFalse(Acompanhamento.objects.exists())

    def test_docente_vinculado_ve_orientacoes_sem_observacao_sigilosa(self):
        self.criar_acompanhamento(
            "2026-03-01",
            "Orientação mais antiga.",
            "Segredo antigo.",
        )
        self.criar_acompanhamento(
            "2026-11-01",
            "Orientação mais recente.",
            "Segredo que nunca deve ir ao HTML.",
        )
        self.client.force_login(self.docente)

        resposta = self.client.get(
            reverse("aee:acompanhamento_list", args=[self.estudante.pk])
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Orientação mais recente.")
        self.assertContains(resposta, "Orientação mais antiga.")
        self.assertNotContains(resposta, "Segredo que nunca deve ir ao HTML.")
        self.assertLess(
            resposta.content.index("Orientação mais recente.".encode()),
            resposta.content.index("Orientação mais antiga.".encode()),
        )
        self.assertNotIn(
            "observacao_sigilosa",
            resposta.context["acompanhamentos"][0],
        )

    def test_docente_nao_vinculado_recebe_403_mesmo_com_url_direta(self):
        self.client.force_login(self.docente_nao_vinculado)

        resposta = self.client.get(
            reverse("aee:acompanhamento_list", args=[self.estudante.pk])
        )

        self.assertEqual(resposta.status_code, 403)

    def test_equipe_pode_ver_observacao_sigilosa(self):
        self.criar_acompanhamento(
            "2026-11-01",
            "Orientação pedagógica.",
            "Informação da equipe AEE.",
        )
        self.client.force_login(self.equipe)

        resposta = self.client.get(
            reverse("aee:acompanhamento_list", args=[self.estudante.pk])
        )

        self.assertContains(resposta, "Informação da equipe AEE.")

    def test_docente_lista_somente_seus_estudantes(self):
        outro_estudante = Estudante.objects.create(
            matricula="98765432109876",
            nome="Bruno Costa",
            data_nascimento="2011-01-01",
            curso="Redes de Computadores",
            necessidade=["TDAH"],
        )
        self.client.force_login(self.docente)

        resposta = self.client.get(reverse("aee:meus_estudantes"))

        self.assertContains(resposta, self.estudante.nome)
        self.assertNotContains(resposta, outro_estudante.nome)
