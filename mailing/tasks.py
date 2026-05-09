from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone
from django.core.exceptions import ValidationError
from .models import Mailing, MailingAttempt


@shared_task
def send_mailing_task(mailing_id):
    """Отправка рассылки через Celery"""
    try:
        mailing = Mailing.objects.get(id=mailing_id)
        now = timezone.now()

        # Валидация времени
        if not (mailing.start_time <= now <= mailing.end_time):
            raise ValidationError(
                f"Время отправки не разрешено! "
                f"Текущее: {now}, Разрешено: {mailing.start_time} - {mailing.end_time}"
            )

        # Отправка каждому получателю
        for client in mailing.recipients.all():
            try:
                send_mail(
                    subject=mailing.message.subject,
                    message=mailing.message.body,
                    from_email='noreply@yourproject.com',
                    recipient_list=[client.email],
                    fail_silently=False,
                )
                MailingAttempt.objects.create(
                    mailing=mailing,
                    status=MailingAttempt.STATUS_SUCCESS,
                    server_response='Письмо успешно доставлено'
                )
            except Exception as email_error:
                MailingAttempt.objects.create(
                    mailing=mailing,
                    status=MailingAttempt.STATUS_ERROR,
                    server_response=f"Ошибка SMTP: {str(email_error)}"
                )

    except Mailing.DoesNotExist:
        pass
    except Exception as e:
        MailingAttempt.objects.create(
            mailing_id=mailing_id,
            status=MailingAttempt.STATUS_ERROR,
            server_response=str(e)
        )