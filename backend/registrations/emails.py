from django.conf import settings
from django.core.mail import EmailMessage, EmailMultiAlternatives, send_mail
from django.template.loader import render_to_string

from .certificates import build_certificate_pdf


def _from_email():
    return settings.DEFAULT_FROM_EMAIL or settings.EMAIL_HOST_USER or "noreply@localhost"


def send_registration_email(registration):
    subject = "Thank you for registering for Hutchison Ports Walkathon 2027"
    message = (
        f"Dear {registration.full_name},\n\n"
        "Thank you for registering for Hutchison Ports Walkathon 2027.\n"
        "We are glad to have you with us.\n\n"
        f"Your unique registration code is: {registration.unique_code}\n\n"
        "Please keep this code safe and show it at check-in on the event day.\n\n"
        "Walk Together, Grow Together.\n\n"
        "Regards,\n"
        "Hutchison Ports Walkathon 2027 Team"
    )
    send_mail(
        subject=subject,
        message=message,
        from_email=_from_email(),
        recipient_list=[registration.email],
        fail_silently=False,
    )


def send_reminder_email(registration):
    context = {
        "full_name": registration.full_name,
        "unique_code": registration.unique_code,
    }
    html_body = render_to_string("emails/walkathon_reminder.html", context)
    text_body = (
        f"Dear {registration.full_name},\n\n"
        "This is a friendly reminder that you are registered for "
        "Hutchison Ports Walkathon 2027.\n\n"
        f"Your unique registration code: {registration.unique_code}\n\n"
        "Please keep this code ready and show it at check-in on the event day.\n\n"
        "Walk Together, Grow Together.\n\n"
        "Regards,\n"
        "Hutchison Ports Walkathon 2027 Team"
    )
    email = EmailMultiAlternatives(
        subject="Reminder: Hutchison Ports Walkathon 2027",
        body=text_body,
        from_email=_from_email(),
        to=[registration.email],
    )
    email.attach_alternative(html_body, "text/html")
    email.send(fail_silently=False)


def send_certificate_email(registration):
    """Send one email only: text body + a single PDF attachment."""
    pdf_bytes = build_certificate_pdf(registration.full_name)
    safe_name = "".join(
        ch if ch.isalnum() or ch in (" ", "-", "_") else "_"
        for ch in registration.full_name
    ).strip().replace(" ", "_") or "participant"
    filename = f"Certificate-{safe_name}.pdf"

    subject = "Your Hutchison Ports Walkathon 2027 Certificate"
    body = (
        f"Dear {registration.full_name},\n\n"
        "Thank you for participating in Hutchison Ports Walkathon 2027.\n"
        "Please find your Certificate of Participation attached.\n\n"
        "Walk Together, Grow Together.\n\n"
        "Regards,\n"
        "Hutchison Ports Walkathon 2027 Team"
    )
    email = EmailMessage(
        subject=subject,
        body=body,
        from_email=_from_email(),
        to=[registration.email],
    )
    email.attach(filename, pdf_bytes, "application/pdf")
    # One SMTP send — text + PDF together in the same message
    email.send(fail_silently=False)
