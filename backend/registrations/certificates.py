from io import BytesIO
from pathlib import Path

from django.conf import settings
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

ASSETS_DIR = Path(settings.BASE_DIR) / "assets"
CERTIFICATE_PNG = ASSETS_DIR / "certificate.png"
VERLAG_BOLD = ASSETS_DIR / "fonts" / "VerlagBold.otf"


def build_certificate_pdf(full_name: str) -> bytes:
    """
    Build a one-page PDF using certificate.png as full-page background
    and draw the participant name centered above the underline (VerlagBold).
    """
    if not CERTIFICATE_PNG.exists():
        raise FileNotFoundError(f"Missing certificate image: {CERTIFICATE_PNG}")
    if not VERLAG_BOLD.exists():
        raise FileNotFoundError(f"Missing font: {VERLAG_BOLD}")

    image = Image.open(CERTIFICATE_PNG).convert("RGB")
    page_w, page_h = image.size
    draw = ImageDraw.Draw(image)

    name = (full_name or "").strip() or "Participant"
    # Gap between "THIS IS TO CERTIFY THAT" (~490) and the navy underline (~598)
    name_center_y = 565
    max_width = 900
    font_size = 42
    fill = (10, 38, 89)  # navy to match certificate text

    font = ImageFont.truetype(str(VERLAG_BOLD), font_size)
    while font_size > 22:
        bbox = draw.textbbox((0, 0), name, font=font)
        text_w = bbox[2] - bbox[0]
        if text_w <= max_width:
            break
        font_size -= 2
        font = ImageFont.truetype(str(VERLAG_BOLD), font_size)

    draw.text(
        (page_w / 2, name_center_y),
        name,
        font=font,
        fill=fill,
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
