from io import BytesIO
from pathlib import Path

from django.conf import settings
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

ASSETS_DIR = Path(settings.BASE_DIR) / "assets"
CERTIFICATE_IMAGE = ASSETS_DIR / "certificate.jpeg"
NAME_FONT = ASSETS_DIR / "fonts" / "EdwardianScriptITC.ttf"

# Positions measured on the 1536x1024 certificate artboard.
ARTBOARD_W = 1536
ARTBOARD_H = 1024
NAME_CENTER_X = 790.8
NAME_CENTER_Y = 681.7
NAME_FONT_SIZE = 112.3
NAME_MAX_WIDTH = 520
NAME_FILL = (20, 40, 90)


def build_certificate_pdf(full_name: str) -> bytes:
    """
    Draw the participant name in Edwardian Script ITC in the gap
    between "THIS IS TO CERTIFY THAT" and "HAS SUCCESSFULLY".
    """
    if not CERTIFICATE_IMAGE.exists():
        raise FileNotFoundError(f"Missing certificate image: {CERTIFICATE_IMAGE}")
    if not NAME_FONT.exists():
        raise FileNotFoundError(f"Missing font: {NAME_FONT}")

    image = Image.open(CERTIFICATE_IMAGE).convert("RGB")
    page_w, page_h = image.size
    draw = ImageDraw.Draw(image)

    scale_x = page_w / ARTBOARD_W
    scale_y = page_h / ARTBOARD_H
    name = (full_name or "").strip() or "Participant"
    font_size = max(24, int(NAME_FONT_SIZE * scale_y))
    max_width = NAME_MAX_WIDTH * scale_x
    font = ImageFont.truetype(str(NAME_FONT), font_size)

    while font_size > 28:
        bbox = draw.textbbox((0, 0), name, font=font)
        if (bbox[2] - bbox[0]) <= max_width:
            break
        font_size -= 4
        font = ImageFont.truetype(str(NAME_FONT), font_size)

    draw.text(
        (NAME_CENTER_X * scale_x, NAME_CENTER_Y * scale_y),
        name,
        font=font,
        fill=NAME_FILL,
        anchor="mm",
    )

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=(page_w, page_h))
    pdf.drawImage(
        ImageReader(image),
        0,
        0,
        width=page_w,
        height=page_h,
        preserveAspectRatio=True,
        anchor="c",
    )
    pdf.showPage()
    pdf.save()
    return buffer.getvalue()
