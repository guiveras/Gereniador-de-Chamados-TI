# app_tickets/forms.py (CÓDIGO COMPLETO!)

from django import forms
from .models import Ticket, Comment
from django.contrib.auth.forms import UserCreationForm # <<< ESSENCIAL PARA O REGISTERFORM

# --- Formulários de Chamados ---
class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['title', 'description', 'priority', 'status', 'assigned_to']

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']

# --- Formulário de Registro (O que estava faltando) ---
class RegisterForm(UserCreationForm):
    # Hereda campos de usuário e validação básica do Django
    pass