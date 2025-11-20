from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse

# --- NOVO: MÓDULO DE CATEGORIAS/SETORES ---
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Nome da Categoria")

    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"

    def __str__(self):
        return self.name

# --- MODELO PRINCIPAL: TICKET (CHAMADO) ---
class Ticket(models.Model):
    PRIORITY_LOW = 'low'
    PRIORITY_MEDIUM = 'medium'
    PRIORITY_HIGH = 'high'
    PRIORITY_CHOICES = [
        (PRIORITY_LOW, 'Baixa'),
        (PRIORITY_MEDIUM, 'Média'),
        (PRIORITY_HIGH, 'Alta'),
    ]

    STATUS_OPEN = 'open'
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_RESOLVED = 'resolved'
    STATUS_CLOSED = 'closed'
    STATUS_CHOICES = [
        (STATUS_OPEN, 'Aberto'),
        (STATUS_IN_PROGRESS, 'Em andamento'),
        (STATUS_RESOLVED, 'Resolvido'),
        (STATUS_CLOSED, 'Fechado'),
    ]

    title = models.CharField(max_length=200, verbose_name="Título")
    description = models.TextField(verbose_name="Descrição")
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default=PRIORITY_MEDIUM, verbose_name="Prioridade")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_OPEN, verbose_name="Status")
    
    # NOVO CAMPO: Categoria
    category = models.ForeignKey(Category, related_name='tickets', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Setor/Categoria")
    
    created_by = models.ForeignKey(User, related_name='created_tickets', on_delete=models.CASCADE, verbose_name="Criado por")
    assigned_to = models.ForeignKey(User, related_name='assigned_tickets', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Responsável")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")

    class Meta:
        verbose_name = "Chamado"
        verbose_name_plural = "Chamados" 

    def __str__(self):
        return f"[{self.get_priority_display()}] {self.title}"

    def save(self, *args, **kwargs):
        old_ticket = None
        if self.pk:
            try:
                old_ticket = Ticket.objects.get(pk=self.pk)
            except Ticket.DoesNotExist:
                pass 

        super().save(*args, **kwargs)

        changed_by_user = kwargs.get('changed_by')

        # Lógica de Histórico de Status
        if old_ticket and old_ticket.status != self.status:
            StatusHistory.objects.create(
                ticket=self,
                old_status=old_ticket.status,
                new_status=self.status,
                changed_by=changed_by_user
            )
        
        # Lógica de Histórico de Responsável
        if old_ticket and old_ticket.assigned_to != self.assigned_to:
            AssignmentHistory.objects.create(
                ticket=self,
                old_assigned=old_ticket.assigned_to,
                new_assigned=self.assigned_to,
                changed_by=changed_by_user
            )
    
    def get_absolute_url(self):
        return reverse('app_tickets:ticket_detail', kwargs={'pk': self.pk})

# --- NOVO: MÓDULO DE ANEXOS ---
class Attachment(models.Model):
    ticket = models.ForeignKey(Ticket, related_name='attachments', on_delete=models.CASCADE)
    file = models.FileField(upload_to='attachments/', verbose_name="Arquivo")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name="Enviado por")

    class Meta:
        verbose_name = "Anexo"
        verbose_name_plural = "Anexos"

    def __str__(self):
        return f"Anexo para {self.ticket.title}"

# --- MODELOS DE HISTÓRICO (Com tradução) ---
class Comment(models.Model):
    ticket = models.ForeignKey(Ticket, related_name='comments', on_delete=models.CASCADE, verbose_name="Chamado")
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Autor")
    content = models.TextField(verbose_name="Conteúdo")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")

    class Meta:
        verbose_name = "Comentário"
        verbose_name_plural = "Comentários"

class StatusHistory(models.Model):
    ticket = models.ForeignKey(Ticket, related_name='history', on_delete=models.CASCADE, verbose_name="Chamado")
    old_status = models.CharField(max_length=20, choices=Ticket.STATUS_CHOICES, verbose_name="Status Anterior")
    new_status = models.CharField(max_length=20, choices=Ticket.STATUS_CHOICES, verbose_name="Novo Status")
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Alterado por")
    changed_at = models.DateTimeField(auto_now_add=True, verbose_name="Data da Mudança")

    class Meta:
        verbose_name = "Histórico de Status"
        verbose_name_plural = "Históricos de Status"

class AssignmentHistory(models.Model):
    ticket = models.ForeignKey(Ticket, related_name='assignment_history', on_delete=models.CASCADE, verbose_name="Chamado")
    old_assigned = models.ForeignKey(User, related_name='old_assignments', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Responsável Anterior")
    new_assigned = models.ForeignKey(User, related_name='new_assignments', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Novo Responsável")
    changed_by = models.ForeignKey(User, related_name='assignment_changes', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Alterado por")
    changed_at = models.DateTimeField(auto_now_add=True, verbose_name="Data da Mudança")

    class Meta:
        verbose_name = "Histórico de Responsável"
        verbose_name_plural = "Históricos de Responsáveis"