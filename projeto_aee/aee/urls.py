from django.contrib.auth.views import LogoutView
from django.urls import path

from .views.estudante_views import (
    EstudanteCreateView,
    EstudanteInactivateView,
    EstudanteListView,
    EstudanteUpdateView,
)
from .views.pei_views import (
    PEICreateView,
    PEIDetailView,
    PEIListView,
    PEINewVersionView,
    PEITransitionView,
    PEIUpdateView,
)
from .views.acompanhamento_views import (
    AcompanhamentoCreateView,
    AcompanhamentoListView,
    MeusEstudantesView,
)
from .views.painel_views import PainelView
from .views.auth_views import AEELoginView

app_name = "aee"

urlpatterns = [
    path("", AEELoginView.as_view(), name="login"),
    path(
        "logout/",
        LogoutView.as_view(next_page="aee:login"),
        name="logout",
    ),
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
    path("peis/", PEIListView.as_view(), name="pei_list"),
    path("peis/novo/", PEICreateView.as_view(), name="pei_create"),
    path("peis/<int:pk>/", PEIDetailView.as_view(), name="pei_detail"),
    path("peis/<int:pk>/editar/", PEIUpdateView.as_view(), name="pei_update"),
    path(
        "peis/<int:pk>/transicionar/",
        PEITransitionView.as_view(),
        name="pei_transition",
    ),
    path(
        "peis/<int:pk>/nova-versao/",
        PEINewVersionView.as_view(),
        name="pei_new_version",
    ),
    path(
        "meus-estudantes/",
        MeusEstudantesView.as_view(),
        name="meus_estudantes",
    ),
    path(
        "estudantes/<int:estudante_pk>/acompanhamentos/",
        AcompanhamentoListView.as_view(),
        name="acompanhamento_list",
    ),
    path(
        "estudantes/<int:estudante_pk>/acompanhamentos/novo/",
        AcompanhamentoCreateView.as_view(),
        name="acompanhamento_create",
    ),
    path("painel/", PainelView.as_view(), name="painel"),
]
