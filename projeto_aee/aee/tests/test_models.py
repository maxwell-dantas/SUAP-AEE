from datetime import date, timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase

from aee.models import Estudante


class EstudanteModelTests(TestCase):
    def create_estudante(self, **overrides):
        dados = {
            "matricula": "12345678901234",
            "nome": "Estudante Teste",
            "data_nascimento": date(2010, 1, 1),
            "curso": "Análise e Desenvolvimento de Sistemas",
            "necessidade": ["TEA"],
        }
        dados.update(overrides)
        return Estudante(**dados)

    def test_matricula_deve_ter_14_digitos(self):
        estudante = self.create_estudante(matricula="123")
        with self.assertRaises(ValidationError):
            estudante.full_clean()

    def test_data_nascimento_nao_pode_ser_futura(self):
        estudante = self.create_estudante(
            data_nascimento=date.today() + timedelta(days=1)
        )
        with self.assertRaises(ValidationError):
            estudante.full_clean()

    def test_necessidades_devem_ser_uma_lista_valida(self):
        estudante = self.create_estudante(necessidade=["TEA", "TDAH"])
        estudante.full_clean()

        estudante.necessidade = ["INVALIDA"]
        with self.assertRaises(ValidationError):
            estudante.full_clean()
