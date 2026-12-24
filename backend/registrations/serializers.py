from rest_framework import serializers

from .models import Registration
from .validators import (
    validate_cnic,
    validate_contact_number,
    validate_email_address,
    validate_full_name,
)


class RegistrationCreateSerializer(serializers.Serializer):
    full_name = serializers.CharField()
    contact_number = serializers.CharField()
    email = serializers.CharField()
    cnic = serializers.CharField()

    def validate_full_name(self, value):
        try:
            return validate_full_name(value)
        except ValueError as exc:
            raise serializers.ValidationError(str(exc)) from exc

    def validate_contact_number(self, value):
        try:
            return validate_contact_number(value)
        except ValueError as exc:
            raise serializers.ValidationError(str(exc)) from exc

    def validate_email(self, value):
        try:
            email = validate_email_address(value)
        except ValueError as exc:
            raise serializers.ValidationError(str(exc)) from exc
        if Registration.objects.filter(email=email).exists():
            raise serializers.ValidationError("This email address is already registered.")
        return email

    def validate_cnic(self, value):
        try:
            cnic = validate_cnic(value)
        except ValueError as exc:
            raise serializers.ValidationError(str(exc)) from exc
        if Registration.objects.filter(cnic=cnic).exists():
            raise serializers.ValidationError("This CNIC is already registered.")
        return cnic


class RegistrationDetailSerializer(serializers.ModelSerializer):
    welcome_pack = serializers.SerializerMethodField()
    participate = serializers.SerializerMethodField()
    email_sent = serializers.SerializerMethodField()

    class Meta:
        model = Registration
        fields = [
            "id",
            "full_name",
            "contact_number",
            "email",
            "cnic",
            "unique_code",
            "welcome_pack",
            "participate",
            "email_sent",
            "created_at",
        ]

    def get_welcome_pack(self, obj):
        return 1 if obj.welcome_pack else 0

    def get_participate(self, obj):
        return 1 if obj.participate else 0

    def get_email_sent(self, obj):
        return 1 if obj.email_sent else 0


class AdminLoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
