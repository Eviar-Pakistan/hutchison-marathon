from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from registrations.emails import send_certificate_email, send_reminder_email
from registrations.models import EmailJob, EmailOutbox, Registration


class Command(BaseCommand):
    help = "Process pending reminder/certificate outbox items (cron-friendly)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--limit",
            type=int,
            default=30,
            help="Max outbox rows to process in this run (default: 30).",
        )
        parser.add_argument(
            "--job-id",
            type=int,
            default=None,
            help="Optional: only process items for this job id.",
        )

    def handle(self, *args, **options):
        limit = max(1, options["limit"])
        job_id = options["job_id"]

        qs = (
            EmailOutbox.objects.select_related("registration", "job")
            .filter(status=EmailOutbox.PENDING)
            .order_by("id")
        )
        if job_id:
            qs = qs.filter(job_id=job_id)

        items = list(qs[:limit])
        if not items:
            self.stdout.write("No pending outbox items.")
            return

        touched_jobs = set()
        sent_count = 0
        failed_count = 0

        for item in items:
            touched_jobs.add(item.job_id)
            self._mark_job_running(item.job)

            try:
                self._send_item(item)
                with transaction.atomic():
                    item.status = EmailOutbox.SENT
                    item.sent_at = timezone.now()
                    item.attempts += 1
                    item.last_error = ""
                    item.save(
                        update_fields=["status", "sent_at", "attempts", "last_error"]
                    )
                    self._mark_registration_sent(item)
                sent_count += 1
            except Exception as exc:  # noqa: BLE001 - worker must continue
                with transaction.atomic():
                    item.status = EmailOutbox.FAILED
                    item.attempts += 1
                    item.last_error = str(exc)[:2000]
                    item.save(update_fields=["status", "attempts", "last_error"])
                failed_count += 1
                self.stderr.write(
                    f"Failed outbox #{item.id} ({item.job_type}): {exc}"
                )

        for job_pk in touched_jobs:
            self._refresh_job_status(job_pk)

        self.stdout.write(
            self.style.SUCCESS(
                f"Processed {len(items)} item(s): {sent_count} sent, {failed_count} failed."
            )
        )

    def _send_item(self, item):
        registration = item.registration
        if item.job_type == EmailJob.REMINDER:
            if registration.reminder_sent:
                return
            send_reminder_email(registration)
        elif item.job_type == EmailJob.CERTIFICATE:
            if registration.certificate_sent:
                return
            if not registration.participate:
                raise ValueError("Participant is not checked in.")
            send_certificate_email(registration)
        else:
            raise ValueError(f"Unknown job type: {item.job_type}")

    def _mark_registration_sent(self, item):
        now = timezone.now()
        if item.job_type == EmailJob.REMINDER:
            Registration.objects.filter(pk=item.registration_id).update(
                reminder_sent=True,
                reminder_sent_at=now,
            )
        elif item.job_type == EmailJob.CERTIFICATE:
            Registration.objects.filter(pk=item.registration_id).update(
                certificate_sent=True,
                certificate_sent_at=now,
            )

    def _mark_job_running(self, job):
        if job.status in (EmailJob.PENDING, EmailJob.FAILED):
            EmailJob.objects.filter(pk=job.pk).update(
                status=EmailJob.RUNNING,
                started_at=job.started_at or timezone.now(),
            )
            job.status = EmailJob.RUNNING

    def _refresh_job_status(self, job_id):
        job = EmailJob.objects.get(pk=job_id)
        pending = job.items.filter(status=EmailOutbox.PENDING).count()
        sent = job.items.filter(status=EmailOutbox.SENT).count()
        failed = job.items.filter(status=EmailOutbox.FAILED).count()
        total = job.items.count()

        updates = {"sent": sent, "failed": failed, "total": total}
        if pending == 0:
            updates["status"] = EmailJob.DONE if failed == 0 else EmailJob.FAILED
            updates["finished_at"] = timezone.now()
        else:
            updates["status"] = EmailJob.RUNNING
            updates["finished_at"] = None

        EmailJob.objects.filter(pk=job_id).update(**updates)
