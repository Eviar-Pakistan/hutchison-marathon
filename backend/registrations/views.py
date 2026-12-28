from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .codes import generate_unique_code
from .emails import send_registration_email
from .models import Registration
from .serializers import (
    AdminLoginSerializer,
    RegistrationCreateSerializer,
    RegistrationDetailSerializer,
)


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegistrationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        registration = Registration.objects.create(
            full_name=data["full_name"],
            contact_number=data["contact_number"],
            email=data["email"],
            cnic=data["cnic"],
            unique_code=generate_unique_code(),
            welcome_pack=False,
            participate=False,
            email_sent=False,
        )

        try:
            send_registration_email(registration)
            registration.email_sent = True
            registration.save(update_fields=["email_sent", "updated_at"])
        except Exception:
            return Response(
                {
                    "success": True,
                    "email_sent": False,
                    "message": (
                        "Registration saved, but the confirmation email could not be sent. "
                        "Please contact the event team with your CNIC."
                    ),
                },
                status=status.HTTP_201_CREATED,
            )

        return Response(
            {
                "success": True,
                "email_sent": True,
                "message": (
                    "Thank you for registering for Hutchison Ports Walkathon 2027. "
                    "Please check your email for your unique registration code."
                ),
            },
            status=status.HTTP_201_CREATED,
        )


class AdminLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = AdminLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(
            username=serializer.validated_data["username"],
            password=serializer.validated_data["password"],
        )
        if user is None or not user.is_staff:
            return Response(
                {"detail": "Invalid admin username or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "username": user.username,
            }
        )


class AdminLookupView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        code = (request.query_params.get("code") or "").strip().upper()
        if not code:
            return Response(
                {"detail": "Enter a unique registration code."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            registration = Registration.objects.get(unique_code=code)
        except Registration.DoesNotExist:
            return Response(
                {"detail": "No participant found for this code."},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(RegistrationDetailSerializer(registration).data)


class AdminListView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        registrations = Registration.objects.all().order_by("-created_at")
        return Response(RegistrationDetailSerializer(registrations, many=True).data)


class WelcomePackView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        try:
            registration = Registration.objects.get(pk=pk)
        except Registration.DoesNotExist:
            return Response(
                {"detail": "Participant not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if registration.participate:
            return Response(
                {
                    "detail": "This participant has already been checked in.",
                    "registration": RegistrationDetailSerializer(registration).data,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        registration.welcome_pack = True
        registration.participate = True
        registration.save(update_fields=["welcome_pack", "participate", "updated_at"])
        return Response(RegistrationDetailSerializer(registration).data)


class ProceedView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        try:
            registration = Registration.objects.get(pk=pk)
        except Registration.DoesNotExist:
            return Response(
                {"detail": "Participant not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if registration.participate:
            return Response(
                {
                    "detail": "This participant has already been checked in.",
                    "registration": RegistrationDetailSerializer(registration).data,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        registration.participate = True
        registration.save(update_fields=["participate", "updated_at"])
        return Response(RegistrationDetailSerializer(registration).data)
