from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # ✅ ИСПРАВЛЕННАЯ главная страница
    path('mailings/', views.mailing_list, name='mailing_list'),
    path('mailings/create/', views.mailing_create, name='mailing_create'),
    path('mailings/<int:pk>/', views.mailing_detail, name='mailing_detail'),
    path('clients/', views.client_list, name='client_list'),
    path('clients/create/', views.client_create, name='client_create'),
]