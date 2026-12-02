from django.urls import path
from . import views

urlpatterns = [
    path('', views.overview, name='overview'),
    path('participants/', views.participants, name='participants'),
    path('performance/', views.performance, name='performance'),
    path('trainings/', views.trainings, name='trainings'),
    path('finance/', views.finance, name='finance'),
    path('market/', views.market, name='market'),
    path('phm/', views.phm, name='phm'),
    path('impact/', views.impact, name='impact'),
    path('income/', views.income, name='income'),
    path('jobs/', views.jobs, name='jobs'),
    path('services/', views.services, name='services'),
    path('employers/', views.employers, name='employers'),
    path('vocational/', views.vocational, name='vocational'),
    path('reports/', views.reports_view, name='reports'),
    path('users/', views.user_management, name='users'),
    path('profile/', views.profile_view, name='profile'),
]