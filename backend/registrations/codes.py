import secrets

from .models import Registration


def generate_unique_code():
    while True:
        code = f"{secrets.randbelow(100000):05d}"
        if not Registration.objects.filter(unique_code=code).exists():
            return code
