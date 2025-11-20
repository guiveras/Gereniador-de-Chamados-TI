from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, FormView, TemplateView
from django.urls import reverse_lazy, reverse
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Count, Q 
from django.http import HttpResponseRedirect, HttpResponse
from django.views import View 
from .models import Ticket, Comment, Attachment, Category
from .forms import TicketForm, CommentForm, RegisterForm, EmailAuthenticationForm, AttachmentForm
from django.contrib.auth import views as auth_views
from django.conf import settings 

# --- NOVO: DASHBOARD (Página Inicial após o Login) ---
class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'app_tickets/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Dados para o Dashboard
        all_tickets = Ticket.objects.filter(Q(assigned_to=user) | Q(created_by=user))
        
        context['total_tickets'] = all_tickets.count()
        context['open_tickets'] = all_tickets.filter(status=Ticket.STATUS_OPEN).count()
        context['in_progress_tickets'] = all_tickets.filter(status=Ticket.STATUS_IN_PROGRESS).count()
        context['resolved_tickets'] = all_tickets.filter(status=Ticket.STATUS_RESOLVED).count()
        
        # Tickets Recentes
        context['recent_tickets'] = all_tickets.exclude(status=Ticket.STATUS_CLOSED).order_by('-created_at')[:5]
        
        return context


# --- 1. LISTA DE CHAMADOS (Com Filtros e Pesquisa) ---
class TicketListView(LoginRequiredMixin, ListView):
    model = Ticket
    template_name = 'app_tickets/ticket_list.html' 
    context_object_name = 'tickets'
    paginate_by = 10
    
    ordering = ['-priority', '-created_at'] 

    def get_queryset(self):
        queryset = Ticket.objects.filter(Q(assigned_to=self.request.user) | Q(created_by=self.request.user))
        
        # --- 1. Filtro de Pesquisa (Barra de Pesquisa) ---
        search_query = self.request.GET.get('q')
        if search_query:
            queryset = queryset.filter(Q(title__icontains=search_query) | Q(description__icontains=search_query))
        
        # --- 2. Filtro de Status (Remove Concluídos/Fechados) ---
        status_filter = self.request.GET.get('status', 'active') # Default: 'active'
        if status_filter == 'active':
            # Remove Fechados/Concluídos
            queryset = queryset.exclude(status=Ticket.STATUS_CLOSED)
        elif status_filter == 'closed':
            # Mostra apenas Fechados (Histórico de Concluídos)
            queryset = queryset.filter(status=Ticket.STATUS_CLOSED)

        # --- 3. Filtro de Prioridade/Data (Ordenação) ---
        sort_by = self.request.GET.get('sort', '-priority')
        queryset = queryset.order_by(sort_by)

        return queryset

# --- 2. DETALHE DO CHAMADO (Módulo de Anexos) ---
class TicketDetailView(LoginRequiredMixin, DetailView, FormView):
    model = Ticket
    template_name = 'app_tickets/ticket_detail.html' 
    context_object_name = 'ticket'
    form_class = CommentForm 

    def get_success_url(self):
        return self.request.path

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['attachment_form'] = AttachmentForm()
        context['MEDIA_URL'] = settings.MEDIA_URL 
        return context

    def post(self, request, *args, **kwargs):
        # Trata o formulário de comentário (se o campo 'content' estiver presente)
        if 'content' in request.POST and request.POST['content']:
            self.form_class = CommentForm
            return super().post(request, *args, **kwargs)

        # Trata o formulário de anexo (se o campo 'file' estiver presente)
        elif 'file' in request.FILES:
            self.form_class = AttachmentForm
            return self.upload_attachment(request)
        
        # Caso o POST seja inválido ou vazio, apenas renderiza a página.
        return self.render_to_response(self.get_context_data())

    def form_valid(self, form):
        # Lógica de salvar comentário (se for comentário)
        ticket = self.get_object()
        comment = form.save(commit=False)
        comment.ticket = ticket
        comment.author = self.request.user
        comment.save()
        return super().form_valid(form)

    def upload_attachment(self, request):
        # Lógica de salvar anexo (se for anexo)
        self.object = self.get_object()
        form = AttachmentForm(request.POST, request.FILES)
        
        if form.is_valid():
            attachment = form.save(commit=False)
            attachment.ticket = self.object
            attachment.uploaded_by = request.user
            attachment.save()
            return HttpResponseRedirect(self.get_success_url())
        else:
            # Garante que os erros do formulário de anexo sejam exibidos
            return self.render_to_response(self.get_context_data(attachment_form=form))


# --- 3. CRIAR CHAMADO ---
class TicketCreateView(LoginRequiredMixin, CreateView):
    model = Ticket
    form_class = TicketForm
    template_name = 'app_tickets/ticket_form.html' 
    success_url = reverse_lazy('app_tickets:dashboard') 

    def form_valid(self, form):
        obj = form.save(commit=False)
        obj.created_by = self.request.user 
        obj.save()
        return super().form_valid(form)

# --- 4. ATUALIZAR CHAMADO ---
class TicketUpdateView(LoginRequiredMixin, UpdateView):
    model = Ticket
    form_class = TicketForm
    template_name = 'app_tickets/ticket_form.html' 
    success_url = reverse_lazy('app_tickets:ticket_list')

    def form_valid(self, form):
        obj = form.save(commit=False)
        obj.save(changed_by=self.request.user) 
        return super().form_valid(form)

# --- 5. EXCLUIR CHAMADO ---
class TicketDeleteView(LoginRequiredMixin, DeleteView):
    model = Ticket
    template_name = 'app_tickets/ticket_confirm_delete.html' 
    success_url = reverse_lazy('app_tickets:ticket_list')


# --- NOVO: VIEWS PARA EDIÇÃO RÁPIDA DE STATUS ---
class QuickStatusUpdateView(LoginRequiredMixin, View):
    def post(self, request, pk, status_code):
        ticket = get_object_or_404(Ticket, pk=pk)
        
        if status_code == 'resolve':
            new_status = Ticket.STATUS_RESOLVED
        elif status_code == 'close':
            new_status = Ticket.STATUS_CLOSED
        else:
            new_status = Ticket.STATUS_OPEN 
            
        ticket.status = new_status
        
        # Lógica de save que dispara o Histórico:
        ticket.save(changed_by=request.user)
        
        # Redireciona de volta para a lista ou detalhe
        return HttpResponseRedirect(request.META.get('HTTP_REFERER', reverse('app_tickets:ticket_list')))


# --- 6. CADASTRO DE USUÁRIO (LÓGICA CORRIGIDA para username + email) ---
class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = 'app_tickets/register.html' 
    success_url = reverse_lazy('app_tickets:login')
    
    def form_valid(self, form):
        user = form.save()
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        kwargs['title'] = 'Registro de Usuário'
        return super().get_context_data(**kwargs)