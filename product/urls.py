from django.urls import path, include
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('upload/', views.upload_file, name='upload_file'),
    path('random-choice/', views.random_choice, name='random_choice'),
    path('choose-day/', views.choose_day, name='choose_day'),
    path('summary/', views.summary, name='summary'),
    path('admin-summary/', views.admin_summary, name='admin_summary'),
]