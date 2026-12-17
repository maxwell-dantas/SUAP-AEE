from django.test import TestCase

from aee.models import Estudante
from aee.services.estudante_service import EstudanteService


class EstudanteServiceTests(TestCase):
    def setUp(self):
        for indice in range(12):
            Estudante.objects.create(
                matricula=f"{indice:014d}",
                nome=f"Estudante {indice}",
                data_nascimento="2010-01-01",
                curso="Análise e Desenvolvimento de Sistemas",
                necessidade=["TEA"] if indice % 2 == 0 else ["TDAH"],
            )

    def test_servico_retorna_estudantes_ativos(self):
        estudantes = EstudanteService.listar_estudantes()
        self.assertEqual(len(estudantes), 12)

    def test_busca_e_filtro_de_necessidade_podem_ser_combinados(self):
        estudantes = EstudanteService.listar_estudantes(
            busca="Estudante",
            necessidades=["TEA"],
        )
        self.assertTrue(all("TEA" in item.necessidade for item in estudantes))

    def test_multiplas_necessidades_encontram_qualquer_correspondencia(self):
        estudantes = EstudanteService.listar_estudantes(necessidades=["TEA", "TDAH"])
        self.assertEqual(len(estudantes), 12)
