import os
from PIL import Image, ImageDraw, ImageFont

def generate_assets():
    static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
    fav_dir = os.path.join(static_dir, "favicons")
    os.makedirs(fav_dir, exist_ok=True)

    # 1. Generate SVG Favicon
    svg_content = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128">
  <defs>
    <radialGradient id="bgGrad" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#14263B"/>
      <stop offset="100%" stop-color="#0B1728"/>
    </radialGradient>
    <linearGradient id="goldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFF2B2"/>
      <stop offset="50%" stop-color="#FFD078"/>
      <stop offset="100%" stop-color="#C9A45C"/>
    </linearGradient>
    <linearGradient id="goldDark" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#E2B755"/>
      <stop offset="100%" stop-color="#9C7A28"/>
    </linearGradient>
  </defs>

  <!-- Background rounded squircle / circle -->
  <rect width="128" height="128" rx="28" fill="url(#bgGrad)"/>

  <!-- Outer Gold Ring -->
  <circle cx="64" cy="64" r="48" fill="none" stroke="url(#goldGrad)" stroke-width="2.5"/>
  <circle cx="64" cy="64" r="44" fill="none" stroke="url(#goldDark)" stroke-width="1" stroke-dasharray="2,3"/>

  <!-- Top Diamond Jewel -->
  <path d="M 64,11 L 70,16 L 64,21 L 58,16 Z" fill="url(#goldGrad)"/>
  <path d="M 64,11 L 70,16 L 64,16 Z" fill="#FFFFFF" opacity="0.8"/>

  <!-- Monogram BJ -->
  <g font-family="'Cinzel', 'Times New Roman', serif" font-weight="bold">
    <!-- Letter B -->
    <text x="36" y="78" font-size="46" fill="url(#goldGrad)" text-anchor="middle">B</text>
    <!-- Letter J -->
    <text x="82" y="80" font-size="48" fill="url(#goldGrad)" text-anchor="middle">J</text>
  </g>

  <!-- Subtitle small diamond -->
  <path d="M 64,106 L 67,109 L 64,112 L 61,109 Z" fill="url(#goldGrad)"/>
</svg>'''

    svg_path = os.path.join(fav_dir, "favicon.svg")
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg_content)
    print(f"Generated {svg_path}")

    # Root copy for browsers looking at /favicon.svg
    with open(os.path.join(static_dir, "favicon.svg"), "w", encoding="utf-8") as f:
        f.write(svg_content)

    # 2. Render high resolution raster master (512x512)
    def render_master(size=512):
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Background rounded rectangle
        r = int(size * 0.22)
        # Gradient background simulation
        bg_col = (11, 23, 40, 255) # #0B1728
        inner_bg = (20, 38, 59, 255) # #14263B
        draw.rounded_rectangle([0, 0, size - 1, size - 1], radius=r, fill=bg_col)

        # Inner soft circle
        pad = int(size * 0.05)
        draw.ellipse([pad, pad, size - pad, size - pad], fill=inner_bg)

        # Outer gold rings
        cx, cy = size // 2, size // 2
        gold_main = (255, 208, 120, 255) # #FFD078
        gold_dark = (201, 164, 92, 255)  # #C9A45C
        ring_r1 = int(size * 0.38)
        ring_r2 = int(size * 0.35)
        w1 = max(2, int(size * 0.02))
        w2 = max(1, int(size * 0.01))
        draw.ellipse([cx - ring_r1, cy - ring_r1, cx + ring_r1, cy + ring_r1], outline=gold_main, width=w1)
        draw.ellipse([cx - ring_r2, cy - ring_r2, cx + ring_r2, cy + ring_r2], outline=gold_dark, width=w2)

        # Top Diamond
        dia_size = int(size * 0.045)
        dia_y = cy - ring_r1
        draw.polygon([
            (cx, dia_y - dia_size),
            (cx + dia_size, dia_y),
            (cx, dia_y + dia_size),
            (cx - dia_size, dia_y)
        ], fill=gold_main)
        # Highlight
        draw.polygon([
            (cx, dia_y - dia_size),
            (cx + dia_size, dia_y),
            (cx, dia_y)
        ], fill=(255, 255, 255, 200))

        # Bottom Diamond
        dia_b_y = cy + ring_r1
        dia_b_size = int(size * 0.025)
        draw.polygon([
            (cx, dia_b_y - dia_b_size),
            (cx + dia_b_size, dia_b_y),
            (cx, dia_b_y + dia_b_size),
            (cx - dia_b_size, dia_b_y)
        ], fill=gold_main)

        # Draw BJ Monogram text
        try:
            # Try to load serif font
            font_size = int(size * 0.40)
            font = ImageFont.truetype("times.ttf", font_size)
            font_b = ImageFont.truetype("timesbd.ttf", font_size)
        except Exception:
            font = ImageFont.load_default()
            font_b = font

        # Draw "B" on left
        bx = int(size * 0.32)
        by = int(size * 0.28)
        draw.text((bx, by), "B", font=font_b, fill=gold_main, anchor="mm")

        # Draw "J" on right
        jx = int(size * 0.67)
        jy = int(size * 0.30)
        draw.text((jx, jy), "J", font=font_b, fill=gold_dark, anchor="mm")

        return img

    master_512 = render_master(512)
    master_512.save(os.path.join(fav_dir, "android-chrome-512x512.png"))
    master_512.save(os.path.join(static_dir, "android-chrome-512x512.png"))

    sizes = [
        ("android-chrome-192x192.png", 192),
        ("apple-touch-icon.png", 180),
        ("favicon-48x48.png", 48),
        ("favicon-32x32.png", 32),
        ("favicon-16x16.png", 16),
    ]

    for name, s in sizes:
        resized = master_512.resize((s, s), Image.Resampling.LANCZOS)
        resized.save(os.path.join(fav_dir, name))
        resized.save(os.path.join(static_dir, name))
        print(f"Generated {name} ({s}x{s})")

    # Generate multi-res favicon.ico
    ico_img_16 = master_512.resize((16, 16), Image.Resampling.LANCZOS)
    ico_img_32 = master_512.resize((32, 32), Image.Resampling.LANCZOS)
    ico_img_48 = master_512.resize((48, 48), Image.Resampling.LANCZOS)
    ico_path = os.path.join(fav_dir, "favicon.ico")
    ico_img_48.save(ico_path, format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])
    # Copy to static/ and root
    ico_img_48.save(os.path.join(static_dir, "favicon.ico"), format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])
    print("Generated favicon.ico with 16, 32, 48px sizes.")

    # 3. Generate 1200x630 Social Preview Image (og-preview.png)
    og_img = Image.new("RGBA", (1200, 630), (11, 23, 40, 255)) # Navy #0B1728
    og_draw = ImageDraw.Draw(og_img)

    # Accent decorative gradient / rectangles
    og_draw.rectangle([0, 0, 1200, 6], fill=(255, 208, 120, 255)) # Top gold border
    og_draw.rectangle([0, 624, 1200, 630], fill=(201, 164, 92, 255)) # Bottom gold border

    # Paste Logo
    logo_small = master_512.resize((140, 140), Image.Resampling.LANCZOS)
    og_img.paste(logo_small, (80, 80), mask=logo_small)

    try:
        title_font = ImageFont.truetype("timesbd.ttf", 52)
        sub_font = ImageFont.truetype("arialbd.ttf", 26)
        desc_font = ImageFont.truetype("arial.ttf", 22)
        badge_font = ImageFont.truetype("arialbd.ttf", 18)
    except Exception:
        title_font = ImageFont.load_default()
        sub_font = title_font
        desc_font = title_font
        badge_font = title_font

    # Titles
    og_draw.text((250, 95), "BJ JEWELLERS", font=title_font, fill=(255, 208, 120, 255))
    og_draw.text((250, 160), "BALAMURUGAN JEWEL MANUFACTURERS • COIMBATORE", font=sub_font, fill=(201, 164, 92, 255))

    og_draw.text((80, 270), "Live Gold & Silver Bullion Market Rates", font=title_font, fill=(248, 250, 252, 255))
    og_draw.text((80, 350), "Official mobile monitoring application for jewellery manufacturers,\nretailers and goldsmiths. Real-time rates, historical trend charts,\nAI market outlook and instant offline jewellery calculator.", font=desc_font, fill=(170, 181, 196, 255))

    # Badges
    badges = [
        "● LIVE 24K & 22K RATES",
        "★ MSME UDYAM REGISTERED",
        "✓ DIRECT APK DOWNLOAD",
        "🔒 SECURE PRODUCTION BUILD"
    ]
    cur_x = 80
    for b in badges:
        bbox = badge_font.getbbox(b) if hasattr(badge_font, 'getbbox') else (0, 0, 160, 24)
        bw = bbox[2] - bbox[0] + 30
        og_draw.rounded_rectangle([cur_x, 480, cur_x + bw, 520], radius=8, fill=(20, 38, 59, 255), outline=(201, 164, 92, 255), width=1)
        og_draw.text((cur_x + 15, 492), b, font=badge_font, fill=(255, 208, 120, 255))
        cur_x += bw + 15

    # Paste preview screenshot on the right
    screen_path = os.path.join(static_dir, "screenshots", "screen_live_rates.png")
    if os.path.exists(screen_path):
        try:
            screen = Image.open(screen_path)
            # Scale to fit height ~480
            aspect = screen.width / screen.height
            target_h = 480
            target_w = int(target_h * aspect)
            screen_resized = screen.resize((target_w, target_h), Image.Resampling.LANCZOS)

            # Draw phone frame behind it
            frame_x = 1200 - target_w - 70
            frame_y = 75
            og_draw.rounded_rectangle([frame_x - 8, frame_y - 8, frame_x + target_w + 8, frame_y + target_h + 8], radius=24, fill=(10, 18, 30, 255), outline=(255, 208, 120, 255), width=2)
            og_img.paste(screen_resized, (frame_x, frame_y))
        except Exception as e:
            print("Notice attaching screenshot to og image:", e)

    og_save_path = os.path.join(static_dir, "og-preview.png")
    og_img.save(og_save_path)
    print(f"Generated {og_save_path} (1200x630)")

if __name__ == "__main__":
    generate_assets()
