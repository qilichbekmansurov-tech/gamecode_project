from django.urls import path
from . import views

urlpatterns = [
    path('',             views.hub,             name='games_hub'),
    path('js/',          views.js_playground,   name='game_js'),
    path('html/',        views.html_builder,    name='game_html'),
    path('calculator/',  views.calculator,      name='game_calculator'),
    path('python/',      views.python_quiz,     name='game_python'),
    path('blocks/',      views.code_blocks,     name='game_blocks'),
    path('puzzle/',      views.puzzle,           name='game_puzzle'),
    path('memory/',      views.memory,           name='game_memory'),
    path('loop/',        views.loop_simulator,   name='game_loop'),
    path('bugfinder/',   views.bugfinder,        name='game_bugfinder'),
    # API
    path('api/save-score/',           views.save_score,      name='game_save_score'),
    path('api/leaderboard/<str:game_id>/', views.leaderboard_api, name='game_leaderboard_api'),
]
