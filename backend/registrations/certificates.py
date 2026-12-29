from io import BytesIO
from pathlib import Path

from django.conf import settings
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

ASSETS_DIR = Path(settings.BASE_DIR) / "assets"
CERTIFICATE_IMAGE = ASSETS_DIR / "certificate.jpeg"
NAME_FONT = ASSETS_DIR / "fonts" / "EdwardianScriptITC.ttf"
BODY_FONT = ASSETS_DIR / "fonts" / "Verlag-Book.otf"

# Positions measured on the 1536x1024 certificate artboard.
ARTBOARD_W = 1536
ARTBOARD_H = 1024
LEFT_PHRASE = "THIS IS TO CERTIFY THAT"
RIGHT_PHRASE = "HAS SUCCESSFULLY"
PHRASE_BASELINE_Y = 711.0
PHRASE_FONT_SIZE = 28.07
NAME_FONT_SIZE = 112.28
NAME_GAP = 26
MAX_LINE_WIDTH = 1240
MIN_NAME_FONT_SIZE = 36
NAME_FILL = (31, 58, 101)
PHRASE_FILL = (0, 0, 0)
BACKGROUND = (254, 254, 254)

# Original phrase boxes on the blank certificate, with padding.
LEFT_PHRASE_COVER = (190, 668, 555, 728)
RIGHT_PHRASE_COVER = (1050, 668, 1345, 728)


def _text_width(draw, text, font) -> float:
    bbox = draw.textbbox((0, 0), text, font=font, anchor="ls")
    return bbox[2] - bbox[0]


def build_certificate_pdf(full_name: str) -> bytes:
    """
    Draw the participant name in Edwardian Script ITC and slide
    the surrounding phrases so the gap follows the name length.
    """
    if not CERTIFICATE_IMAGE.exists():
        raise FileNotFoundError(f"Missing certificate image: {CERTIFICATE_IMAGE}")
    if not NAME_FONT.exists():
        raise FileNotFoundError(f"Missing font: {NAME_FONT}")
    if not BODY_FONT.exists():
        raise FileNotFoundError(f"Missing font: {BODY_FONT}")

    image = Image.open(CERTIFICATE_IMAGE).convert("RGB")
    page_w, page_h = image.size
    draw = ImageDraw.Draw(image)

    scale_x = page_w / ARTBOARD_W
    scale_y = page_h / ARTBOARD_H

    def cover(box):
        x0, y0, x1, y1 = box
        draw.rectangle(
            [x0 * scale_x, y0 * scale_y, x1 * scale_x, y1 * scale_y],
            fill=BACKGROUND,
        )

    cover(LEFT_PHRASE_COVER)
    cover(RIGHT_PHRASE_COVER)

    name = (full_name or "").strip() or "Participant"
    body_font = ImageFont.truetype(
        str(BODY_FONT), max(12, int(round(PHRASE_FONT_SIZE * scale_y)))
    )
    name_size = max(24, int(round(NAME_FONT_SIZE * scale_y)))
    min_name_size = max(24, int(round(MIN_NAME_FONT_SIZE * scale_y)))
    name_font = ImageFont.truetype(str(NAME_FONT), name_size)

    left_w = _text_width(draw, LEFT_PHRASE, body_font) / scale_x
    right_w = _text_width(draw, RIGHT_PHRASE, body_font) / scale_x
    max_name_w = MAX_LINE_WIDTH - left_w - right_w - (2 * NAME_GAP)

    while name_size > min_name_size:
        name_w = _text_width(draw, name, name_font) / scale_x
        if name_w <= max_name_w:
            break
        name_size -= 4
        name_font = ImageFont.truetype(str(NAME_FONT), name_size)

    name_w = _text_width(draw, name, name_font) / scale_x
    total_w = left_w + NAME_GAP + name_w + NAME_GAP + right_w
    cursor_x = (ARTBOARD_W - total_w) / 2
    baseline_y = PHRASE_BASELINE_Y * scale_y

    draw.text(
        (cursor_x * scale_x, baseline_y),
        LEFT_PHRASE,
        font=body_font,
        fill=PHRASE_FILL,
        anchor="ls",
    )
    cursor_x += left_w + NAME_GAP
    draw.text(
        (cursor_x * scale_x, baseline_y),
        name,
        font=name_font,
        fill=NAME_FILL,
        anchor="ls",
    )
    cursor_x += name_w + NAME_GAP
    draw.text(
        (cursor_x * scale_x, baseline_y),
        RIGHT_PHRASE,
        font=body_font,
        fill=PHRASE_FILL,
        anchor="ls",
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
