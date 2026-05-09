from django.contrib import admin
from .models import Client, MailingMessage, Mailing, MailingAttempt, User

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'owner', 'created_at']
    list_filter = ['owner', 'created_at']

@admin.register(MailingMessage)
class MailingMessageAdmin(admin.ModelAdmin):
    list_display = ['subject', 'owner', 'is_active', 'created_at']
    list_filter = ['owner', 'is_active']

@admin.register(Mailing)
class MailingAdmin(admin.ModelAdmin):
    list_display = ['id', 'message', 'status', 'start_time', 'end_time', 'owner']
    list_filter = ['status', 'owner', 'start_time']
    filter_horizontal = ['recipients']

@admin.register(MailingAttempt)
class MailingAttemptAdmin(admin.ModelAdmin):
    list_display = ['mailing', 'status', 'attempt_time']
    list_filter = ['status', 'attempt_time']

admin.site.register(User)