from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from aee.models import Estudante


class EstudanteViewTests(TestCase):
    def setUp(self):
        self.grupo = Group.objects.create(name="equipe_aee")
        self.usuario = User.objects.create_user("aee", password="prova123")
        self.usuario.groups.add(self.grupo)
        self.estudante = Estudante.objects.create(
            matricula="12345678901234",
            nome="Ana Silva",
            data_nascimento="2010-01-01",
            curso="Análise e Desenvolvimento de Sistemas",
            necessidade=["TEA"],
        )

    def test_usuario_fora_do_grupo_recebe_403(self):
        outro = User.objects.create_user("outro", password="prova123")
        self.client.force_login(outro)
        resposta = self.client.get(reverse("aee:estudante_list"))
        self.assertEqual(resposta.status_code, 403)

    def test_lista_mostra_apenas_estudantes_ativos(self):
        inativo = Estudante.objects.create(
            matricula="99999999999999",
            nome="Carlos Souza",
            data_nascimento="2011-01-01",
            curso="Análise e Desenvolvimento de Sistemas",
            necessidade=["TDAH"],
            ativo=False,
        )
        self.client.force_login(self.usuario)
        resposta = self.client.get(reverse("aee:estudante_list"))
        self.assertContains(resposta, self.estudante.nome)
        self.assertNotContains(resposta, inativo.nome)

    def test_lista_pagina_dez_estudantes_por_vez(self):
        for indice in range(10):
            Estudante.objects.create(
                matricula=f"{indice + 1:014d}",
                nome=f"Estudante {indice}",
                data_nascimento="2010-01-01",
                curso="Redes de Computadores",
                necessidade=["TEA"],
            )
        self.client.force_login(self.usuario)
        resposta = self.client.get(reverse("aee:estudante_list"))
        self.assertEqual(len(resposta.context["estudantes"]), 10)
        self.assertEqual(resposta.context["paginator"].count, 11)

    def test_inativacao_nao_exclui_registro(self):
        self.client.force_login(self.usuario)
        resposta = self.client.post(
            reverse("aee:estudante_inactivate", args=[self.estudante.pk])
        )
        self.assertEqual(resposta.status_code, 302)
        self.estudante.refresh_from_db()
        self.assertFalse(self.estudante.ativo)
        self.assertTrue(Estudante.objects.filter(pk=self.estudante.pk).exists())

    def test_cadastro_por_formulario_salva_estudante(self):
        self.client.force_login(self.usuario)
        resposta = self.client.post(
            reverse("aee:estudante_create"),
            {
                "matricula": "98765432109876",
                "nome": "Bruno Costa",
                "data_nascimento": "2012-05-10",
                "curso": "Redes de Computadores",
                "necessidade": ["TEA", "TDAH"],
            },
        )
        self.assertRedirects(resposta, reverse("aee:estudante_list"))
        estudante = Estudante.objects.get(matricula="98765432109876")
        self.assertEqual(estudante.necessidade, ["TEA", "TDAH"])

    def test_formulario_de_cadastro_abre(self):
        self.client.force_login(self.usuario)
        resposta = self.client.get(reverse("aee:estudante_create"))
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Cadastrar estudante")
        self.assertContains(resposta, "Necessidades")

    def test_cadastro_invalido_mostra_erro_de_matricula(self):
        self.client.force_login(self.usuario)
        resposta = self.client.post(
            reverse("aee:estudante_create"),
            {
                "matricula": self.estudante.matricula,
                "nome": "Outro estudante",
                "data_nascimento": "2012-05-10",
                "curso": "Redes de Computadores",
                "necessidade": ["TEA"],
            },
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("matricula", resposta.context["form"].errors)
        self.assertContains(
            resposta,
            str(resposta.context["form"].errors["matricula"][0]),
        )

    def test_lista_filtra_por_multiplas_necessidades(self):
        estudante_tdah = Estudante.objects.create(
            matricula="11111111111111",
            nome="Beatriz TDAH",
            data_nascimento="2011-06-01",
            curso="Análise e Desenvolvimento de Sistemas",
            necessidade=["TDAH"],
        )
        self.client.force_login(self.usuario)
        resposta = self.client.get(
            reverse("aee:estudante_list"),
            {"necessidade": ["TEA", "TDAH"]},
        )
        self.assertContains(resposta, self.estudante.nome)
        self.assertContains(resposta, estudante_tdah.nome)
        self.assertEqual(resposta.content.count(b"checked"), 2)

    def test_cadastro_rejeita_curso_fora_das_opcoes(self):
        self.client.force_login(self.usuario)
        resposta = self.client.post(
            reverse("aee:estudante_create"),
            {
                "matricula": "22222222222222",
                "nome": "Curso inválido",
                "data_nascimento": "2012-05-10",
                "curso": "Ensino Médio",
                "necessidade": ["TEA"],
            },
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("curso", resposta.context["form"].errors)
