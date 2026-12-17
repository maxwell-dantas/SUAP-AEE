from django.db.models import Q

from ..models import Estudante


class EstudanteService:
    @staticmethod
    def listar_estudantes(busca="", necessidades=None):
        estudantes = Estudante.objects.filter(ativo=True)

        if busca:
            estudantes = estudantes.filter(
                Q(nome__icontains=busca) | Q(matricula__icontains=busca)
            )
        estudantes = estudantes.order_by("nome")
        if necessidades:
            necessidades = set(necessidades)
            estudantes = [
                estudante
                for estudante in estudantes
                if necessidades.intersection(estudante.necessidade)
            ]
        return estudantes
