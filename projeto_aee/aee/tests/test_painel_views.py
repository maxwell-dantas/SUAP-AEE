from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from aee.models import Acompanhamento, Estudante


class PainelViewTests(TestCase):
    def setUp(self):
        self.equipe = User.objects.create_user("equipe", password="senha")
        self.equipe.groups.add(Group.objects.create(name="equipe_aee"))
        self.coordenador = User.objects.create_user("coordenador", password="senha")
        self.coordenador.groups.add(Group.objects.create(name="coordenacao_aee"))
        self.docente = User.objects.create_user("docente", password="senha")
        self.docente.groups.add(Group.objects.create(name="docente"))
        self.estudante = Estudante.objects.create(
            matricula="12345678901234",
            nome="Ana Silva",
            data_nascimento="2010-01-01",
            curso="Análise e Desenvolvimento de Sistemas",
            necessidade=["TEA"],
        )
        Acompanhamento.objects.create(
            estudante=self.estudante,
            data="2026-11-01",
            autor=self.equipe,
            orientacao_pedagogica="Usar instruções objetivas.",
            observacao_sigilosa="Informação restrita.",
        )

    def test_equipe_aee_pode_acessar_painel(self):
        self.client.force_login(self.equipe)

        resposta = self.client.get(reverse("aee:painel"))

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, self.estudante.nome)

    def test_coordenacao_pode_acessar_painel(self):
        self.client.force_login(self.coordenador)

        resposta = self.client.get(reverse("aee:painel"))

        self.assertEqual(resposta.status_code, 200)

    def test_docente_nao_pode_acessar_painel(self):
        self.client.force_login(self.docente)

        resposta = self.client.get(reverse("aee:painel"))

        self.assertEqual(resposta.status_code, 403)

    def test_painel_nao_exibe_observacao_sigilosa(self):
        self.client.force_login(self.equipe)

        resposta = self.client.get(reverse("aee:painel"))

        self.assertNotContains(resposta, "Informação restrita.")
