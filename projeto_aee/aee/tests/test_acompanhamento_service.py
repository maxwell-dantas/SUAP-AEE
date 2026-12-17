from django.contrib.auth.models import Group, User
from django.core.exceptions import PermissionDenied
from django.test import TestCase

from aee.models import Acompanhamento, Estudante
from aee.services.acompanhamento_service import AcompanhamentoService


class AcompanhamentoServiceTests(TestCase):
    def setUp(self):
        self.docente = User.objects.create_user("docente", password="senha")
        grupo_docente = Group.objects.create(name="docente")
        self.docente.groups.add(grupo_docente)
        self.outro_docente = User.objects.create_user("outro", password="senha")
        self.outro_docente.groups.add(grupo_docente)
        self.estudante = Estudante.objects.create(
            matricula="12345678901234",
            nome="Ana Silva",
            data_nascimento="2010-01-01",
            curso="Análise e Desenvolvimento de Sistemas",
            necessidade=["TEA"],
        )
        self.estudante.docentes.add(self.docente)
        self.acompanhamento = Acompanhamento.objects.create(
            estudante=self.estudante,
            data="2026-11-01",
            autor=self.docente,
            orientacao_pedagogica="Usar instruções objetivas.",
            observacao_sigilosa="Informação restrita à equipe.",
        )

    def test_docente_recebe_apenas_campos_nao_sigilosos(self):
        acompanhamentos, is_docente = AcompanhamentoService.listar_para_estudante(
            self.estudante,
            self.docente,
        )
        acompanhamento = acompanhamentos.get()

        self.assertTrue(is_docente)
        self.assertEqual(
            acompanhamento["orientacao_pedagogica"],
            "Usar instruções objetivas.",
        )
        self.assertNotIn("observacao_sigilosa", acompanhamento)

    def test_docente_nao_vinculado_nao_acessa_acompanhamentos(self):
        with self.assertRaises(PermissionDenied):
            AcompanhamentoService.listar_para_estudante(
                self.estudante,
                self.outro_docente,
            )

    def test_lista_de_docente_contem_apenas_estudantes_vinculados(self):
        estudantes = AcompanhamentoService.listar_estudantes(self.docente)
        self.assertEqual(list(estudantes), [self.estudante])
