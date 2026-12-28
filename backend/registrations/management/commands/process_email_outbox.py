from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import F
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

        touched_jobs = set()
        sent_count = 0
        failed_count = 0
        processed = 0

        while processed < limit:
            item = self._claim_next_item(job_id)
            if item is None:
                break

            processed += 1
            touched_jobs.add(item.job_id)
            self._mark_job_running(item.job)

            try:
                sent = self._send_item(item)
                with transaction.atomic():
                    item.status = EmailOutbox.SENT
                    item.sent_at = timezone.now()
                    item.last_error = ""
                    item.save(update_fields=["status", "sent_at", "last_error"])
                    if sent:
                        self._mark_registration_sent(item)
                sent_count += 1
            except Exception as exc:  # noqa: BLE001 - worker must continue
                # Keep registration claimed on failure so a timeout after Gmail
                # accepted the mail cannot produce a second delivery on retry.
                # Ops "Retry failed" clears the claim intentionally.
                with transaction.atomic():
                    item.status = EmailOutbox.FAILED
                    item.last_error = str(exc)[:2000]
                    item.save(update_fields=["status", "last_error"])
                failed_count += 1
                self.stderr.write(
                    f"Failed outbox #{item.id} ({item.job_type}): {exc}"
                )

        if processed == 0:
            self.stdout.write("No pending outbox items.")
            return

        for job_pk in touched_jobs:
            self._refresh_job_status(job_pk)

        self.stdout.write(
            self.style.SUCCESS(
                f"Processed {processed} item(s): {sent_count} sent, {failed_count} failed."
            )
        )

    def _claim_next_item(self, job_id):
        """
        Move one pending row to processing in a single UPDATE so overlapping
        cron runs cannot pick the same certificate twice while SMTP is slow.
        """
        with transaction.atomic():
            qs = (
                EmailOutbox.objects.select_for_update(skip_locked=True)
                .filter(status=EmailOutbox.PENDING)
                .order_by("id")
            )
            if job_id:
                qs = qs.filter(job_id=job_id)
            item = qs.first()
            if item is None:
                return None

            claimed = EmailOutbox.objects.filter(
                pk=item.pk, status=EmailOutbox.PENDING
            ).update(
                status=EmailOutbox.PROCESSING,
                attempts=F("attempts") + 1,
            )
            if not claimed:
                return None

            return (
                EmailOutbox.objects.select_related("registration", "job").get(pk=item.pk)
            )

    def _send_item(self, item):
        """
        Claim the registration flag BEFORE SMTP so a timeout/retry cannot
        deliver a second real email. Returns False if already claimed/sent.
        """
        now = timezone.now()
        if item.job_type == EmailJob.REMINDER:
            claimed = Registration.objects.filter(
                pk=item.registration_id, reminder_sent=False
            ).update(reminder_sent=True, reminder_sent_at=now)
            if not claimed:
                return False
            send_reminder_email(item.registration)
            return True

        if item.job_type == EmailJob.CERTIFICATE:
            registration = item.registration
            if not registration.participate:
                raise ValueError("Participant is not checked in.")
            claimed = Registration.objects.filter(
                pk=item.registration_id,
                participate=True,
                certificate_sent=False,
            ).update(certificate_sent=True, certificate_sent_at=now)
            if not claimed:
                return False
            send_certificate_email(registration)
            return True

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
        pending = job.items.filter(
            status__in=[EmailOutbox.PENDING, EmailOutbox.PROCESSING]
        ).count()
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
