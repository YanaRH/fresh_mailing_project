from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout
from django.contrib import messages
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.utils import timezone
from django.core.exceptions import PermissionDenied
from crispy_forms.helper import FormHelper
from .models import Client, MailingMessage, Mailing, MailingAttempt
from .forms import ClientForm, MessageForm, MailingForm
from .tasks import send_mailing_task


# Главная страница с кешем
@method_decorator(cache_page(60 * 5), name='dispatch')
@login_required
def index(request):
    stats = {
        'total_mailings': Mailing.objects.count(),
        'active_mailings': Mailing.objects.filter(
            start_time__lte=timezone.now(),
            end_time__gte=timezone.now()
        ).count(),
        'total_clients': Client.objects.count(),
        'total_attempts': MailingAttempt.objects.count(),
    }
    return render(request, 'index.html', {'stats': stats})


# CRUD Клиенты
class ClientListView(ListView):
    model = Client
    template_name = 'clients.html'
    context_object_name = 'clients'

    def get_queryset(self):
        if self.request.user.is_manager:
            return Client.objects.all()
        return Client.objects.filter(owner=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Клиенты'
        return context


class ClientCreateView(CreateView):
    model = Client
    form_class = ClientForm
    template_name = 'client_form.html'
    success_url = reverse_lazy('client_list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class ClientDetailView(DetailView):
    model = Client
    template_name = 'client_detail.html'


class ClientUpdateView(UpdateView):
    model = Client
    form_class = ClientForm
    template_name = 'client_form.html'
    success_url = reverse_lazy('client_list')

    def get_object(self):
        obj = super().get_object()
        if obj.owner != self.request.user and not self.request.user.is_manager:
            raise PermissionDenied("Нет прав на редактирование!")
        return obj


class ClientDeleteView(DeleteView):
    model = Client
    template_name = 'client_confirm_delete.html'
    success_url = reverse_lazy('client_list')

    def get_object(self):
        obj = super().get_object()
        if obj.owner != self.request.user and not self.request.user.is_manager:
            raise PermissionDenied("Нет прав на удаление!")
        return obj


# CRUD Сообщения
class MessageListView(ListView):
    model = MailingMessage
    template_name = 'messages.html'
    context_object_name = 'messages'

    def get_queryset(self):
        if self.request.user.is_manager:
            return MailingMessage.objects.all()
        return MailingMessage.objects.filter(owner=self.request.user)


class MessageCreateView(CreateView):
    model = MailingMessage
    form_class = MessageForm
    template_name = 'message_form.html'
    success_url = reverse_lazy('message_list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class MessageUpdateView(UpdateView):
    model = MailingMessage
    form_class = MessageForm
    template_name = 'message_form.html'
    success_url = reverse_lazy('message_list')

    def get_object(self):
        obj = super().get_object()
        if obj.owner != self.request.user and not self.request.user.is_manager:
            raise PermissionDenied()
        return obj


class MessageDeleteView(DeleteView):
    model = MailingMessage
    template_name = 'message_confirm_delete.html'
    success_url = reverse_lazy('message_list')

    def get_object(self):
        obj = super().get_object()
        if obj.owner != self.request.user and not self.request.user.is_manager:
            raise PermissionDenied()
        return obj


# CRUD Рассылки
class MailingListView(ListView):
    model = Mailing
    template_name = 'mailings.html'
    context_object_name = 'mailings'

    def get_queryset(self):
        if self.request.user.is_manager:
            return Mailing.objects.all()
        return Mailing.objects.filter(owner=self.request.user)


class MailingDetailView(DetailView):
    model = Mailing
    template_name = 'mailing_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['attempts'] = self.object.attempts.all()
        return context


class MailingCreateView(CreateView):
    model = Mailing
    form_class = MailingForm
    template_name = 'mailing_form.html'
    success_url = reverse_lazy('mailing_list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class MailingUpdateView(UpdateView):
    model = Mailing
    form_class = MailingForm
    template_name = 'mailing_form.html'
    success_url = reverse_lazy('mailing_list')

    def get_object(self):
        obj = super().get_object()
        if obj.owner != self.request.user and not self.request.user.is_manager:
            raise PermissionDenied()
        return obj


class MailingDeleteView(DeleteView):
    model = Mailing
    template_name = 'mailing_confirm_delete.html'
    success_url = reverse_lazy('mailing_list')

    def get_object(self):
        obj = super().get_object()
        if obj.owner != self.request.user and not self.request.user.is_manager:
            raise PermissionDenied()
        return obj


@login_required
def mailing_send(request, pk):
    mailing = get_object_or_404(Mailing, pk=pk, owner=request.user)

    if request.method == 'POST':
        try:
            send_mailing_task.delay(mailing.id)
            messages.success(request, '✅ Рассылка запущена в фоновом режиме!')
        except Exception as e:
            messages.error(request, f'❌ Ошибка запуска: {str(e)}')
        return redirect('mailing_detail', pk=pk)

    return render(request, 'mailing_send.html', {'mailing': mailing})


# Аутентификация
def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('index')
        messages.error(request, 'Неверные данные!')
    return render(request, 'login.html')


def user_logout(request):
    logout(request)
    return redirect('index')