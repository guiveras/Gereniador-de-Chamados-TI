from django.urls import path
from . import views
from django.contrib.auth import views as auth_views 
from .forms import EmailAuthenticationForm 

app_name = 'app_tickets'
urlpatterns = [
    # --- 1. Rotas de Autenticação (Login e Registro por E-mail) ---
    path('register/', views.RegisterView.as_view(), name='register'), 
    path('login/', auth_views.LoginView.as_view(
        template_name='app_tickets/login.html',
        authentication_form=EmailAuthenticationForm  
    ), name='login'), 
    path('logout/', auth_views.LogoutView.as_view(template_name='app_tickets/logout.html'), name='logout'), 

    # --- 2. Dashboard (Nova Home Page após login) ---
    path('', views.DashboardView.as_view(), name='dashboard'), # Rota raiz para o Dashboard
    path('dashboard/', views.DashboardView.as_view(), name='dashboard_alt'),
    
    # --- 3. Rotas de Listagem e Detalhe (Com Filtros) ---
    path('lista/', views.TicketListView.as_view(), name='ticket_list'), # Lista de Chamados Ativos
    path('historico/', views.TicketListView.as_view(), {'status': 'closed'}, name='ticket_closed'), # Lista de Chamados Concluídos
    path('novo/', views.TicketCreateView.as_view(), name='ticket_create'),
    path('<int:pk>/', views.TicketDetailView.as_view(), name='ticket_detail'),
    path('<int:pk>/editar/', views.TicketUpdateView.as_view(), name='ticket_update'),
    path('<int:pk>/excluir/', views.TicketDeleteView.as_view(), name='ticket_delete'),

    # --- 4. ROTAS PARA EDIÇÃO RÁPIDA DE STATUS (POST) ---
    path('<int:pk>/resolve/', views.QuickStatusUpdateView.as_view(), {'status_code': 'resolve'}, name='quick_resolve'),
    path('<int:pk>/close/', views.QuickStatusUpdateView.as_view(), {'status_code': 'close'}, name='quick_close'),
]