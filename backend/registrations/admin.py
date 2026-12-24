from django.contrib import admin

from .models import Registration


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "email",
        "cnic",
        "unique_code",
        "welcome_pack",
        "participate",
        "email_sent",
        "created_at",
    )
    search_fields = ("full_name", "email", "cnic", "unique_code")
    list_filter = ("welcome_pack", "participate", "email_sent")
