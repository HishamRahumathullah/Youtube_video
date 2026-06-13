from PIL import Image, ImageDraw, ImageFont
import textwrap
import os

def generate_thumbnail(title, template_path="assets/templates/thumb_bg.jpg", output="assets/temp/thumb.jpg"):
    os.makedirs(os.path.dirname(output), exist_ok=True)

    if os.path.exists(template_path):
        img = Image.open(template_path).resize((1280, 720))
    else:
        # Create a solid color background if template doesn't exist
        img = Image.new('RGB', (1280, 720), color = (73, 109, 137))

    draw = ImageDraw.Draw(img)

    # Try to find a font
    font_paths = [
        "assets/fonts/Impact.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"
    ]
    font = None
    for path in font_paths:
        if os.path.exists(path):
            try:
                font = ImageFont.truetype(path, 80)
                break
            except:
                continue

    if font is None:
        font = ImageFont.load_default()

    # Wrap text to fit
    wrapped = textwrap.fill(title.upper(), width=20)

    # Use textbbox if available (Pillow >= 9.2.0)
    try:
        bbox = draw.multiline_textbbox((0, 0), wrapped, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
    except AttributeError:
        # Fallback for older Pillow
        text_width, text_height = draw.multiline_textsize(wrapped, font=font)

    x = (1280 - text_width) / 2
    y = (720 - text_height) / 2

    # Shadow
    draw.multiline_text((x+4, y+4), wrapped, font=font, fill="black", align="center")
    # Main text
    draw.multiline_text((x, y), wrapped, font=font, fill="yellow", align="center")

    img.save(output)
    return output
