import re

NAME_RE = re.compile(r"^[A-Za-z]+(?: [A-Za-z]+)*$")
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
CNIC_RE = re.compile(r"^\d{13}$")
LOCAL_PHONE_RE = re.compile(r"^03\d{9}$")


def normalize_name(value):
    return " ".join((value or "").strip().split())


def validate_full_name(value):
    name = normalize_name(value)
    if len(name) < 2 or len(name) > 150:
        raise ValueError("Name must be between 2 and 150 characters.")
    if not NAME_RE.match(name):
        raise ValueError("Name can only contain letters and spaces.")
    return name


def validate_email_address(value):
    email = (value or "").strip().lower()
    if not email:
        raise ValueError("Email address is required.")
    if not EMAIL_RE.match(email):
        raise ValueError("Enter a valid email address.")
    return email


def normalize_cnic(value):
    return re.sub(r"\D", "", value or "")


def validate_cnic(value):
    cnic = normalize_cnic(value)
    if not CNIC_RE.match(cnic):
        raise ValueError("CNIC must be 13 digits, for example 35202-1234567-1.")
    return cnic


def normalize_contact_number(value):
    raw = (value or "").strip()
    digits = re.sub(r"[^\d+]", "", raw)

    if digits.startswith("+92"):
        national = digits[3:]
    elif digits.startswith("0092"):
        national = digits[4:]
    elif digits.startswith("92") and len(re.sub(r"\D", "", digits)) == 12:
        national = re.sub(r"\D", "", digits)[2:]
    else:
        national = re.sub(r"\D", "", digits)
        if LOCAL_PHONE_RE.match(national):
            return national
        raise ValueError(
            "Contact number must be 11 digits starting with 03, or use +92 followed by 10 digits."
        )

    national = re.sub(r"\D", "", national)
    if len(national) == 10 and national.startswith("3"):
        return f"0{national}"

    raise ValueError(
        "Contact number must be 11 digits starting with 03, or use +92 followed by 10 digits."
    )


def validate_contact_number(value):
    if not (value or "").strip():
        raise ValueError("Contact number is required.")
    return normalize_contact_number(value)
