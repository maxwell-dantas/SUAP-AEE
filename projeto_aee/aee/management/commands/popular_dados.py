from datetime import date

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand
from django.db import transaction

from aee.models import Estudante


class Command(BaseCommand):
    help = "Cria ou atualiza os dados de demonstração do módulo AEE."

    usuarios = (
        ("aee1", "equipe_aee"),
        ("coord1", "coordenacao_aee"),
        ("prof1", "docente"),
        ("prof2", "docente"),
    )
    estudantes = (
        {
            "matricula": "20260000000001",
            "nome": "Maria Clara Souza",
            "data_nascimento": date(2010, 4, 12),
            "curso": "Análise e Desenvolvimento de Sistemas",
            "necessidade": ["TEA"],
            "ativo": True,
        },
        {
            "matricula": "20260000000002",
            "nome": "João Pedro Santos",
            "data_nascimento": date(2009, 8, 23),
            "curso": "Redes de Computadores",
            "necessidade": ["TDAH"],
            "ativo": True,
        },
        {
            "matricula": "20260000000003",
            "nome": "Ana Beatriz Lima",
            "data_nascimento": date(2011, 2, 5),
            "curso": "Administração",
            "necessidade": ["DISLEXIA"],
            "ativo": True,
        },
        {
            "matricula": "20260000000004",
            "nome": "Lucas Miguel Costa",
            "data_nascimento": date(2010, 11, 17),
            "curso": "Informática para Internet",
            "necessidade": ["DEFICIENCIA_VISUAL"],
            "ativo": True,
        },
        {
            "matricula": "20260000000005",
            "nome": "Sofia Almeida Rocha",
            "data_nascimento": date(2008, 6, 30),
            "curso": "Gestão Pública",
            "necessidade": ["TEA", "TDAH"],
            "ativo": False,
        },
    )

    @transaction.atomic
    def handle(self, *args, **options):
        user_model = get_user_model()
        grupos = {
            nome: Group.objects.get_or_create(name=nome)[0]
            for _, nome in self.usuarios
        }
        usuarios = {}

        for username, nome_grupo in self.usuarios:
            usuario, _ = user_model.objects.get_or_create(username=username)
            usuario.set_password("prova123")
            usuario.save(update_fields=["password"])
            usuario.groups.set([grupos[nome_grupo]])
            usuarios[username] = usuario

        estudantes = []
        for dados in self.estudantes:
            estudante = Estudante.objects.filter(
                matricula=dados["matricula"]
            ).first()
            if estudante is None:
                estudante = Estudante(matricula=dados["matricula"])
            for campo, valor in dados.items():
                setattr(estudante, campo, valor)
            estudante.full_clean()
            estudante.save()
            estudante.docentes.clear()
            estudantes.append(estudante)

        usuarios["prof1"].estudantes.clear()
        usuarios["prof2"].estudantes.clear()
        estudantes[0].docentes.add(usuarios["prof1"])

        self.stdout.write(
            self.style.SUCCESS(
                "Dados de demonstração criados/atualizados: 4 usuários e 5 estudantes."
            )
        )
