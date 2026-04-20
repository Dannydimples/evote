from django.urls import path
from . import views

app_name = "voting"

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("election/<slug:slug>/positions/", views.positions_list, name="positions_list"),
    path("election/<slug:slug>/position/<int:position_id>/vote/", views.vote_for_position, name="vote_for_position"),
    path("election/<slug:slug>/vote/", views.vote_page, name="vote"),
    path("election/<slug:slug>/map/", views.map_view, name="map"),
    path("election/<slug:slug>/results/<int:position_id>/", views.position_results_view, name="position_results"),
    path("election/<slug:slug>/results/", views.all_positions_results, name="results_all"),
    path("api/elections/<slug:slug>/positions-results/", views.positions_api, name="positions_api"),
    path("election/<slug:slug>/results/<int:position_id>/csv/", views.position_csv, name="position_csv"),
    path("api/elections/<slug:slug>/state-leaders/", views.state_leaders_api, name="state_leaders_api"),
    path("thank-you/<uuid:receipt>/", views.thank_you, name="thank_you"),
    path("election/<slug:slug>/stop/", views.stop_election, name="stop_election"),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('extend-election/<int:election_id>/', views.extend_election, name='extend_election'),
    path('reset-database/', views.reset_database, name='reset_database'),
    path('toggle-election/<int:election_id>/<str:status>/', views.toggle_election_status, name='toggle_election_status'),
]