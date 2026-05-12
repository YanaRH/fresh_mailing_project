from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse  # ✅ Импорт HttpResponse
from django.contrib import messages
from .models import Mailing, Client, Message


def home(request):
    """✅ ИСПРАВЛЕННАЯ главная страница - возвращает HttpResponse"""
    mailings_count = Mailing.objects.count()
    clients_count = Client.objects.count()

    context = {
        'title': 'Главная страница',
        'mailings_count': mailings_count,
        'clients_count': clients_count,
    }
    return render(request, 'mailing/home.html', context)


def mailing_list(request):
    mailings = Mailing.objects.all()
    return render(request, 'mailing/mailing_list.html', {'mailings': mailings})


def mailing_create(request):
    if request.method == 'POST':
        # логика создания рассылки
        messages.success(request, 'Рассылка создана!')
        return redirect('mailing_list')
    return render(request, 'mailing/mailing_create.html')


def mailing_detail(request, pk):
    mailing = get_object_or_404(Mailing, pk=pk)
    return render(request, 'mailing/mailing_detail.html', {'mailing': mailing})


def client_list(request):
    clients = Client.objects.all()
    return render(request, 'mailing/client_list.html', {'clients': clients})


def client_create(request):
    if request.method == 'POST':
        # логика создания клиента
        messages.success(request, 'Клиент добавлен!')
        return redirect('client_list')
    return render(request, 'mailing/client_create.html')