from django.contrib.auth.models import Group, User
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase

from aee.models import Estudante, PEI
from aee.services.pei_service import PEIService


class PEIServiceTests(TestCase):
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

    def test_equipe_envia_rascunho_para_analise_e_registra_historico(self):
        pei = self.criar_pei()

        PEIService.transicionar(
            pei,
            PEI.Situacao.EM_ANALISE,
            self.equipe,
        )

        pei.refresh_from_db()
        historico = pei.historicos.get()
        self.assertEqual(pei.situacao, PEI.Situacao.EM_ANALISE)
        self.assertEqual(historico.situacao_anterior, PEI.Situacao.RASCUNHO)
        self.assertEqual(historico.situacao_nova, PEI.Situacao.EM_ANALISE)
        self.assertEqual(historico.usuario, self.equipe)

    def test_coordenacao_aprova_pei_em_analise(self):
        pei = self.criar_pei(situacao=PEI.Situacao.EM_ANALISE)

        PEIService.transicionar(
            pei,
            PEI.Situacao.APROVADO,
            self.coordenador,
        )

        pei.refresh_from_db()
        self.assertEqual(pei.situacao, PEI.Situacao.APROVADO)
        self.assertEqual(pei.historicos.get().situacao_nova, PEI.Situacao.APROVADO)

    def test_equipe_reenvia_pei_devolvido_para_analise(self):
        pei = self.criar_pei(situacao=PEI.Situacao.DEVOLVIDO)

        PEIService.transicionar(
            pei,
            PEI.Situacao.EM_ANALISE,
            self.equipe,
        )

        pei.refresh_from_db()
        historico = pei.historicos.get()
        self.assertEqual(pei.situacao, PEI.Situacao.EM_ANALISE)
        self.assertEqual(historico.situacao_anterior, PEI.Situacao.DEVOLVIDO)

    def test_perfil_de_equipe_nao_pode_aprovar(self):
        pei = self.criar_pei(situacao=PEI.Situacao.EM_ANALISE)

        with self.assertRaises(PermissionDenied):
            PEIService.transicionar(pei, PEI.Situacao.APROVADO, self.equipe)

        pei.refresh_from_db()
        self.assertEqual(pei.situacao, PEI.Situacao.EM_ANALISE)
        self.assertFalse(pei.historicos.exists())

    def test_transicao_invalida_e_rejeitada(self):
        pei = self.criar_pei()

        with self.assertRaises(ValidationError):
            PEIService.transicionar(pei, PEI.Situacao.APROVADO, self.coordenador)

        self.assertEqual(pei.historicos.count(), 0)

    def test_devolucao_exige_justificativa_e_registra_historico(self):
        pei = self.criar_pei(situacao=PEI.Situacao.EM_ANALISE)

        with self.assertRaises(ValidationError):
            PEIService.transicionar(pei, PEI.Situacao.DEVOLVIDO, self.coordenador)

        PEIService.transicionar(
            pei,
            PEI.Situacao.DEVOLVIDO,
            self.coordenador,
            justificativa="Rever as adaptações propostas.",
        )

        historico = pei.historicos.get()
        self.assertEqual(historico.situacao_nova, PEI.Situacao.DEVOLVIDO)
        self.assertEqual(historico.justificativa, "Rever as adaptações propostas.")

    def test_nova_versao_preserva_pei_aprovado_e_incrementa_versao(self):
        pei = self.criar_pei(situacao=PEI.Situacao.APROVADO)

        nova_versao = PEIService.criar_nova_versao(pei, self.equipe)

        pei.refresh_from_db()
        self.assertEqual(pei.situacao, PEI.Situacao.APROVADO)
        self.assertEqual(nova_versao.versao, 2)
        self.assertEqual(nova_versao.situacao, PEI.Situacao.RASCUNHO)
        self.assertEqual(nova_versao.objetivos, pei.objetivos)
        self.assertEqual(nova_versao.adaptacoes, pei.adaptacoes)

    def test_nova_versao_so_pode_partir_de_pei_aprovado(self):
        pei = self.criar_pei()

        with self.assertRaises(ValidationError):
            PEIService.criar_nova_versao(pei, self.equipe)
