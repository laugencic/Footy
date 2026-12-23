
from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="core_home"),
    path("rankings/", views.rankings, name="rankings"),
    path("about/", views.about, name="about"),
    path("faq/", views.faq, name="faq"),
    path("games/", views.games, name="games"),
    path("games/<slug:mode>/", views.game_mode, name="game_mode"),
]
