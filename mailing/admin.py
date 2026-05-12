from django.contrib import admin
from .models import Client, Message, Mailing, MailingAttempt, CustomUser


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['email', 'full_name', 'comment']
    search_fields = ['email', 'full_name']
    list_filter = ['email']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['subject', 'body']
    search_fields = ['subject']


class MailingAttemptInline(admin.TabularInline):
    model = MailingAttempt
    extra = 0


@admin.register(Mailing)
class MailingAdmin(admin.ModelAdmin):
    list_display = ['id', 'status', 'start_time', 'end_time', 'message']
    list_filter = ['status', 'start_time', 'end_time']
    inlines = [MailingAttemptInline]
    readonly_fields = ['status']


@admin.register(MailingAttempt)
class MailingAttemptAdmin(admin.ModelAdmin):
    list_display = ['attempt_time', 'status', 'client', 'mailing']
    list_filter = ['status', 'attempt_time']
    readonly_fields = ['attempt_time']


@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'role', 'is_active', 'is_blocked']
    list_filter = ['role', 'is_active', 'is_blocked']
    search_fields = ['username', 'email']