from django.contrib import admin

from .models import Acompanhamento, Estudante, HistoricoPEI, PEI


@admin.register(Estudante)
class EstudanteAdmin(admin.ModelAdmin):
    list_display = ("matricula", "nome", "curso", "ativo")
    list_filter = ("ativo", "necessidade")
    search_fields = ("matricula", "nome")


admin.site.register(PEI)
admin.site.register(HistoricoPEI)
admin.site.register(Acompanhamento)
