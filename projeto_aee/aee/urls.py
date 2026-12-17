from django.urls import path

from .views.estudante_views import (
    EstudanteCreateView,
    EstudanteInactivateView,
    EstudanteListView,
    EstudanteUpdateView,
)

app_name = "aee"

urlpatterns = [
    path("estudantes/", EstudanteListView.as_view(), name="estudante_list"),
    path("estudantes/novo/", EstudanteCreateView.as_view(), name="estudante_create"),
    path(
        "estudantes/<int:pk>/editar/",
        EstudanteUpdateView.as_view(),
        name="estudante_update",
    ),
    path(
        "estudantes/<int:pk>/inativar/",
        EstudanteInactivateView.as_view(),
        name="estudante_inactivate",
    ),
]
