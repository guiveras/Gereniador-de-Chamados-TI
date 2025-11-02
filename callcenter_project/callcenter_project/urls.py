# callcenter_project/urls.py (CÓDIGO FINAL E CORRETO)

"""
URL configuration for callcenter_project project.
"""
from django.contrib import admin
from django.urls import path, include 
# A LINHA 'from . import views' FOI REMOVIDA DESSA POSIÇÃO!

urlpatterns = [
    path('admin/', admin.site.urls),
    path('chamados/', include('app_tickets.urls', namespace='app_tickets')), 
]