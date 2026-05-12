from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import EmailValidator


class Client(models.Model):
    """Получатель рассылки"""
    email = models.EmailField(
        verbose_name='Email',
        unique=True,
        validators=[EmailValidator()]
    )
    full_name = models.CharField(
        verbose_name='ФИО',
        max_length=200
    )
    comment = models.TextField(
        verbose_name='Комментарий',
        blank=True,
        null=True
    )

    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'

    def __str__(self):
        return f"{self.full_name} ({self.email})"


class Message(models.Model):
    """Сообщение для рассылки"""
    subject = models.CharField(
        verbose_name='Тема письма',
        max_length=255
    )
    body = models.TextField(
        verbose_name='Тело письма'
    )

    class Meta:
        verbose_name = 'Сообщение'
        verbose_name_plural = 'Сообщения'

    def __str__(self):
        return self.subject


class Mailing(models.Model):
    """Рассылка"""
    STATUS_CHOICES = [
        ('created', 'Создана'),
        ('started', 'Запущена'),
        ('completed', 'Завершена'),
    ]

    start_time = models.DateTimeField(
        verbose_name='Время начала'
    )
    end_time = models.DateTimeField(
        verbose_name='Время окончания'
    )
    status = models.CharField(
        verbose_name='Статус',
        max_length=20,
        choices=STATUS_CHOICES,
        default='created'
    )
    message = models.ForeignKey(
        Message,
        verbose_name='Сообщение',
        on_delete=models.CASCADE
    )
    recipients = models.ManyToManyField(
        Client,
        verbose_name='Получатели',
        blank=True
    )

    class Meta:
        verbose_name = 'Рассылка'
        verbose_name_plural = 'Рассылки'

    def __str__(self):
        return f"Рассылка {self.id} - {self.status}"

    def save(self, *args, **kwargs):
        from django.utils import timezone
        now = timezone.now()

        if now < self.start_time:
            self.status = 'created'
        elif self.start_time <= now <= self.end_time:
            self.status = 'started'
        else:
            self.status = 'completed'

        super().save(*args, **kwargs)


class MailingAttempt(models.Model):
    """Попытка рассылки"""
    STATUS_CHOICES = [
        ('success', 'Успешно'),
        ('failure', 'Не успешно'),
    ]

    attempt_time = models.DateTimeField(
        verbose_name='Время попытки',
        auto_now_add=True
    )
    status = models.CharField(
        verbose_name='Статус',
        max_length=20,
        choices=STATUS_CHOICES
    )
    server_response = models.TextField(
        verbose_name='Ответ сервера',
        blank=True,
        null=True
    )
    mailing = models.ForeignKey(
        Mailing,
        verbose_name='Рассылка',
        on_delete=models.CASCADE,
        related_name='attempts'
    )
    client = models.ForeignKey(
        Client,
        verbose_name='Клиент',
        on_delete=models.CASCADE
    )

    class Meta:
        verbose_name = 'Попытка рассылки'
        verbose_name_plural = 'Попытки рассылок'

    def __str__(self):
        return f"{self.mailing} - {self.client.email} ({self.status})"


class CustomUser(AbstractUser):
    """Кастомный пользователь с ролями"""
    ROLE_CHOICES = [
        ('user', 'Пользователь'),
        ('manager', 'Менеджер'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='user',
        verbose_name='Роль'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Активен'
    )
    is_blocked = models.BooleanField(
        default=False,
        verbose_name='Заблокирован'
    )

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='группы',
        blank=True,
        help_text='Группы, к которым принадлежит пользователь.',
        related_name="custom_users",
        related_query_name="custom_user",
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='Разрешения пользователя',
        blank=True,
        help_text='Специфические разрешения для этого пользователя.',
        related_name="custom_user_permissions",
        related_query_name="custom_user",
    )

    def __str__(self):
        return self.username