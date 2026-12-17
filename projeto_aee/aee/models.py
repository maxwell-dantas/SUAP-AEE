from datetime import date

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models


class Estudante(models.Model):
    class Necessidade(models.TextChoices):
        TEA = "TEA", "TEA (Transtorno do Espectro Autista)"
        TDAH = "TDAH", "TDAH (Transtorno do Déficit de Atenção e Hiperatividade)"
        DISLEXIA = "DISLEXIA", "Dislexia"
        DEFICIENCIA_VISUAL = "DEFICIENCIA_VISUAL", "Deficiência Visual"

    class Curso(models.TextChoices):
        ANALISE_DESENVOLVIMENTO_SISTEMAS = (
            "Análise e Desenvolvimento de Sistemas",
            "Análise e Desenvolvimento de Sistemas",
        )
        REDES_COMPUTADORES = "Redes de Computadores", "Redes de Computadores"
        ADMINISTRACAO = "Administração", "Administração"
        INFORMATICA_PARA_INTERNET = "Informática para Internet", "Informática para Internet"
        MANUTENCAO_E_SUPORTE = "Manutenção e Suporte", "Manutenção e Suporte"
        GESTAO_PUBLICA = "Gestão Pública", "Gestão Pública"
        COMERCIO_EXTERIOR = "Comércio Exterior", "Comércio Exterior"

    matricula = models.CharField(max_length=14, unique=True)
    nome = models.CharField(max_length=255)
    data_nascimento = models.DateField()
    curso = models.CharField(max_length=50, choices=Curso.choices)
    necessidade = models.JSONField(default=list)
    ativo = models.BooleanField(default=True)
    docentes = models.ManyToManyField(
        get_user_model(),
        related_name="estudantes",
        blank=True,
    )

    def clean(self):
        super().clean()
        if self.matricula and (len(self.matricula) != 14 or not self.matricula.isdigit()):
            raise ValidationError({"matricula": "A matrícula deve conter exatamente 14 dígitos."})
        if self.data_nascimento and self.data_nascimento > date.today():
            raise ValidationError({"data_nascimento": "A data de nascimento não pode ser futura."})
        if not isinstance(self.necessidade, list):
            raise ValidationError({"necessidade": "As necessidades devem ser informadas em uma lista."})
        if not self.necessidade:
            raise ValidationError({"necessidade": "Informe pelo menos uma necessidade."})
        valores_validos = {opcao.value for opcao in self.Necessidade}
        necessidades_invalidas = [
            necessidade
            for necessidade in self.necessidade
            if necessidade not in valores_validos
        ]
        if necessidades_invalidas:
            raise ValidationError(
                {
                    "necessidade": (
                        "Há necessidade(s) inválida(s): "
                        + ", ".join(str(necessidade) for necessidade in necessidades_invalidas)
                    )
                }
            )
        if len(self.necessidade) != len(set(self.necessidade)):
            raise ValidationError({"necessidade": "As necessidades não podem ser repetidas."})

    def __str__(self):
        return f"{self.nome} ({self.matricula})"


class PEI(models.Model):
    class Situacao(models.TextChoices):
        RASCUNHO = "RASCUNHO", "Rascunho"
        EM_ANALISE = "EM_ANALISE", "Em análise"
        APROVADO = "APROVADO", "Aprovado"
        DEVOLVIDO = "DEVOLVIDO", "Devolvido"

    estudante = models.ForeignKey(
        Estudante,
        on_delete=models.CASCADE,
        related_name="peis",
    )
    periodo = models.CharField(
        max_length=6,
        validators=[
            RegexValidator(
                regex=r"^\d{4}\.[12]$",
                message="Informe o período no formato AAAA.N, com N igual a 1 ou 2.",
            )
        ],
    )
    objetivos = models.TextField()
    adaptacoes = models.TextField()
    situacao = models.CharField(
        max_length=20,
        choices=Situacao.choices,
        default=Situacao.RASCUNHO,
    )
    versao = models.PositiveIntegerField(default=1)
    autor = models.ForeignKey(
        get_user_model(),
        on_delete=models.PROTECT,
        related_name="peis",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["estudante", "periodo", "versao"],
                name="unique_pei_estudante_periodo_versao",
            )
        ]

    def clean(self):
        super().clean()
        if not self.estudante_id or not self.periodo:
            return

        duplicate = PEI.objects.filter(
            estudante_id=self.estudante_id,
            periodo=self.periodo,
            versao=self.versao,
        )
        if self.pk:
            duplicate = duplicate.exclude(pk=self.pk)
        if duplicate.exists():
            raise ValidationError(
                {
                    "periodo": (
                        "Já existe um PEI desta versão para este estudante neste período."
                    )
                }
            )

        if self.pk:
            previous = PEI.objects.filter(pk=self.pk).values_list("situacao", flat=True).first()
            if previous == self.Situacao.APROVADO:
                raise ValidationError("Um PEI aprovado não pode ser editado.")

    def __str__(self):
        return f"{self.estudante} - {self.periodo} (v{self.versao})"


class HistoricoPEI(models.Model):
    pei = models.ForeignKey(
        PEI,
        on_delete=models.CASCADE,
        related_name="historicos",
    )
    situacao_anterior = models.CharField(
        max_length=20,
        choices=PEI.Situacao.choices,
    )
    situacao_nova = models.CharField(
        max_length=20,
        choices=PEI.Situacao.choices,
    )
    usuario = models.ForeignKey(
        get_user_model(),
        on_delete=models.PROTECT,
        related_name="historicos_pei",
    )
    data_hora = models.DateTimeField(auto_now_add=True)
    justificativa = models.TextField(blank=True)

    def clean(self):
        super().clean()
        if self.situacao_nova == PEI.Situacao.DEVOLVIDO and not self.justificativa.strip():
            raise ValidationError(
                {"justificativa": "A devolução exige uma justificativa."}
            )

    def __str__(self):
        return f"{self.pei} - {self.situacao_anterior} -> {self.situacao_nova}"


class Acompanhamento(models.Model):
    estudante = models.ForeignKey(
        Estudante,
        on_delete=models.CASCADE,
        related_name="acompanhamentos",
    )
    data = models.DateField()
    autor = models.ForeignKey(
        get_user_model(),
        on_delete=models.PROTECT,
        related_name="acompanhamentos",
    )
    orientacao_pedagogica = models.TextField()
    observacao_sigilosa = models.TextField(blank=True)

    def clean(self):
        super().clean()
        if self.data and self.data > date.today():
            raise ValidationError({"data": "A data do acompanhamento não pode ser futura."})

    def __str__(self):
        return f"{self.estudante} - {self.data}"
