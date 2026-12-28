from django.conf import settings
from django.db import models


class Registration(models.Model):
    full_name = models.CharField(max_length=150)
    contact_number = models.CharField(max_length=20)
    email = models.EmailField(max_length=254, unique=True)
    cnic = models.CharField(max_length=13, unique=True)
    unique_code = models.CharField(max_length=16, unique=True)
    welcome_pack = models.BooleanField(default=False)
    participate = models.BooleanField(default=False)
    email_sent = models.BooleanField(default=False)
    reminder_sent = models.BooleanField(default=False)
    reminder_sent_at = models.DateTimeField(null=True, blank=True)
    certificate_sent = models.BooleanField(default=False)
    certificate_sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "registrations"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} ({self.unique_code})"


class EmailJob(models.Model):
    REMINDER = "reminder"
    CERTIFICATE = "certificate"
    JOB_TYPE_CHOICES = [
        (REMINDER, "Reminder"),
        (CERTIFICATE, "Certificate"),
    ]

    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"
    STATUS_CHOICES = [
        (PENDING, "Pending"),
        (RUNNING, "Running"),
        (DONE, "Done"),
        (FAILED, "Failed"),
    ]

    job_type = models.CharField(max_length=20, choices=JOB_TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=PENDING)
    total = models.PositiveIntegerField(default=0)
    sent = models.PositiveIntegerField(default=0)
    failed = models.PositiveIntegerField(default=0)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="email_jobs",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "email_jobs"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.job_type} job #{self.pk} ({self.status})"


class EmailOutbox(models.Model):
    PENDING = "pending"
    PROCESSING = "processing"
    SENT = "sent"
    FAILED = "failed"
    STATUS_CHOICES = [
        (PENDING, "Pending"),
        (PROCESSING, "Processing"),
        (SENT, "Sent"),
        (FAILED, "Failed"),
    ]

    job = models.ForeignKey(EmailJob, on_delete=models.CASCADE, related_name="items")
    registration = models.ForeignKey(
        Registration,
        on_delete=models.CASCADE,
        related_name="outbox_items",
    )
    job_type = models.CharField(max_length=20, choices=EmailJob.JOB_TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=PENDING)
    attempts = models.PositiveSmallIntegerField(default=0)
    last_error = models.TextField(blank=True, default="")
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "email_outbox"
        ordering = ["id"]
        indexes = [
            models.Index(fields=["status", "job_type"]),
        ]

    def __str__(self):
        return f"{self.job_type} → {self.registration_id} ({self.status})"
