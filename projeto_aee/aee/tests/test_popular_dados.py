from io import StringIO

from django.contrib.auth.models import Group, User
from django.core.management import call_command
from django.test import TestCase

from aee.models import Estudante


class PopularDadosCommandTests(TestCase):
    def test_cria_dados_de_demonstracao_idempotentes(self):
        call_command("popular_dados", stdout=StringIO())

        usuarios = {
            "aee1": "equipe_aee",
            "coord1": "coordenacao_aee",
            "prof1": "docente",
            "prof2": "docente",
        }
        for username, nome_grupo in usuarios.items():
            usuario = User.objects.get(username=username)
            self.assertTrue(usuario.check_password("prova123"))
            self.assertEqual(
                list(usuario.groups.values_list("name", flat=True)),
                [nome_grupo],
            )
            self.assertTrue(Group.objects.filter(name=nome_grupo).exists())

        self.assertEqual(Estudante.objects.count(), 5)
        self.assertEqual(Estudante.objects.filter(ativo=False).count(), 1)

        prof1 = User.objects.get(username="prof1")
        prof2 = User.objects.get(username="prof2")
        self.assertEqual(prof1.estudantes.count(), 1)
        self.assertEqual(
            prof1.estudantes.get().matricula,
            "20260000000001",
        )
        self.assertEqual(prof2.estudantes.count(), 0)

        call_command("popular_dados", stdout=StringIO())

        self.assertEqual(User.objects.filter(username__in=usuarios).count(), 4)
        self.assertEqual(Estudante.objects.count(), 5)
        self.assertEqual(prof1.estudantes.count(), 1)
