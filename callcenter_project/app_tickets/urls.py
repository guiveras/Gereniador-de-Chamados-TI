# app_tickets/urls.py (CÓDIGO FINAL E CORRETO)

from django.urls import path
from . import views
from django.contrib.auth import views as auth_views 

app_name = 'app_tickets'
urlpatterns = [
    # Rotas do Sistema de Chamados (Funcionalidade principal)
    path('', views.TicketListView.as_view(), name='ticket_list'),
    path('novo/', views.TicketCreateView.as_view(), name='ticket_create'),
    path('<int:pk>/', views.TicketDetailView.as_view(), name='ticket_detail'),
    path('<int:pk>/editar/', views.TicketUpdateView.as_view(), name='ticket_update'),
    path('<int:pk>/excluir/', views.TicketDeleteView.as_view(), name='ticket_delete'),

    # Rotas de Autenticação
    path('register/', views.RegisterView.as_view(), name='register'), 
    
    # Login (Aponta para a subpasta aninhada, que é o seu padrão)
    path('login/', auth_views.LoginView.as_view(template_name='app_tickets/login.html'), name='login'), 
    
    # CORREÇÃO FINAL PARA O LOGOUT: Aponta para o template dentro da subpasta aninhada
    path('logout/', auth_views.LogoutView.as_view(template_name='app_tickets/logout.html'), name='logout'), 
]