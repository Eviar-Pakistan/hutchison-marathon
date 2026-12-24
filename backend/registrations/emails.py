from django.conf import settings
from django.core.mail import send_mail


def send_registration_email(registration):
    subject = "Thank you for registering for HutchisonPort Walkathon 2026"
    message = (
        f"Dear {registration.full_name},\n\n"
        "Thank you for registering for HutchisonPort Walkathon 2026.\n"
        "We are glad to have you with us.\n\n"
        f"Your unique registration code is: {registration.unique_code}\n\n"
        "Please keep this code safe and show it at check-in on the event day.\n\n"
        "Regards,\n"
        "HutchisonPort Walkathon 2026 Team"
    )
    from_email = settings.DEFAULT_FROM_EMAIL or settings.EMAIL_HOST_USER or "noreply@localhost"
    send_mail(
        subject=subject,
        message=message,
        from_email=from_email,
        recipient_list=[registration.email],
        fail_silently=False,
    )
