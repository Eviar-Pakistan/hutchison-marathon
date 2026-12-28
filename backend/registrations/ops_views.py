from django.db import transaction
from django.db.models import Count, Q
from django.http import HttpResponse
from django.template.loader import render_to_string
from rest_framework import status
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from .certificates import build_certificate_pdf
from .models import EmailJob, EmailOutbox, Registration


def _job_payload(job):
    return {
        "id": job.id,
        "job_type": job.job_type,
        "status": job.status,
        "total": job.total,
        "sent": job.sent,
        "failed": job.failed,
        "pending": max(job.total - job.sent - job.failed, 0),
        "created_at": job.created_at,
        "started_at": job.started_at,
        "finished_at": job.finished_at,
    }


def _create_job(job_type, queryset, user):
    registrations = list(queryset.order_by("id"))
    if not registrations:
        return None, Response(
            {"detail": "No eligible participants for this job."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    with transaction.atomic():
        job = EmailJob.objects.create(
            job_type=job_type,
            status=EmailJob.PENDING,
            total=len(registrations),
            created_by=user if user and user.is_authenticated else None,
        )
        EmailOutbox.objects.bulk_create(
            [
                EmailOutbox(
                    job=job,
                    registration=reg,
                    job_type=job_type,
                    status=EmailOutbox.PENDING,
                )
                for reg in registrations
            ]
        )
    return job, None


class OpsSummaryView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        totals = Registration.objects.aggregate(
            registered=Count("id"),
            checked_in=Count("id", filter=Q(participate=True)),
            reminders_sent=Count("id", filter=Q(reminder_sent=True)),
            reminders_pending=Count("id", filter=Q(reminder_sent=False)),
            certificates_sent=Count(
                "id", filter=Q(participate=True, certificate_sent=True)
            ),
            certificates_pending=Count(
                "id", filter=Q(participate=True, certificate_sent=False)
            ),
        )
        recent_jobs = [
            _job_payload(job)
            for job in EmailJob.objects.all()[:10]
        ]
        return Response({"counts": totals, "recent_jobs": recent_jobs})


class OpsReminderStartView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        audience = (request.data.get("audience") or "not_sent").strip().lower()
        qs = Registration.objects.all()
        if audience == "not_sent":
            qs = qs.filter(reminder_sent=False)
        elif audience == "not_checked_in":
            qs = qs.filter(reminder_sent=False, participate=False)
        elif audience == "all":
            qs = qs.filter(reminder_sent=False)
        else:
            return Response(
                {"detail": "audience must be not_sent, not_checked_in, or all."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        job, error = _create_job(EmailJob.REMINDER, qs, request.user)
        if error:
            return error
        return Response(_job_payload(job), status=status.HTTP_201_CREATED)


class OpsCertificateStartView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        qs = Registration.objects.filter(participate=True, certificate_sent=False)
        job, error = _create_job(EmailJob.CERTIFICATE, qs, request.user)
        if error:
            return error
        return Response(_job_payload(job), status=status.HTTP_201_CREATED)


class OpsJobDetailView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request, job_id):
        try:
            job = EmailJob.objects.get(pk=job_id)
        except EmailJob.DoesNotExist:
            return Response(
                {"detail": "Job not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(_job_payload(job))


class OpsJobRetryFailedView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, job_id):
        try:
            job = EmailJob.objects.get(pk=job_id)
        except EmailJob.DoesNotExist:
            return Response(
                {"detail": "Job not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        failed_items = list(job.items.filter(status=EmailOutbox.FAILED))
        if not failed_items:
            return Response(
                {"detail": "No failed items to retry."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            for item in failed_items:
                # Clear send flags so the worker can claim and send again
                if item.job_type == EmailJob.REMINDER:
                    Registration.objects.filter(pk=item.registration_id).update(
                        reminder_sent=False,
                        reminder_sent_at=None,
                    )
                elif item.job_type == EmailJob.CERTIFICATE:
                    Registration.objects.filter(pk=item.registration_id).update(
                        certificate_sent=False,
                        certificate_sent_at=None,
                    )
                item.status = EmailOutbox.PENDING
                item.last_error = ""
                item.save(update_fields=["status", "last_error"])
            job.failed = max(job.failed - len(failed_items), 0)
            job.status = EmailJob.PENDING
            job.finished_at = None
            job.save(update_fields=["failed", "status", "finished_at"])

        return Response(_job_payload(job))


class OpsReminderPreviewView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        sample = Registration.objects.order_by("-created_at").first()
        context = {
            "full_name": sample.full_name if sample else "Sample Participant",
            "unique_code": sample.unique_code if sample else "ABC123",
        }
        html = render_to_string("emails/walkathon_reminder.html", context)
        return HttpResponse(html, content_type="text/html")


class OpsCertificatePreviewView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        code = (request.query_params.get("code") or "").strip().upper()
        if code:
            try:
                registration = Registration.objects.get(unique_code=code)
                name = registration.full_name
            except Registration.DoesNotExist:
                return Response(
                    {"detail": "No participant found for this code."},
                    status=status.HTTP_404_NOT_FOUND,
                )
        else:
            sample = (
                Registration.objects.filter(participate=True)
                .order_by("-updated_at")
                .first()
            )
            name = sample.full_name if sample else "Sample Participant"

        try:
            pdf_bytes = build_certificate_pdf(name)
        except FileNotFoundError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = 'inline; filename="certificate-preview.pdf"'
        return response
