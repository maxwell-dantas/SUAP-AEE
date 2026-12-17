from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase

from aee.models import Acompanhamento, Estudante
from aee.services.painel_service import PainelService


class PainelServiceTests(TestCase):
    def setUp(self):
        self.autor = User.objects.create_user("autor", password="senha")
        self.estudante_ativo = Estudante.objects.create(
            matricula="12345678901234",
            nome="Ana Silva",
            data_nascimento="2010-01-01",
            curso="Análise e Desenvolvimento de Sistemas",
            necessidade=["TEA"],
        )
        self.estudante_sem_acompanhamento = Estudante.objects.create(
            matricula="12345678901235",
            nome="Bruno Costa",
            data_nascimento="2011-01-01",
            curso="Redes de Computadores",
            necessidade=["TDAH"],
        )
        self.estudante_inativo = Estudante.objects.create(
            matricula="12345678901236",
            nome="Carlos Souza",
            data_nascimento="2012-01-01",
            curso="Administração",
            necessidade=["DISLEXIA"],
            ativo=False,
        )
        for estudante in (self.estudante_ativo, self.estudante_inativo):
            Acompanhamento.objects.create(
                estudante=estudante,
                data=date(2026, 11, 1),
                autor=self.autor,
                orientacao_pedagogica="Orientação registrada.",
                observacao_sigilosa="Observação interna.",
            )

    def test_painel_retorna_apenas_estudantes_ativos_com_acompanhamento(self):
        estudantes = list(PainelService.listar_estudantes_com_acompanhamentos())

        self.assertEqual(estudantes, [self.estudante_ativo])
        self.assertEqual(
            estudantes[0].acompanhamento_mais_recente[0].orientacao_pedagogica,
            "Orientação registrada.",
        )

    def test_consulta_usa_duas_queries_independente_do_numero_de_estudantes(self):
        with self.assertNumQueries(2):
            list(PainelService.listar_estudantes_com_acompanhamentos())
