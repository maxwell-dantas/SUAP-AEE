from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse


class AuthenticationViewTests(TestCase):
    def setUp(self):
        self.usuarios = {}
        for username, grupo in (
            ("aee1", "equipe_aee"),
            ("coord1", "coordenacao_aee"),
            ("prof1", "docente"),
        ):
            usuario = User.objects.create_user(username, password="prova123")
            usuario.groups.add(Group.objects.create(name=grupo))
            self.usuarios[username] = usuario

    def test_pagina_de_login_exibe_contas_de_demonstracao(self):
        resposta = self.client.get("/")

        self.assertEqual(reverse("aee:login"), "/")
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Contas para teste")
        self.assertContains(resposta, "prova123")
        self.assertContains(resposta, 'name="username"')
        self.assertContains(resposta, 'name="password"')

    def test_pagina_protegida_redireciona_para_login(self):
        resposta = self.client.get(reverse("aee:estudante_list"))

        self.assertEqual(resposta.status_code, 302)
        self.assertIn(reverse("aee:login"), resposta.url)
        self.assertIn("next=", resposta.url)

    def test_login_redireciona_perfis_para_suas_paginas_iniciais(self):
        destinos = {
            "aee1": "aee:estudante_list",
            "coord1": "aee:painel",
            "prof1": "aee:meus_estudantes",
        }

        for username, nome_rota in destinos.items():
            with self.subTest(username=username):
                self.client.logout()
                resposta = self.client.post(
                    reverse("aee:login"),
                    {"username": username, "password": "prova123"},
                )
                self.assertRedirects(
                    resposta,
                    reverse(nome_rota),
                    fetch_redirect_response=False,
                )

    def test_login_preserva_destino_original(self):
        resposta = self.client.post(
            reverse("aee:login"),
            {
                "username": "coord1",
                "password": "prova123",
                "next": reverse("aee:pei_list"),
            },
        )

        self.assertRedirects(
            resposta,
            reverse("aee:pei_list"),
            fetch_redirect_response=False,
        )

    def test_senha_invalida_mostra_erro(self):
        resposta = self.client.post(
            reverse("aee:login"),
            {"username": "aee1", "password": "incorreta"},
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Usuário ou senha inválidos.")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_usuario_sem_grupo_autorizado_nao_consegue_entrar(self):
        User.objects.create_user("sem_perfil", password="prova123")

        resposta = self.client.post(
            reverse("aee:login"),
            {"username": "sem_perfil", "password": "prova123"},
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Esta conta não possui um perfil autorizado.")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_retorna_a_pagina_de_login(self):
        self.client.force_login(self.usuarios["aee1"])

        resposta = self.client.post(reverse("aee:logout"))

        self.assertRedirects(
            resposta,
            reverse("aee:login"),
            fetch_redirect_response=False,
        )
        self.assertNotIn("_auth_user_id", self.client.session)
