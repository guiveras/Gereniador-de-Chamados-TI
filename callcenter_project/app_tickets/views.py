# app_tickets/views.py (CÓDIGO COMPLETO FINAL)

from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, FormView
from django.urls import reverse_lazy
from .models import Ticket, Comment
from .forms import TicketForm, CommentForm, RegisterForm 
from django.contrib.auth import views as auth_views
from django.shortcuts import render, redirect


# --- 1. LISTA DE CHAMADOS ---
class TicketListView(LoginRequiredMixin, ListView):
    model = Ticket
    template_name = 'app_tickets/ticket_list.html' 
    context_object_name = 'tickets'
    paginate_by = 10
    ordering = ['-created_at'] 

    def get_queryset(self):
        return Ticket.objects.filter(assigned_to=self.request.user) | Ticket.objects.filter(created_by=self.request.user)

# --- 2. DETALHE DO CHAMADO ---
class TicketDetailView(LoginRequiredMixin, DetailView, FormView):
    model = Ticket
    template_name = 'app_tickets/ticket_detail.html' 
    context_object_name = 'ticket'
    form_class = CommentForm

    def get_context_data(self, **kwargs):
        kwargs['ticket'] = self.get_object()
        return super().get_context_data(**kwargs)

    def get_success_url(self):
        return self.request.path

    def form_valid(self, form):
        ticket = self.get_object()
        comment = form.save(commit=False)
        comment.ticket = ticket
        comment.author = self.request.user
        comment.save()
        return super().form_valid(form)

# --- 3. CRIAR CHAMADO (CORREÇÃO DE LÓGICA: ADICIONA created_by) ---
class TicketCreateView(LoginRequiredMixin, CreateView):
    model = Ticket
    form_class = TicketForm
    template_name = 'app_tickets/ticket_form.html' 
    success_url = reverse_lazy('app_tickets:ticket_list')

    def form_valid(self, form):
        obj = form.save(commit=False)
        # ESSENCIAL: Preenche o campo created_by (quem está logado) antes de salvar.
        obj.created_by = self.request.user 
        obj.save()
        return super().form_valid(form)

# --- 4. ATUALIZAR CHAMADO (CORREÇÃO DE LÓGICA: ADICIONA changed_by) ---
class TicketUpdateView(LoginRequiredMixin, UpdateView):
    model = Ticket
    form_class = TicketForm
    template_name = 'app_tickets/ticket_form.html' 
    success_url = reverse_lazy('app_tickets:ticket_list')

    def form_valid(self, form):
        obj = form.save(commit=False)
        # CHAVE: Passa o usuário logado para o método save() do modelo, ativando o histórico.
        obj.save(changed_by=self.request.user) 
        return super().form_valid(form)

# --- 5. EXCLUIR CHAMADO ---
class TicketDeleteView(LoginRequiredMixin, DeleteView):
    model = Ticket
    template_name = 'app_tickets/ticket_confirm_delete.html' 
    success_url = reverse_lazy('app_tickets:ticket_list')

# --- 6. CADASTRO DE USUÁRIO ---
class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = 'app_tickets/register.html' 
    success_url = reverse_lazy('app_tickets:login')
    
    def get_context_data(self, **kwargs):
        kwargs['title'] = 'Registro de Usuário'
        return super().get_context_data(**kwargs)