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
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "registrations"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} ({self.unique_code})"
