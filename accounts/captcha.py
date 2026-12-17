import io
import math
import os
import secrets
import time

from PIL import Image, ImageDraw, ImageFont

# Exclude visually ambiguous characters (0/O, 1/I/L)
CAPTCHA_CHARS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'
CAPTCHA_LENGTH = 5
CAPTCHA_TTL_SECONDS = 300
CAPTCHA_SESSION_KEY = 'login_captcha'


def generate_captcha_code(length=CAPTCHA_LENGTH):
    """Return a cryptographically random alphanumeric CAPTCHA string."""
    return ''.join(secrets.choice(CAPTCHA_CHARS) for _ in range(length))


def store_captcha_in_session(request, code=None):
    """Store a fresh CAPTCHA code and expiry timestamp in the user session."""
    if code is None:
        code = generate_captcha_code()
    request.session[CAPTCHA_SESSION_KEY] = {
        'code': code.upper(),
        'expires_at': time.time() + CAPTCHA_TTL_SECONDS,
    }
    return code


def verify_captcha(request, user_input):
    """
    Validate and consume the session CAPTCHA code (single-use).

    Returns (is_valid, error_message).
    """
    data = request.session.pop(CAPTCHA_SESSION_KEY, None)
    if not data:
        return False, 'CAPTCHA expired or missing. Please enter the new code.'

    if time.time() > data.get('expires_at', 0):
        return False, 'CAPTCHA has expired. Please enter the new code.'

    cleaned = (user_input or '').strip().upper()
    if not cleaned or not secrets.compare_digest(cleaned, data.get('code', '')):
        return False, 'Invalid CAPTCHA code. Please try again.'

    return True, None


def _load_captcha_font(size=30):
    """Load a readable font across Linux/Windows and older/newer Pillow versions."""
    font_candidates = [
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
        '/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf',
        '/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf',
        '/usr/share/fonts/liberation/LiberationSans-Bold.ttf',
        'C:/Windows/Fonts/arialbd.ttf',
        'arial.ttf',
    ]
    for path in font_candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size), False
            except (OSError, ImportError):
                continue

    try:
        return ImageFont.load_default(size=size), False
    except (TypeError, ImportError):
        # Older Pillow (<10.1) or builds without FreeType
        return ImageFont.load_default(), True


def render_captcha_png(code, width=180, height=56):
    """Render the given CAPTCHA code as a noisy PNG image and return bytes."""
    bg_r = 240 + secrets.randbelow(12)
    bg_g = 244 + secrets.randbelow(10)
    bg_b = 248 + secrets.randbelow(8)
    image = Image.new('RGB', (width, height), (bg_r, bg_g, bg_b))
    draw = ImageDraw.Draw(image)

    # Background interference lines
    for _ in range(6):
        x1 = secrets.randbelow(width)
        y1 = secrets.randbelow(height)
        x2 = secrets.randbelow(width)
        y2 = secrets.randbelow(height)
        line_color = (
            140 + secrets.randbelow(70),
            160 + secrets.randbelow(60),
            180 + secrets.randbelow(60),
        )
        draw.line((x1, y1, x2, y2), fill=line_color, width=1)

    # Subtle sine wave line across the image
    wave_amp = 3 + secrets.randbelow(4)
    wave_freq = 0.06 + (secrets.randbelow(4) * 0.01)
    wave_phase = secrets.randbelow(10)
    wave_y = height // 2 + (secrets.randbelow(11) - 5)
    points = [
        (x, int(wave_y + wave_amp * math.sin(x * wave_freq + wave_phase)))
        for x in range(0, width, 4)
    ]
    draw.line(points, fill=(130, 165, 200), width=2)

    # Background noise dots
    for _ in range(120):
        dx = secrets.randbelow(width)
        dy = secrets.randbelow(height)
        dot_color = (
            130 + secrets.randbelow(90),
            140 + secrets.randbelow(90),
            150 + secrets.randbelow(90),
        )
        draw.point((dx, dy), fill=dot_color)

    font, is_tiny_bitmap_font = _load_captcha_font(size=30)
    slot_width = (width - 20) // max(len(code), 1)

    for idx, ch in enumerate(code):
        if is_tiny_bitmap_font:
            glyph_img = Image.new('RGBA', (16, 18), (0, 0, 0, 0))
            glyph_draw = ImageDraw.Draw(glyph_img)
            text_color = (
                secrets.randbelow(40),
                45 + secrets.randbelow(55),
                100 + secrets.randbelow(60),
                255,
            )
            glyph_draw.text((3, 3), ch, font=font, fill=text_color)
            glyph_img = glyph_img.resize((36, 42), resample=Image.NEAREST)
        else:
            glyph_img = Image.new('RGBA', (44, 48), (0, 0, 0, 0))
            glyph_draw = ImageDraw.Draw(glyph_img)
            text_color = (
                secrets.randbelow(40),
                45 + secrets.randbelow(55),
                100 + secrets.randbelow(60),
                255,
            )
            glyph_draw.text((10, 6), ch, font=font, fill=text_color)

        angle = secrets.randbelow(37) - 18
        rotated = glyph_img.rotate(angle, resample=Image.BICUBIC, expand=True)

        paste_x = 10 + idx * slot_width + secrets.randbelow(5) - 2
        paste_y = (height - rotated.height) // 2 + (secrets.randbelow(9) - 4)
        image.paste(rotated, (paste_x, paste_y), rotated)

    buf = io.BytesIO()
    image.save(buf, format='PNG')
    return buf.getvalue()
