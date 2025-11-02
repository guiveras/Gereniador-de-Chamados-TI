# app_tickets/admin.py

from django.contrib import admin
from .models import Ticket, StatusHistory, AssignmentHistory, Comment

# 1. Registro Simples dos Modelos
# Isso faz com que eles apareçam na lista principal do Admin.
admin.site.register(Ticket)
admin.site.register(Comment)
admin.site.register(StatusHistory)
admin.site.register(AssignmentHistory)


# 2. (OPCIONAL, mas recomendado para organizar a visualização)
# Você pode registrar com classes customizadas para melhor visualização:

# class TicketAdmin(admin.ModelAdmin):
#     list_display = ('title', 'status', 'priority', 'assigned_to', 'created_at')
#     list_filter = ('status', 'priority', 'assigned_to')
#     search_fields = ('title', 'description')
# admin.site.register(Ticket, TicketAdmin)

# class StatusHistoryAdmin(admin.ModelAdmin):
#     list_display = ('ticket', 'old_status', 'new_status', 'changed_by', 'changed_at')
#     list_filter = ('ticket',)
# admin.site.register(StatusHistory, StatusHistoryAdmin)